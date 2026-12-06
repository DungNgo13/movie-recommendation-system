# FIN-04D2 — R2 Exact-Object Cleanup Verification

| Field | Value |
|---|---|
| **Authorization ID** | `AUTH-FIN04D2-R2-LIVE-20261205` |
| **Run ID** | `fin04d2-20261206-123729-77d865` |
| **Authorized Bucket** | `movsug-media-test` |
| **Cleanup Verdict** | **`COMPLETE` — Zero leftover test objects in `movsug-media-test`; zero leftover temp files in `tmp_sources/`** |
| **Request Budget Used / Remaining** | **`4 / 25` attempts used (`21` remaining; `0` retries)** |

---

## 1. Execution Scope & Guardrails

- **No `ListObjects` / bucket-wide scans**: Every S3 call ran through an exact-object allowlist proxy enforcing `Bucket == "movsug-media-test"` and blocking non-authorized SDK methods (`ListObjects`, `ListObjectsV2`, bulk delete, multipart).
- **Zero credentials or signed query strings recorded**: Signed presigned URL query strings and Cloudflare credentials are omitted from all CSV, JSON, and Markdown evidence.

---

## 2. Explicit Object Allowlist & Cleanup Ledger

| Sample ID | Movie UUID | Upload Session UUID | Exact Allowlisted Object Key | Expected Creation Status | Potentially Created? | Cleanup Action (`seq`) | Post-Cleanup Verification (`seq`) | Final Status |
|---|---|---|---|---|---|---|---|---|
| `R2-SAMPLE-01` | `bfc08a30-59b3-42e9-9122-cfd215df6c55` | `84d67efb-0f4d-4066-be92-507a431b21d0` | `sources/movie_bfc08a30-59b3-42e9-9122-cfd215df6c55/84d67efb-0f4d-4066-be92-507a431b21d0/9V0uRXo95lxBvd3fkUrOTiux.mp4` | `uncertain` (browser PUT aborted with `net::ERR_FAILED` / CORS block) | **Yes** — `seq 2` `HeadObject` proved all `5,604,635` bytes were written to R2 | `seq 3` `DeleteObject` -> HTTP `204 DELETED` | `seq 4` `HeadObject` -> HTTP `404 NOT_FOUND` | **`verified_absent`** |
| `R2-SAMPLE-02` | `c83e9027-0925-4127-89e0-7983f6ee712f` | *Not created* | *None* | `NOT_RUN` (stopped per CORS policy) | No | None required | N/A | **No object created** |
| `R2-NEGATIVE-01` | `45ddcfe1-e109-4eb1-9c2c-d773f2f05cc1` | *Not created* | *None* | `NOT_RUN` (stopped per CORS policy) | No | None required | N/A | **No object created** |

### Cleanup Summary Counts

- **Expected completed objects**: `0` (`POST /complete` was never reached due to browser CORS error).
- **Potentially created (`uncertain`) objects**: `1` (`R2-SAMPLE-01` — confirmed present via `HeadObject` `200 EXISTS`, `5,604,635` bytes).
- **Successfully deleted objects**: `1` (`seq 3` `DeleteObject`, HTTP `204`).
- **Verified absent objects**: `1` (`seq 4` `HeadObject`, HTTP `404`).
- **Objects with uncertain status remaining**: **`0`**.
- **Remaining request budget**: **`21 / 25`**.

---

## 3. Repository Cleanup Utility & Isolated Runtime State

1. **`backend/scripts/cleanup_r2_uploads.py` dry-run check** against isolated SQLite DB `fin04d2.db` (`0` S3 requests):
   - Command: `backend\.venv\Scripts\python.exe scripts\cleanup_r2_uploads.py` (with `DATABASE_URL` pointed strictly at disposable `fin04d2.db`).
   - Output: exit code `0`, `[DRY-RUN] candidates: 0` / `[DRY-RUN] would_delete=0 deleted=0 errors=0` (expected because the pending session had not passed `expires_at + 24h` grace window; therefore exact-key cleanup executed via allowlist-scoped `DeleteObject` + `HeadObject` instead).
2. **Isolated local filesystem & DB checks**:
   - `tmp_sources/` leftovers: `[]` (`0` temporary files).
   - Isolated `fin04d2.db` movie records: all 3 seeded test movies remain `source_storage='local'`, `source_object_key=null`, `processing_status='no_video'`, `hls_playlist_path=null`.
   - Disposable upload session (`84d67efb-0f4d-4066-be92-507a431b21d0`): remains isolated inside off-repo runtime `fin04d2.db` (`status='pending'`) with its R2 target key deleted and verified absent (`404`).
   - Background test servers (`uvicorn` on `127.0.0.1:8000` and `vite` on `127.0.0.1:5173`): both terminated cleanly before offline regression.

Related artifacts: [R2_REQUEST_LEDGER.csv](./R2_REQUEST_LEDGER.csv) · [R2_LIVE_E2E_VERIFICATION.md](./R2_LIVE_E2E_VERIFICATION.md) · [FIN04D2_EXECUTIVE_SUMMARY.md](./FIN04D2_EXECUTIVE_SUMMARY.md)
