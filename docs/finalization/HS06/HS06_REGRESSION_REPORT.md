# Báo Cáo Kiểm Thử Hồi Quy & Đối Chiếu Đường Cơ Sở (HS06 Regression Report)

- **Phiên bản đóng băng kiểm tra**: `ef5a4930712f03ccb2eec3d50a789d464e522554` (mã nguồn khớp hoàn toàn `HEAD = 8fb000b466b0de1773b2bcdcb09aff6c4dd4be14`)
- **Ngày thực thi hồi quy cục bộ**: `2026-12-19` (`UTC+7`)
- **Kết quả hồi quy hiện hành**: **`1,264 / 1,264` bài test ngoại tuyến khả thi PASS (`0` fail, `0` error)** + **`22` bài test PG16 skip cục bộ** (xác nhận xanh trên GitHub Actions PG 16)

---

## 1. Đối Chiếu Đường Cơ Sở Lịch Sử (`1,244` tests) → Hiện Hành (`2026-12-19`)

| Mốc / Commit | Ngữ cảnh | BE Passed (Skipped) | FE Passed | TEC Passed | Tổng Pass Offline | PG16 CI | Ghi chú thay đổi |
|---|---|---:|---:|---:|---:|---:|---|
| `FIN-04D1` (`a2bb288`, `2026-12-05`) | Local FFmpeg/HLS E2E | `654` (`16`) | `447` | `51` | `1,152` | — | Thêm `HlsPlayer.test.tsx` (`DEF-08`) |
| `FIN-04D2-R1` (`0c997ef`, `2026-12-06`) | Live R2 E2E | `654` (`16`) | `449` | `51` | `1,154` | — | `+2` regression `DEF-R2-ENCODE-BTN-01` |
| `FIN-04G` (`7fd2df7`, `2026-12-15`) | Phụ đề WebVTT & PG16/PG18 | `695` (`17`) | `496` | `51` | `1,242` | — | `+41` BE, `+47` FE (subtitles, age rating, FIN-06B/05A) |
| **`FIN-04G-R2A` (`b3efe09`, `2026-12-15`)** | **Đường cơ sở `1,244` lịch sử** | **`697` (`21`)** | **`496`** | **`51`** | **`1,244`** | `26/26` | **`+2` SQLite & `+4` PG subtitle concurrency tests** |
| **`ef5a493` / `2026-12-19` (Hiện hành)** | **Sau PR #5/#6/#7 (Hotfix 1 & 2)** | **`712` (`22`)** | **`501`** | **`51`** | **`1,264`** | **`27/27`** *(Run #30 raw; #37/#39 6/6 green)* | **`+15` BE (`+1` PG-only reset-token digest + F02/F03 + email + TMDB), `+5` FE (UAT hotfix 1 & 2)** |

> **Giải thích chênh lệch chính xác `1,244` → `1,264` (`+20` pass offline, `+1` skip PG-only)**:
> - Backend offline tăng từ `697` lên **`712` (`+15` pass)** và skip PG-only tăng từ `21` lên **`22` (`+1`)** do bổ sung `test_auth_remediation_f02_f03.py` (`ab8154e`), `test_postgres_reset_token_digest_concurrent_single_use` (`ab8154e`), cập nhật `test_password_reset_email.py` (`9f1b40a`), và mở rộng `test_metadata_matching_and_staging.py` (`f82a6d7`).
> - Frontend tăng từ `496` lên **`501` (`+5` pass)** từ các kiểm thử hồi quy `MetadataEnrichmentPanel.test.tsx`, `MovieForm.test.tsx`, `R2DirectUpload.test.tsx`, `AuthPages.test.tsx` và `AuthSecurityFlows.test.tsx` (`9f1b40a`, `f82a6d7`).
> - TEC giữ nguyên **`51/51`**.
> - Tổng số unique automated test nodes hiện hành (gồm cả `22` bài PG-only) = **`712 + 22 + 501 + 51 = 1,286` nodes**.

---

## 2. Ánh Xạ Lỗi Đã Sửa → Commit → Regression Test (Xác Thực `2026-12-19`)

| Defect ID | Tóm tắt lỗi gốc | Fix Commit | Tệp Regression Test | Kết quả `2026-12-19` |
|---|---|---|---|---|
| `DEF-01`, `DEF-02` | `seed.py` sai kwarg; Alembic khởi tạo DB rỗng lỗi | `47c4ebe` | `backend/tests/test_seed.py`, `test_db_bootstrap.py`, `test_postgres_integration.py` | **PASS** (SQLite + CI PG16) |
| `DEF-03` | Trùng khóa JSON `favorites` trong `en`/`vi/movies.json` | `f4c1314` | `frontend/src/i18n/locales.integrity.test.ts` | **PASS** |
| `DEF-04`, `DEF-05`, `DEF-06`, `DEF-PG-RACE-01` | SEC-01 lockout, SEC-02 rate limit, SEC-03 JWT replay & race PG16 | `47c4ebe` | `backend/tests/test_auth_security.py`, `test_auth_rate_limit.py`, `test_postgres_integration.py` | **PASS** (SQLite + CI PG16) |
| `DEF-07` | Thiếu test `ratings`/`admin_users` & thiếu 404 FK check | `f4c1314` | `backend/tests/test_ratings.py`, `test_admin_users.py` | **PASS** |
| `DEF-08`, `DEF-HLS-DEVPROXY-01` | Thiếu test `HlsPlayer` & 9 lỗi proxy/MIME/upscale/ABR | `a2bb288` | `frontend/src/components/HlsPlayer.test.tsx`, `backend/tests/test_local_video_streaming.py` | **PASS** (`16/16` FE) |
| `DEF-11` | `explainer_admin.py` gán nhãn Matched sai | `f4c1314` | `backend/tests/test_recommendation_explanations.py` | **PASS** |
| `DEF-12` | `Phase8DCollector` trỏ nhầm `run_001` | `f681cf2` | `test_center/tests/test_phase8d_collector.py` | **PASS** (`51/51` TEC) |
| `DEF-R2-ENCODE-BTN-01` | `MovieForm` ẩn nút Start Encoding sau upload R2 | `dbd8c4c` | `frontend/src/components/admin/MovieForm.test.tsx` | **PASS** (`17/17` FE) |
| `DEF-FIN06B-01`, `DEF-FIN06B-02` | Bandit `B324` MD5 & `B310` HTTPS redirect guard | `f4c1314`, `a4bc5f2` | `backend/tests/test_semantic_recommendations.py`, `test_core_services_coverage.py` | **PASS** |
| `DEF-FIN06B-03` | Flaky async `onBusyChange` trong `R2DirectUpload.test.tsx` | `f4c1314` | `frontend/src/components/admin/R2DirectUpload.test.tsx` | **PASS** (`27/27` FE) |
| `DEF-FIN06B-05` | CVE `python-jose` & `ecdsa` (chuyển sang `PyJWT`) | `1adb825` | `backend/tests/test_jwt_compatibility.py` | **PASS** |
| `DEF-FIN05A-CS02` | Cold-start fallback lộ phim bị đánh giá 1–2 sao (`R1/R2`) | `8b38b19` | `backend/tests/test_recommendation_fixes.py` | **PASS** + `M05` `5/5` |
| `OBS-FIN05A-VEC-01` | `ValueError` TF-IDF với corpus nhỏ/đồng nhất | `9bfe649` | `backend/tests/test_recommendation_fixes.py` | **PASS** |
| `DEF-FIN04G-SUB-RACE-01` | Race condition default subtitle & 10-track cap trên PG16 | `c6a2d33`, `b3efe09` | `backend/tests/test_postgres_integration.py`, `test_subtitles.py` | **PASS** (SQLite + CI PG16) |
| `DEF-SEC-F02-F03` | Reset token plaintext & password oracle trên suspect account | `ab8154e` | `backend/tests/test_auth_remediation_f02_f03.py`, `test_postgres_integration.py` | **PASS** (SQLite + CI PG16) |
| `UAT-01-04` | Dark mode Admin, email branding MovSug, TMDB live flag | `9f1b40a` (PR #6) | `backend/tests/test_password_reset_email.py`, `MetadataEnrichmentPanel.test.tsx`, `MovieForm.test.tsx` | **PASS** + Owner UAT |
| `UAT-05-09` | TMDB %, xếp hạng ứng viên, auth UI, checklist mật khẩu & VI | `f82a6d7` (PR #7) | `backend/tests/test_metadata_matching_and_staging.py`, `AuthSecurityFlows.test.tsx`, `MetadataEnrichmentPanel.test.tsx` | **PASS** + Owner UAT |

---

## 3. Lưu Ý Về Cảnh Báo Không Chặn (Non-Blocking Warnings)

- Trong lần chạy `pytest` `2026-12-19`, ghi nhận **`6` warnings** (chủ yếu `ResourceWarning: unclosed database` liên quan `DEF-16` và cảnh báo thư viện), **không** ảnh hưởng tính đúng đắn hay exit code (`0`).
- **Tỷ lệ hồi quy thất bại**: **`0%` (`0` test fail, `0` test error)**.
