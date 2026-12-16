import logging

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from .. import database
from ..core.api_errors import (
    AUTH_ACCOUNT_INACTIVE,
    AUTH_ACCOUNT_SUSPECT,
    AUTH_INVALID_CONFIRMATION_TOKEN,
    AUTH_INVALID_CREDENTIALS,
    AUTH_INVALID_TOKEN,
    AUTH_INVALID_TOKEN_PURPOSE,
    AUTH_NOT_AUTHENTICATED,
    AUTH_SESSION_REVOKED,
    CodedHTTPException,
)
from ..core.rate_limit import (
    enforce_rate_limit,
    extract_client_ip,
    hash_rate_limit_identifier,
)
from ..core.security import (
    TOKEN_PURPOSE_ACCESS,
    TOKEN_PURPOSE_CHANGE_PASSWORD,
    create_access_token,
    decode_jwt_raw,
    verify_password,
)
from ..schemas.user import (
    ChangePasswordConfirmSchema,
    ChangePasswordRequestSchema,
    ForgotPasswordSchema,
    ResetPasswordSchema,
    TokenResponseSchema,
    UserCreateSchema,
    UserLoginSchema,
    UserResponseSchema,
)
from ..services import auth_service
from ..services.mail_service import (
    send_password_change_email,
    send_password_reset_email,
    send_welcome_email,
)

router = APIRouter(
    prefix="/api/v1/auth",
    tags=["auth"],
)

logger = logging.getLogger(__name__)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)

# Backwards-compatible alias used by auth utilities/tests; delegates to trusted-proxy implementation.
_extract_client_ip = extract_client_ip


def enforce_active_account(user) -> None:
    """Reject suspect or otherwise non-active user accounts consistently."""
    if user.status == "suspect":
        raise CodedHTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=(
                "Account temporarily locked due to repeated failed login attempts. "
                "Please reset your password or contact an administrator."
            ),
            code=AUTH_ACCOUNT_SUSPECT,
        )
    if user.status != "active":
        raise CodedHTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is not active.",
            code=AUTH_ACCOUNT_INACTIVE,
        )


def get_current_user(
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(database.get_db),
):
    """
    Extract and validate the authenticated active user from an access JWT.
    Enforces signature/expiry, explicit ``purpose == 'access'``, active status,
    and active session ``ver == user.token_version``.
    """
    if token is None:
        raise CodedHTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            code=AUTH_NOT_AUTHENTICATED,
        )

    payload = decode_jwt_raw(token)
    if payload is None:
        raise CodedHTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            code=AUTH_INVALID_TOKEN,
        )

    if payload.get("purpose") != TOKEN_PURPOSE_ACCESS:
        raise CodedHTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token purpose. Please sign in again.",
            code=AUTH_INVALID_TOKEN_PURPOSE,
        )

    user_id = payload.get("sub")
    issued_at = payload.get("iat")
    if (
        not user_id
        or isinstance(issued_at, bool)
        or not isinstance(issued_at, (int, float))
    ):
        raise CodedHTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            code=AUTH_INVALID_TOKEN,
        )

    user = auth_service.get_user_by_id(db, user_id)
    if user is None:
        raise CodedHTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            code=AUTH_INVALID_TOKEN,
        )

    enforce_active_account(user)

    token_ver = payload.get("ver")
    expected_ver = int(getattr(user, "token_version", 0) or 0)
    if isinstance(token_ver, bool) or not isinstance(token_ver, int) or token_ver != expected_ver:
        raise CodedHTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session has been revoked. Please sign in again.",
            code=AUTH_SESSION_REVOKED,
        )

    return user


def get_current_admin_user(current_user=Depends(get_current_user)):
    """
    Dependency that ensures the current user is an active admin.
    Returns 403 Forbidden if the user is not an admin.
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="The user doesn't have enough privileges",
        )
    return current_user


@router.post("/register", response_model=UserResponseSchema, status_code=201)
def register(
    user_data: UserCreateSchema,
    request: Request,
    db: Session = Depends(database.get_db),
):
    """Register a new user."""
    client_ip = extract_client_ip(request)
    enforce_rate_limit("register_ip", client_ip)

    existing = auth_service.get_user_by_email(db, user_data.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    user = auth_service.create_user(db, user_data.email, user_data.password)
    send_welcome_email(user.email)
    return user


@router.post("/login", response_model=TokenResponseSchema)
def login(
    user_data: UserLoginSchema,
    request: Request,
    db: Session = Depends(database.get_db),
):
    """Login and receive an access JWT."""
    client_ip = extract_client_ip(request)
    enforce_rate_limit("login_ip", client_ip)

    # F-03: non-active (suspect/disabled) accounts get the same response whether or not
    # the password is correct; the password is not evaluated at all for them.
    candidate = auth_service.get_user_by_email(db, user_data.email)
    if candidate is not None and candidate.status != "active":
        auth_service.record_login_failure(db, user_data.email)
        enforce_active_account(candidate)

    user = auth_service.authenticate_user(db, user_data.email, user_data.password)
    if user is None:
        auth_service.record_login_failure(db, user_data.email)
        raise CodedHTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            code=AUTH_INVALID_CREDENTIALS,
        )

    verified_password_hash = user.password_hash
    verified_token_version = int(getattr(user, "token_version", 0) or 0)

    # A valid password must NEVER silently unlock a suspect/locked account.
    enforce_active_account(user)

    committed = auth_service.record_login_success(
        db,
        user,
        client_ip,
        expected_password_hash=verified_password_hash,
        expected_token_version=verified_token_version,
    )
    if not committed:
        db.expire_all()
        fresh_user = auth_service.get_user_by_id(db, str(user.id))
        if fresh_user is not None:
            enforce_active_account(fresh_user)
        raise CodedHTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication state changed concurrently. Please sign in again.",
            code=AUTH_INVALID_CREDENTIALS,
        )

    token = create_access_token(
        data={"sub": str(user.id), "ver": verified_token_version}
    )

    if user_data.guest_history:
        auth_service.merge_guest_history(db, user.id, user_data.guest_history)

    return {"access_token": token, "token_type": "bearer"}


@router.post("/forgot-password", status_code=200)
def forgot_password(
    payload: ForgotPasswordSchema,
    request: Request,
    db: Session = Depends(database.get_db),
):
    """
    Request a password reset link.
    Always applies IP and account rate limits before querying the DB, and always
    returns 200 (when not rate limited) to avoid account enumeration.
    """
    client_ip = extract_client_ip(request)
    enforce_rate_limit("forgot_password_ip", client_ip)
    enforce_rate_limit("forgot_password_account", hash_rate_limit_identifier(payload.email))

    try:
        token = auth_service.create_password_reset_token(db, payload.email)
        if token:
            send_password_reset_email(payload.email, token)
    except Exception:
        logger.exception("Unexpected error in forgot-password for email (redacted)")

    return {"message": "If that email is registered, a reset link has been sent."}


@router.post("/reset-password", status_code=200)
def reset_password(
    payload: ResetPasswordSchema,
    request: Request,
    db: Session = Depends(database.get_db),
):
    """Reset a user's password using a valid, non-expired token."""
    client_ip = extract_client_ip(request)
    enforce_rate_limit("reset_password_ip", client_ip)

    try:
        success = auth_service.reset_password(db, payload.token, payload.new_password)
    except Exception:
        logger.exception("Unexpected error in reset-password (token/password redacted)")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred. Please try again later.",
        )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token.",
        )
    return {"message": "Password has been reset successfully."}


@router.post("/refresh", response_model=TokenResponseSchema)
def refresh_token(current_user=Depends(get_current_user)):
    """
    Sliding Session — issue a fresh access JWT for an already-authenticated
    active user whose current session version is still valid.
    """
    new_token = create_access_token(
        data={
            "sub": str(current_user.id),
            "ver": int(getattr(current_user, "token_version", 0) or 0),
        }
    )
    return {"access_token": new_token, "token_type": "bearer"}


@router.get("/me", response_model=UserResponseSchema)
def get_me(current_user=Depends(get_current_user)):
    """Get the currently authenticated user's info."""
    return current_user


# ─── Password change (server-side single-use email confirmation) ──────────────


@router.post("/change-password-request", status_code=200)
def change_password_request(
    payload: ChangePasswordRequestSchema,
    current_user=Depends(get_current_user),
    db: Session = Depends(database.get_db),
):
    """
    Step 1 of the password change flow.
    Verifies the current password, persists the new password hash and single-use
    nonce hash server-side, and sends an email with a purpose-bound JWT (no secrets in JWT).
    """
    enforce_rate_limit("change_password_request_user", str(current_user.id))

    if not verify_password(payload.current_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect.",
        )

    try:
        token = auth_service.create_password_change_request(
            db=db,
            user=current_user,
            new_password=payload.new_password,
            expire_minutes=15,
        )
    except ValueError:
        db.expire_all()
        fresh_user = auth_service.get_user_by_id(db, str(current_user.id))
        if fresh_user is not None:
            enforce_active_account(fresh_user)
        raise CodedHTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is not active.",
            code=AUTH_ACCOUNT_INACTIVE,
        )
    send_password_change_email(current_user.email, token)

    return {"message": "Confirmation email sent. Please check your inbox."}


@router.post("/change-password-confirm", status_code=200)
def change_password_confirm(
    payload: ChangePasswordConfirmSchema,
    request: Request,
    db: Session = Depends(database.get_db),
):
    """
    Step 2 of the password change flow.
    Validates purpose-bound confirmation JWT and atomically consumes the server-side
    single-use nonce to apply the password change at most once.
    """
    client_ip = extract_client_ip(request)
    enforce_rate_limit("change_password_confirm_ip", client_ip)

    token_payload = decode_jwt_raw(payload.token)
    if token_payload is None:
        raise CodedHTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired confirmation token.",
            code=AUTH_INVALID_CONFIRMATION_TOKEN,
        )

    if token_payload.get("purpose") != TOKEN_PURPOSE_CHANGE_PASSWORD:
        raise CodedHTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid token purpose.",
            code=AUTH_INVALID_TOKEN_PURPOSE,
        )

    user_id = token_payload.get("sub")
    nonce = token_payload.get("jti")
    if not user_id or not nonce or not isinstance(nonce, str):
        raise CodedHTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Malformed token payload.",
            code=AUTH_INVALID_CONFIRMATION_TOKEN,
        )

    ok = auth_service.confirm_password_change(db, str(user_id), nonce)
    if not ok:
        raise CodedHTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid, expired, or already used confirmation token.",
            code=AUTH_INVALID_CONFIRMATION_TOKEN,
        )

    return {"message": "Password changed successfully."}
