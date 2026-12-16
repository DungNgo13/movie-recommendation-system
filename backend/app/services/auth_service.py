import logging
import os
import secrets
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import case, func as sa_func, update as sa_update
from sqlalchemy.orm import Session

from ..core.security import (
    TOKEN_PURPOSE_CHANGE_PASSWORD,
    create_short_lived_token,
    hash_password,
    hash_token_value,
    verify_password,
)
from ..models.admin_audit_log import AdminAuditLog
from ..models.password_change_request import PasswordChangeRequest
from ..models.user import User

logger = logging.getLogger(__name__)

# An account is flagged as "suspect" after this many consecutive failed logins.
MAX_FAILED_ATTEMPTS = 5

# How long a password-reset token stays valid (configurable via .env).
try:
    PASSWORD_RESET_TOKEN_EXPIRE_MINUTES = int(
        os.getenv("PASSWORD_RESET_TOKEN_EXPIRE_MINUTES", "60")
    )
except ValueError:
    PASSWORD_RESET_TOKEN_EXPIRE_MINUTES = 60


def _utc_now_naive() -> datetime:
    """Return current UTC time as a naive datetime matching SQLAlchemy DateTime columns."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _ensure_naive(dt: datetime | None) -> datetime | None:
    """Normalise *dt* to naive UTC for safe comparison with _utc_now_naive()."""
    if dt is None:
        return None
    if dt.tzinfo is not None:
        return dt.replace(tzinfo=None)
    return dt


def get_user_by_id(db: Session, user_id: str) -> User | None:
    # Safely handle invalid UUID formats if a legacy token comes through.
    try:
        uid = uuid.UUID(str(user_id))
        return db.query(User).filter(User.id == uid).first()
    except Exception:
        return None


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email).first()


def create_user(db: Session, email: str, password: str) -> User:
    now = _utc_now_naive()
    user = User(
        email=email,
        password_hash=hash_password(password),
        last_password_change=now,
        token_version=0,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> User | None:
    """
    Validate credentials. Does NOT update login tracking — the caller
    must enforce account status and call record_login_success / record_login_failure.
    """
    user = get_user_by_email(db, email)
    if user is None:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


# ─── Login tracking & suspect enforcement (P0-04) ─────────────────────────────


def revoke_pending_password_change_requests(
    db: Session,
    user_id: uuid.UUID,
    *,
    now: datetime | None = None,
    exclude_token_hash: str | None = None,
) -> int:
    """Revoke unused pending password-change confirmation requests for *user_id*."""
    ts = now or _utc_now_naive()
    stmt = sa_update(PasswordChangeRequest).where(
        PasswordChangeRequest.user_id == user_id,
        PasswordChangeRequest.consumed_at.is_(None),
        PasswordChangeRequest.revoked_at.is_(None),
    )
    if exclude_token_hash is not None:
        stmt = stmt.where(PasswordChangeRequest.token_hash != exclude_token_hash)
    res = db.execute(stmt.values(revoked_at=ts))
    return int(res.rowcount or 0)


def _is_postgresql(db: Session) -> bool:
    try:
        bind = db.get_bind()
        return bind is not None and bind.dialect.name == "postgresql"
    except Exception:
        return False


def _lock_user_row(db: Session, user_id: uuid.UUID) -> User | None:
    """
    Fetch User by ID with populate_existing(), acquiring a PostgreSQL FOR UPDATE
    row lock so concurrent auth state transitions serialize in canonical lock order:
    ``users`` -> ``password_change_requests``.
    """
    query = db.query(User).populate_existing().filter(User.id == user_id)
    if _is_postgresql(db):
        query = query.with_for_update()
    return query.first()


def record_login_success(
    db: Session,
    user: User,
    ip: str,
    *,
    expected_password_hash: str | None = None,
    expected_token_version: int | None = None,
) -> bool:
    """
    Atomically record successful login metadata and reset failed-attempt counter.
    Enforces ``status == 'active'`` (and optional credential/version bindings) in
    SQL so stale ORM state can never override a concurrent suspect lockout or
    credential change (DEF-PG-RACE-04). Returns True on commit, False otherwise.
    """
    if user.status != "active":
        raise ValueError(f"Refusing record_login_success for non-active user status={user.status!r}")

    now = _utc_now_naive()
    safe_ip = ip[:45] if ip else "unknown"
    stmt = sa_update(User).where(User.id == user.id, User.status == "active")
    if expected_password_hash is not None:
        stmt = stmt.where(User.password_hash == expected_password_hash)
    if expected_token_version is not None:
        stmt = stmt.where(sa_func.coalesce(User.token_version, 0) == expected_token_version)

    res = db.execute(
        stmt.values(
            last_login_at=now,
            last_login_ip=safe_ip,
            failed_login_attempts=0,
        )
    )
    if res.rowcount != 1:
        db.rollback()
        return False

    db.commit()
    db.refresh(user)
    return True


def record_login_failure(db: Session, email: str) -> bool:
    """
    Atomically increment the failed-attempt counter for *email*.
    Transitions 'active' accounts to 'suspect' at MAX_FAILED_ATTEMPTS,
    revokes pending password-change confirmations, and writes an audit log.
    Returns True if this failure triggered a transition to 'suspect'.
    """
    now = _utc_now_naive()
    inc_res = db.execute(
        sa_update(User)
        .where(User.email == email)
        .values(failed_login_attempts=sa_func.coalesce(User.failed_login_attempts, 0) + 1)
    )
    if not inc_res.rowcount:
        db.commit()
        return False

    lock_res = db.execute(
        sa_update(User)
        .where(
            User.email == email,
            User.status == "active",
            User.failed_login_attempts >= MAX_FAILED_ATTEMPTS,
        )
        .values(status="suspect")
    )
    transitioned = lock_res.rowcount == 1
    if transitioned:
        user_row = db.query(User.id).filter(User.email == email).first()
        if user_row is not None:
            revoke_pending_password_change_requests(db, user_row[0], now=now)
            db.add(
                AdminAuditLog(
                    admin_user_email="system",
                    action_type="account_locked_suspect",
                    target_type="user",
                    target_id=str(user_row[0]),
                    description=(
                        f"Account {email} locked as suspect after "
                        f"{MAX_FAILED_ATTEMPTS} consecutive failed logins"
                    ),
                )
            )
    db.commit()
    return transitioned


# ─── Password reset & recovery ────────────────────────────────────────────────


def create_password_reset_token(db: Session, email: str) -> str | None:
    """
    Generate a secure reset token for the given email.
    Permitted for both active and suspect accounts so verified email owners can recover.
    Stores only the SHA-256 hex digest in the database and returns the raw token
    for email delivery, or None if the email doesn't exist.
    """
    user = get_user_by_email(db, email)
    if user is None:
        return None

    token = secrets.token_hex(32)  # 64-char hex string
    user.password_reset_token = hash_token_value(token)
    user.password_reset_expires = _utc_now_naive() + timedelta(
        minutes=PASSWORD_RESET_TOKEN_EXPIRE_MINUTES,
    )
    db.commit()
    return token


def reset_password(db: Session, token: str, new_password: str) -> bool:
    """
    Validate the reset token and atomically change the user's password.
    Hashes the presented token with SHA-256 before lookup/comparison (legacy
    plaintext tokens are rejected safely), clears the token after use regardless
    of outcome, restores suspect accounts to active, bumps token_version to
    invalidate old sessions, and logs an audit entry.
    """
    if not isinstance(token, str) or not token:
        return False

    token_digest = hash_token_value(token)
    user = db.query(User).filter(User.password_reset_token == token_digest).first()
    if user is None:
        return False

    locked_user = _lock_user_row(db, user.id)
    if locked_user is None or locked_user.password_reset_token != token_digest:
        db.rollback()
        return False

    now = _utc_now_naive()
    expires = _ensure_naive(locked_user.password_reset_expires)
    expired = expires is None or expires < now

    if expired:
        db.execute(
            sa_update(User)
            .where(User.id == locked_user.id, User.password_reset_token == token_digest)
            .values(password_reset_token=None, password_reset_expires=None)
        )
        db.commit()
        return False

    was_suspect = locked_user.status == "suspect"
    new_hash = hash_password(new_password)

    upd_res = db.execute(
        sa_update(User)
        .where(User.id == user.id, User.password_reset_token == token_digest)
        .values(
            password_hash=new_hash,
            last_password_change=now,
            token_version=sa_func.coalesce(User.token_version, 0) + 1,
            failed_login_attempts=0,
            status=case((User.status == "suspect", "active"), else_=User.status),
            password_reset_token=None,
            password_reset_expires=None,
        )
    )
    if upd_res.rowcount != 1:
        db.rollback()
        return False

    revoke_pending_password_change_requests(db, user.id, now=now)
    db.add(
        AdminAuditLog(
            admin_user_email="system",
            action_type=(
                "suspect_account_recovered_reset"
                if was_suspect
                else "password_reset_completed"
            ),
            target_type="user",
            target_id=str(user.id),
            description=(
                f"Recovered suspect account {user.email} via verified password reset"
                if was_suspect
                else f"Completed password reset for {user.email}"
            ),
        )
    )
    db.commit()
    return True


# ─── Single-use email-confirmed password change (P0-06) ───────────────────────


def create_password_change_request(
    db: Session,
    user: User,
    new_password: str,
    expire_minutes: int = 15,
) -> str:
    """
    Persist a single-use server-side password-change request (hashing both the
    random confirmation nonce and new password) and return a purpose-bound JWT.
    """
    now = _utc_now_naive()
    expires_at = now + timedelta(minutes=expire_minutes)
    nonce = secrets.token_hex(32)
    nonce_hash = hash_token_value(nonce)
    new_hash = hash_password(new_password)

    try:
        # Enforce canonical lock order (users -> password_change_requests) on PostgreSQL
        # so concurrent requests cannot leave >1 active confirmation row (DEF-PG-RACE-01).
        locked_user = _lock_user_row(db, user.id)
        if locked_user is None or locked_user.status != "active":
            db.rollback()
            raise ValueError("Cannot create password change request for inactive or missing user.")

        revoke_pending_password_change_requests(db, locked_user.id, now=now)
        req = PasswordChangeRequest(
            user_id=locked_user.id,
            token_hash=nonce_hash,
            new_password_hash=new_hash,
            created_at=now,
            expires_at=expires_at,
        )
        db.add(req)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return create_short_lived_token(
        data={"sub": str(user.id), "jti": nonce},
        expire_minutes=expire_minutes,
        purpose=TOKEN_PURPOSE_CHANGE_PASSWORD,
    )


def confirm_password_change(db: Session, user_id: str, nonce: str) -> bool:
    """
    Atomically consume a pending single-use password-change confirmation token,
    update the user's password hash, bump token_version to invalidate prior sessions,
    and record an audit event within one transaction.
    """
    if not nonce or not user_id:
        return False
    try:
        uid = uuid.UUID(str(user_id))
    except Exception:
        return False

    nonce_hash = hash_token_value(nonce)
    now = _utc_now_naive()

    try:
        # On PostgreSQL acquire FOR UPDATE on users first (canonical lock order
        # users -> password_change_requests) to prevent ABBA deadlocks with reset/unlock
        # (DEF-PG-RACE-02). On SQLite keep conditional UPDATE first to avoid DEFERRED
        # read-to-write deadlocks; User UPDATE below still enforces status == 'active'.
        if _is_postgresql(db):
            locked_user = _lock_user_row(db, uid)
            if locked_user is None or locked_user.status != "active":
                db.rollback()
                return False

        consume_res = db.execute(
            sa_update(PasswordChangeRequest)
            .where(
                PasswordChangeRequest.token_hash == nonce_hash,
                PasswordChangeRequest.user_id == uid,
                PasswordChangeRequest.consumed_at.is_(None),
                PasswordChangeRequest.revoked_at.is_(None),
                PasswordChangeRequest.expires_at > now,
            )
            .values(consumed_at=now)
        )
        if consume_res.rowcount != 1:
            db.rollback()
            return False

        req_row = (
            db.query(PasswordChangeRequest.new_password_hash)
            .filter(PasswordChangeRequest.token_hash == nonce_hash)
            .first()
        )
        if req_row is None:
            db.rollback()
            return False

        user_res = db.execute(
            sa_update(User)
            .where(User.id == uid, User.status == "active")
            .values(
                password_hash=req_row[0],
                last_password_change=now,
                token_version=sa_func.coalesce(User.token_version, 0) + 1,
                failed_login_attempts=0,
                password_reset_token=None,
                password_reset_expires=None,
            )
        )
        if user_res.rowcount != 1:
            db.rollback()
            return False

        revoke_pending_password_change_requests(
            db, uid, now=now, exclude_token_hash=nonce_hash
        )
        db.add(
            AdminAuditLog(
                admin_user_email="system",
                action_type="password_changed",
                target_type="user",
                target_id=str(uid),
                description="User confirmed password change via single-use token",
            )
        )
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise


def change_password(db: Session, user: User, new_password_hash: str) -> None:
    """
    Apply a pre-hashed password to an active user record, bump token_version,
    and revoke pending confirmation requests.
    """
    now = _utc_now_naive()
    user.password_hash = new_password_hash
    user.last_password_change = now
    user.token_version = (user.token_version or 0) + 1
    user.failed_login_attempts = 0
    revoke_pending_password_change_requests(db, user.id, now=now)
    db.commit()


# ─── Admin recovery helpers ──────────────────────────────────────────────────


def admin_unlock_user(db: Session, user: User, admin_email: str) -> User:
    """
    Restore a suspect account to active, reset failed_login_attempts, atomically
    bump token_version, revoke pending password-change requests, and audit log.
    """
    now = _utc_now_naive()
    locked_user = _lock_user_row(db, user.id) or user
    previous_status = locked_user.status
    target_status = "active" if previous_status == "suspect" else previous_status

    db.execute(
        sa_update(User)
        .where(User.id == locked_user.id)
        .values(
            status=target_status,
            failed_login_attempts=0,
            token_version=sa_func.coalesce(User.token_version, 0) + 1,
            password_reset_token=None,
            password_reset_expires=None,
        )
    )
    revoke_pending_password_change_requests(db, locked_user.id, now=now)
    db.add(
        AdminAuditLog(
            admin_user_email=admin_email,
            action_type="account_unlocked",
            target_type="user",
            target_id=str(locked_user.id),
            description=f"Admin unlocked user {locked_user.email} (previous status: {previous_status})",
        )
    )
    db.commit()
    db.refresh(locked_user)
    return locked_user


def admin_force_reset_password(
    db: Session,
    user: User,
    new_password: str,
    admin_email: str,
) -> User:
    """
    Force-set a temporary password for a user, unlock suspect status if present,
    atomically bump token_version to invalidate existing JWT sessions, revoke
    pending confirmation tokens, and audit log.
    """
    now = _utc_now_naive()
    locked_user = _lock_user_row(db, user.id) or user
    new_hash = hash_password(new_password)

    db.execute(
        sa_update(User)
        .where(User.id == locked_user.id)
        .values(
            password_hash=new_hash,
            last_password_change=now,
            token_version=sa_func.coalesce(User.token_version, 0) + 1,
            password_reset_token=None,
            password_reset_expires=None,
            failed_login_attempts=0,
            status=case((User.status == "suspect", "active"), else_=User.status),
        )
    )
    revoke_pending_password_change_requests(db, locked_user.id, now=now)
    db.add(
        AdminAuditLog(
            admin_user_email=admin_email,
            action_type="force_password_reset",
            target_type="user",
            target_id=str(locked_user.id),
            description=f"Admin force-reset password for user {locked_user.email}",
        )
    )
    db.commit()
    db.refresh(locked_user)
    return locked_user


# ─── Guest history merge (Cold Start) ────────────────────────────────────────


def merge_guest_history(
    db: Session,
    user_id: uuid.UUID,
    guest_history: list,
) -> int:
    """
    Upsert guest watch-progress records into the DB for the given user.
    Returns the number of successfully merged entries.
    Non-fatal: individual entry failures are skipped so login always succeeds.
    """
    from ..services.history_service import save_watch_progress
    from ..services.movie_lookup import MovieNotFoundError

    merged = 0
    for entry in guest_history:
        try:
            movie_id = uuid.UUID(entry.movie_id)
            save_watch_progress(
                db=db,
                user_id=user_id,
                movie_id=movie_id,
                current_time_seconds=entry.current_time_seconds,
                duration_seconds=entry.duration_seconds,
                progress_percent=entry.progress_percent,
            )
            merged += 1
        except (ValueError, MovieNotFoundError):
            continue
        except Exception:
            # Roll back failed session state so remaining valid entries can still merge
            db.rollback()
            continue
    return merged
