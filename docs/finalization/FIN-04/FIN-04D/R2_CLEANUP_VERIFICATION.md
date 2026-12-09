# FIN-04D2 — R2 Exact-Object Cleanup Verification (Cumulative: Initial + R1 Resume)

| Field | Value |
|---|---|
| **Authorization ID** | `AUTH-FIN04D2-R2-LIVE-20261205` |
| **Initial Run ID (Blocked)** | `fin04d2-20261206-123729-77d865` (`4` S3 attempts: `seq 1..4`) |
| **Resume Run ID (`FIN-04D2-R1`)** | `fin04d2-r1-20261206-130509-6f01df` (`14` S3 attempts: `seq 5..18`) |
| **Authorized Bucket** | `movsug-media-test` |
| **Cleanup Verdict** | **`COMPLETE` — `0` leftover test objects in `movsug-media-test`; `0` temp files in `tmp_sources/`** |
| **Cumulative S3 Budget Used / Remaining** | **`18 / 25` attempts used (`7` remaining; `0` retries; `0` re-deletes of prior object)** |

---

## 1. Execution Scope & Guardrails

- **No `ListObjects` / bucket scans / bulk delete**: Every S3 call passed through an explicit-object allowlist proxy enforcing `Bucket == "movsug-media-test"` and rejecting any method outside `{PutObject, HeadObject, GetObject, DeleteObject}`.
- **No duplicate deletion of prior run**: The `seq 1` object from `fin04d2-20261206-123729-77d865` stayed marked `verified_absent` (`seq 4 HeadObject -> 404`) and was skipped during R1 cleanup.
- **Zero credentials or signed query strings recorded**: Presigned URL query strings and Cloudflare credentials are omitted from all CSV, JSON, and Markdown artifacts.

---

## 2. Explicit Object Allowlist & Cumulative Cleanup Ledger

| Run ID | Sample ID | Movie UUID | Upload Session UUID | Exact Allowlisted Object Key | Creation Status | Delete Action (`seq`) | Post-Delete `HeadObject` (`seq`) | Final Status |
|---|---|---|---|---|---|---|---|---|
| `fin04d2-20261206-123729-77d865` | `R2-SAMPLE-01` *(prev)* | `bfc08a30-59b3-42e9-9122-cfd215df6c55` | `84d67efb-0f4d-4066-be92-507a431b21d0` | `sources/movie_bfc08a30-59b3-42e9-9122-cfd215df6c55/84d67efb-0f4d-4066-be92-507a431b21d0/9V0uRXo95lxBvd3fkUrOTiux.mp4` | `uncertain` (`5,604,635` B confirmed by `seq 2`) | `seq 3` -> `204 DELETED` *(not repeated in R1)* | `seq 4` -> `404 NOT_FOUND` | **`verified_absent`** |
| `fin04d2-r1-20261206-130509-6f01df` | `R2-SAMPLE-01` | `05589d12-a6ff-4ffc-aadd-069ccb9c5eae` | `708fe287-2e14-4858-a3aa-7f6b158306ec` | `sources/movie_05589d12-a6ff-4ffc-aadd-069ccb9c5eae/708fe287-2e14-4858-a3aa-7f6b158306ec/Kfhr_EPjuXjDPRravXffd21E.mp4` | `verified` (`5,604,635` B `completed`) | `seq 13` -> `204 DELETED` | `seq 14` -> `404 NOT_FOUND` | **`verified_absent`** |
| `fin04d2-r1-20261206-130509-6f01df` | `R2-SAMPLE-02` | `e6f3e164-7ede-4d36-919b-ac08cccc68ae` | `c32c8580-6a5d-489d-b10b-efdd667a2d46` | `sources/movie_e6f3e164-7ede-4d36-919b-ac08cccc68ae/c32c8580-6a5d-489d-b10b-efdd667a2d46/hZ31K3wtHxcwUjNk6UfJBZNI.mp4` | `created` (`23,326,087` B `completed`) | `seq 15` -> `204 DELETED` | `seq 16` -> `404 NOT_FOUND` | **`verified_absent`** |
| `fin04d2-r1-20261206-130509-6f01df` | `R2-NEGATIVE-01` | `5db8ae2b-58e3-47c6-8427-4d18edcc7880` | `c793829b-323b-4bc3-ba06-fbb5c4f11457` | `sources/movie_5db8ae2b-58e3-47c6-8427-4d18edcc7880/c793829b-323b-4bc3-ba06-fbb5c4f11457/oUit68Ssn4sr3VQl9ZBiirgW.mp4` | `created` (`65,536` B `failed` at `/complete`) | `seq 17` -> `204 DELETED` | `seq 18` -> `404 NOT_FOUND` | **`verified_absent`** |

### Cleanup Summary Counts (Cumulative Across Both Runs)

- **Expected completed / created objects (`R1`)**: `3` (`2` completed valid + `1` negative mismatch PUT rejected at `/complete`).
- **Potentially created objects (`Initial Run`)**: `1` (already deleted and verified absent in `seq 3..4`).
- **Total objects deleted (`DeleteObject 204`)**: `4` (`1` initial + `3` R1).
- **Total objects verified absent (`HeadObject 404`)**: **`4 / 4`** (`0` uncertain objects remaining).
- **Remaining cumulative request budget**: **`7 / 25`**.

---

## 3. Repository Cleanup Utility & Isolated Runtime State (`fin04d2_r1.db`)

1. **`backend/scripts/cleanup_r2_uploads.py` dry-run check** against isolated `fin04d2_r1.db` (`0` S3 requests):
   - Output: exit code `0`, `[DRY-RUN] candidates: 1` (`session=c793829b-323b-4bc3-ba06-fbb5c4f11457 movie=5db8ae2b-58e3-47c6-8427-4d18edcc7880 failed->failed action=would_delete`, `[DRY-RUN] would_delete=1 deleted=0 errors=0`).
   - Verified `cleanup_r2_uploads.py` accurately identified the failed negative mismatch session in the isolated DB while leaving completed sessions untouched; actual S3 cleanup executed via allowlist-scoped exact-key `DeleteObject` + `HeadObject` for all 3 R1 objects.
2. **Isolated filesystem & process cleanliness**:
   - `tmp_sources/` leftovers after R1 FFmpeg jobs & cleanup: `[]` (`0` temporary source files).
   - Isolated `fin04d2_r1.db`: `R2-SAMPLE-01` & `R2-SAMPLE-02` `completed`/`ready`, `R2-NEGATIVE-01` session `failed` & movie `no_video`/`source_storage='local'`/`hls_playlist_path=null`.
   - Background daemons (`uvicorn` `127.0.0.1:8000` and `vite` `127.0.0.1:5173`): both terminated before offline regression.

Related artifacts: [R2_REQUEST_LEDGER.csv](./R2_REQUEST_LEDGER.csv) · [R2_LIVE_E2E_VERIFICATION.md](./R2_LIVE_E2E_VERIFICATION.md) · [FIN04D2R1_EXECUTIVE_SUMMARY.md](./FIN04D2R1_EXECUTIVE_SUMMARY.md) · [FIN04D2_EXECUTIVE_SUMMARY.md](./FIN04D2_EXECUTIVE_SUMMARY.md)
