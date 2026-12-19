# Kế Hoạch Kiểm Thử Phần Mềm Hợp Nhất — HS06 (`MovSug / Laetus`)

- **Mã tài liệu**: `HS06-TEST-PLAN-v1.0`
- **Dự án**: MovSug / Laetus — Hệ thống Gợi ý và Phát phim Trực tuyến (`DungNgo13/movie-recommendation-system`)
- **Môi trường Production công khai**: <https://tltn.laetus.io.vn>
- **Phiên bản đóng băng (Feature Freeze)**: Production Runtime SHA `ef5a4930712f03ccb2eec3d50a789d464e522554` (Database Alembic revision `e4b8c3f1a907`; `origin/main` `21e56522b720e7bba0ded7620718e5b7520a3bf4` chỉ thêm tài liệu PR #8)
- **Ngày ban hành**: `2026-12-19` (`UTC+7`)
- **Người lập & điều phối**: Ngô Đình Dũng (`24810080`), Nguyễn Thanh Hoàng (`24810082`)

---

## 1. Mục Tiêu Kiểm Thử

1. Xác minh độc lập tính đúng đắn chức năng, bảo mật, đồng thời (concurrency), luồng phát video HLS/ABR, phụ đề WebVTT, cảnh báo độ tuổi và gợi ý `TF-IDF v1.1` trên phiên bản đóng băng `ef5a4930`.
2. Đo lường chính xác, trung thực các chỉ số cam kết **`M07`** (số tầng kiểm thử tự động, tỷ lệ tự động hóa test case, độ phủ mã nguồn, tỷ lệ pass) và đối chiếu Rubric **`TC2.5`** mà **không** làm giả số liệu, không nới lỏng assertion và không gộp lẫn đơn vị đo.
3. Tạo lập đầy đủ hồ sơ nộp học thuật **`HS06`** có khả năng truy vết hai chiều từ yêu cầu `F01–F10` / `AC-*` đến test case, mã nguồn kiểm thử, nhật ký thực thi, báo cáo độ phủ và sổ quản lý lỗi.
4. Giữ nguyên tuyệt đối trạng thái **Feature Freeze**: không thay đổi mã nguồn chức năng, không triển khai hay thao tác ghi lên cơ sở dữ liệu Production.

## 2. Phạm Vi và Loại Trừ

### Trong phạm vi (In-Scope)
- **10 nhóm chức năng cam kết (`F01–F10`)** và **`INFRA-CD`** (`22` tiêu chí chấp nhận `AC-*`, `40` test case chuẩn trong mẫu số `M07`):
  - `F01`: Xác thực, phân quyền, khóa tài khoản nghi ngờ (`suspect`), đổi/đặt lại mật khẩu an toàn, rate limit & kiểm tra proxy.
  - `F02`: Khởi tạo schema sạch (Option A `init_db` + Alembic + seed), khám phá danh mục phim, tìm kiếm/lọc EN/VI và giao diện responsive.
  - `F03` & `SUP-ADMIN-EXPLAIN`: Quản trị phim/người dùng/tài nguyên RBAC, audit log và làm giàu siêu dữ liệu TMDB dạng Human-in-the-Loop.
  - `F04`: Chấm điểm 1–5 sao idempotent và kiểm soát khóa ngoại 404.
  - `F05`: Yêu thích (khách & người dùng đăng nhập), đồng bộ khi đăng nhập và toàn vẹn khóa JSON song ngữ EN/VI.
  - `F06`: Lưu tiến độ xem (`watch_progress`), mốc hoàn tất 95% và khôi phục vị trí phát (`resume`).
  - `F07`: Engine gợi ý `TF-IDF v1.1` tất định, quy tắc loại trừ `R1/R2/R3`, MMR/Semantic mở rộng (`REC-EXT-MMR`).
  - `F08`: Giải thích gợi ý có căn cứ (`grounded overlap`) song ngữ EN/VI và xử lý `cold-start`.
  - `F09A`: Tải lên MP4 cục bộ và chuyển mã FFmpeg thành HLS ABR (không upscale).
  - `F09B`: Tải lên trực tiếp Cloudflare R2 (`presign → PUT → HeadObject → resolver → FFmpeg → cleanup`).
  - `F10`: Trình phát `HlsPlayer` (`hls.js` + `Plyr`), chuyển chất lượng, Auto ABR, resume và UI lỗi/retry.
  - `INFRA-CD`: CI workflow, smoke check, rollback và hiệu năng cơ sở.
- **Nhóm mở rộng bổ sung sau baseline (tách riêng khỏi mẫu số 40-TC `M07`)**:
  - `F11`: Phụ đề WebVTT (upload, validation, phân phối bảo vệ `text/vtt`, chỉ mục duy nhất track mặc định PG16, native fullscreen).
  - `F12`: Phân loại độ tuổi (`GENERAL`, `PG16`, `PG18`, `NULL`) và hộp thoại xác nhận `AgeWarningGate`.
  - `M05` Cold-Start Production E2E (đã `CLOSED` ngày `2026-12-18`, bảo toàn nguyên trạng).
  - Kiểm thử phi chức năng: hiệu năng `M10` công khai và load test tăng tải loopback `5/10/15 RPS`.

### Ngoài phạm vi / Loại trừ
- **Kiểm thử ghi phá hủy lên Production Database** (tuyệt đối cấm).
- **Gọi trực tiếp API TMDB live, Cloudflare R2 live hoặc gửi SMTP thật** trong đợt chạy kiểm thử tự động `HS06` (sử dụng mock/stub và biến môi trường cô lập; tái sử dụng bằng chứng `FIN-04D2-R1` đã đóng `18/25` request R2).
- **Huấn luyện/đánh giá lại mô hình nghiên cứu ML `ml-latest-small`** (thuộc `M04` / `TC6`, tách riêng).
- **Khảo sát người dùng thật `M08`** (thuộc `TC2.7`, tách riêng nhưng ghi nhận rõ trong danh sách `UAT` còn thiếu).
- **Tái kiểm thử toàn bộ `M05` hoặc mở lại `HS07`** (giữ nguyên các gói đã chốt).

## 3. Hệ Thống Kiểm Thử (SUT)

MovSug / Laetus là ứng dụng web gợi ý và phát phim trực tuyến gồm:
- **Backend API**: FastAPI (Python 3.12 trên Linux CI/VPS, Python 3.14 trên máy phát triển), SQLAlchemy ORM, Alembic (`11` migrations, `14` bảng nghiệp vụ), PyJWT (`HS256`), `bcrypt`, `scikit-learn` (`TF-IDF v1.1`), `boto3` (R2 S3 API), FFmpeg.
- **Frontend SPA**: React 19, TypeScript 5.9, Vite 8, `react-router-dom` 7, `i18next` (EN/VI), `hls.js` + `Plyr`.
- **Cơ sở dữ liệu**: PostgreSQL `16.16` trên CI/Production; SQLite cô lập cho unit/API test ngoại tuyến.
- **Hạ tầng kiểm thử & công cụ**: `test_center` (TEC) và GitHub Actions (`.github/workflows/ci.yml`, `6` job song song).

## 4. Phiên Bản và Môi Trường Kiểm Thử

| Môi trường | Phiên bản / Cấu hình | Mục đích | Cô lập & Ràng buộc |
|---|---|---|---|
| **Local Isolated (Windows 11)** | Python `3.14.3`, pytest `9.1.1`, coverage `7.17.1`, Node `v24.14.0`, npm `11.9.0`, Vitest `4.1.12`, `@vitest/coverage-v8` `4.1.12`, jsdom `29.0.1` | Chạy lại tự động `BE`, `FE`, `TEC` và đo coverage ngày `2026-12-19` | `DATABASE_URL` trỏ vào SQLite tạm trong `.local/final-evidence/hs06-scratch/`; `TEST_POSTGRES_URL=""`, `TMDB_ENABLE_LIVE_REQUESTS="false"`, `TEC_ALLOW_R2="false"`, `R2_*=""`, `SMTP_PASSWORD=""` |
| **GitHub Actions CI (`ubuntu-latest`)** | Python `3.12` & `3.14`, `postgres:16-alpine`, Node `24`, Ruff, Bandit, `npm audit`, `pip-audit`, `jscpd`, `gitleaks` | Kiểm thử chéo Linux, PostgreSQL 16 thật và cổng chất lượng/bảo mật | Chạy trên nhánh/PR/push (`39` runs). Run `#37` (`49982582838`, `ef5a493`) & Run `#39` (`50319081810`, `21e5652`) đạt `6/6` job |
| **Browser E2E Cục Bộ (Lịch sử)** | Chrome `158.0.8127.108` (`FIN-04D1`, `FIN-04D2-R1`), Chrome `159.0.8154.59` headed (`FIN-04G-R2B`) | Xác minh phát HLS/ABR, resume, phụ đề WebVTT và native fullscreen | Bucket test `movsug-media-test` (đã dọn sạch `0` object mồ côi) |
| **Production (`https://tltn.laetus.io.vn`)** | SHA `ef5a4930712f03ccb2eec3d50a789d464e522554`, DB `e4b8c3f1a907` | Bằng chứng lịch sử `M05`, `M10`, `FINAL_UAT` và load test loopback chỉ đọc | **KHÔNG** chạy bộ test phá hủy; **KHÔNG** ghi dữ liệu trong `HS06` |

> **Xác minh đồng nhất mã nguồn**: `git diff --stat ef5a493 -- backend frontend test_center .github` trả về **rỗng** tại `HEAD = 8fb000b466b0de1773b2bcdcb09aff6c4dd4be14`, chứng minh mã nguồn và bộ test chạy cục bộ ngày `2026-12-19` **giống hệt từng byte** so với bản Production `ef5a4930`.

## 5. Chiến Lược Kiểm Thử

1. **Kim tự tháp kiểm thử thực tế**: Ưu tiên tự động hóa nhanh ở tầng **Unit** và **API/Integration**; xác minh ràng buộc khóa ngoại, đồng thời và migration trên **PostgreSQL 16 thật** trong CI; bổ sung **System/E2E trình duyệt** cho luồng video HLS/R2/fullscreen không thể mô phỏng đầy đủ trong JSDOM; khóa bằng **Acceptance (`M05`)** và **Non-Functional (`M10`, load test, SAST/SCA)**.
2. **Thiết kế test case bao phủ 3 nhóm**: *Positive* (luồng chuẩn), *Negative* (RBAC 401/403, FK 404, validation 422, rate-limit 429, token sai mục đích, file hỏng/sai kích thước, lỗi manifest), và *Boundary* (mốc 95% xem phim, 10 track phụ đề/phim, khóa sau 5 lần sai, corpus nhỏ 2–19 phim, danh mục rỗng, hạn chót last-admin, ngưỡng upload).
3. **Tái sử dụng có kiểm chứng**: Kế thừa nguyên trạng các gói bằng chứng đã đóng (`M05`, `FIN-04D1`, `FIN-04D2-R1`, `FIN-04G-R2B`, `M10`, `HS07`) và phân biệt rõ **bằng chứng hiện hành (`CURRENT_EXECUTION`)** với **bằng chứng lịch sử (`HISTORICAL_EVIDENCE`)**.

## 6. Các Mức Kiểm Thử (Test Levels)

| Tầng | Phạm vi thực tế | Công cụ | Trạng thái |
|---|---|---|---|
| **1. Unit Testing** | Engine gợi ý `TF-IDF v1.1`, explainer, MMR/Semantic, validator, R2 cleanup, React hooks/utils/i18n, `HlsPlayer` mocked | `pytest`, `Vitest` | `VERIFIED_AUTOMATED` |
| **2. Integration / API / DB Testing** | FastAPI routers + SQLAlchemy + Auth security/rate-limit + **PostgreSQL 16 concurrency & Alembic migrations** + UI page flows | `pytest` + `TestClient` + PG16 CI + React Testing Library | `VERIFIED_AUTOMATED` *(PG16 chạy trên CI; local Windows bị chặn do thiếu psql/docker)* |
| **3. System / E2E Browser Testing** | FFmpeg local HLS (`FIN-04D1`), live R2 direct upload (`FIN-04D2-R1`), headed native fullscreen phụ đề (`FIN-04G-R2B`), `TEC` self-tests | Playwright + Chrome 158/159 + FFmpeg | `VERIFIED_HISTORICAL_E2E` |
| **4. Acceptance Testing** | `M05` Cold-Start trên Production (`PROD-CS-01..05` AI-automated `5/5 PASS`), `FIN-04G` (`72/72`), Owner UAT `12/12` tổng hợp | Playwright + Owner UAT | `M05_CLOSED` / `MANUAL_CASE_LOGS_PARTIAL` |
| **5. Non-Functional (Perf / Load / Security)** | `M10` (`p95=327.671ms`), load test loopback (`1500/1500`), Ruff, Bandit, `npm audit`, `pip-audit`, `gitleaks`, `jscpd` | `curl`, load script, CI Quality & Security Gates | `VERIFIED_PASS` *(trừ thiếu `/api/v1/health`)* |

## 7. Công Cụ Kiểm Thử

- **Backend**: `pytest 9.1.1`, `pytest-cov 7.1.0`, `coverage 7.17.1`, FastAPI `TestClient`, `anyio`, `botocore.stub.Stubber`.
- **Frontend**: `Vitest 4.1.12`, `@vitest/coverage-v8 4.1.12`, `@testing-library/react 16.3.2`, `@testing-library/user-event 14.6.1`, `jsdom 29.0.1`, ESLint, TypeScript (`tsc`).
- **E2E & Hiệu năng**: `playwright-core`, Google Chrome `158`/`159`, FFmpeg, `curl`, script load test loopback.
- **Điều phối & Chất lượng tĩnh**: `test_center` (TEC), GitHub Actions (`.github/workflows/ci.yml`), `ruff`, `bandit`, `npm audit`, `pip-audit`, `jscpd`, `gitleaks`.

## 8. Dữ Liệu Kiểm Thử và Cô Lập Môi Trường

- **Database cô lập**: Toàn bộ unit/API test Backend sử dụng SQLite tạm (`hs06_unit_test.db` trong thư mục scratch) hoặc schema tạm trong container `postgres:16-alpine` dùng một lần trên CI. Không sử dụng dữ liệu cá nhân thật của người dùng.
- **Mock ngoại vi**: `TMDB_ENABLE_LIVE_REQUESTS="false"`, `TEC_ALLOW_R2="false"`, `R2_*=""`, `SMTP_PASSWORD=""` đảm bảo không rò rỉ dữ liệu, không phát sinh chi phí và không thay đổi trạng thái hệ thống thật.
- **Dữ liệu media mẫu**: Sử dụng các tệp MP4 bản quyền thử nghiệm (`sample1_1080p_40s.mp4`, `sample2_480p_36s.mp4`) và phụ đề WebVTT tổng hợp VI/EN trong `FIN-04D`/`FIN-04G`.

## 9. Tiêu Chí Vào và Ra (Entry / Exit Criteria)

- **Entry Criteria (đạt)**:
  - Mã nguồn đóng băng và khớp `ef5a4930` (`git diff` rỗng trên code/tests/CI).
  - Môi trường chạy test cô lập sẵn sàng (`backend/.venv`, `frontend/node_modules`, biến môi trường ghi đè an toàn).
  - Danh sách yêu cầu `F01–F10` / `22 AC-*` và dữ liệu lịch sử đã kiểm kê.
- **Exit Criteria (`M07` & `HS06`)**:
  - Thực thi sạch toàn bộ test tự động khả thi cục bộ với **`0` failed, `0` error**.
  - `M07`: `>= 1` tầng tự động, tỷ lệ tự động hóa `>= 20%`, coverage `>= 30%`, tỷ lệ pass `>= 80%`.
  - Độ phủ thực tế được báo cáo tách bạch theo công cụ và từng module cốt lõi (không cộng trung bình BE/FE).
  - Toàn bộ lỗi `Critical/Blocker` sản phẩm được kiểm chứng đóng (`0` mở).
  - Gói ZIP `MovSug_HS06_SOFTWARE_TESTING_EVIDENCE_FINAL.zip` `< 5,000,000` bytes, đạt kiểm tra CRC, SHA-256, liên kết nội bộ, nhất quán CSV và làm sạch dữ liệu nhạy cảm.

## 10. Phân Công Trách Nhiệm

| Vai trò | Cá nhân / Tác nhân | Trách nhiệm chính |
|---|---|---|
| **Project Owner / Kỹ thuật chính** | Ngô Đình Dũng (`24810080`) | Thiết kế/thực thi test tự động (`BE`/`FE`/`PG16`/`TEC`), CI/CD, khắc phục defect, kiểm tra an ninh, phê duyệt cuối `HS06`/`M07` |
| **QA Thủ công & Đánh giá người dùng** | Nguyễn Thanh Hoàng (`24810082`) | Thực hiện PR guided review, hoàn thiện bộ log test case thủ công (`SRC-14` còn thiếu), điều phối khảo sát người dùng thật `M08` |
| **Hỗ trợ thực thi tự động hóa** | AI Agent | Chạy lại kiểm thử cô lập, tổng hợp CSV/ma trận truy vết, kiểm chứng đóng gói & làm sạch hồ sơ (không thay thế chữ ký duyệt người dùng) |

## 11. Rủi Ro và Biện Pháp Giảm Thiểu

| Rủi ro | Mức độ | Giảm thiểu / Kiểm soát |
|---|---|---|
| Thiếu file log kiểm thử thủ công chi tiết của Hoàng (`SRC-14`) | Trung bình | Ghi nhận trung thực `NOT_VERIFIED` ở mức từng case; không bịa log; báo cáo độ nhạy `20/72 = 27.78%` |
| Máy Windows cục bộ thiếu PostgreSQL / Docker | Trung bình | Ghi rõ `EXEC-HS06-PG16-LOCAL-BLOCKED`; đối chiếu với CI PG 16 bắt buộc `0 skipped` (`Run #30/#37/#39`) |
| Không tải được raw log GitHub Actions khi thiếu `GITHUB_TOKEN` | Thấp–TB | Công bố giới hạn API xác thực; chạy lại trực tiếp bộ test cục bộ trên mã byte-identical với `ef5a4930` |
| Đánh đồng `1,264+` test nodes với tỷ lệ tự động hóa test case | Trung bình | Tách rõ 2 bảng (`HS06_TEST_CASES.csv` vs `HS06_AUTOMATED_TEST_INVENTORY.csv`) và 2 công thức |
| Vô tình kết nối nhầm dịch vụ thật từ `backend/.env` | Cao | Ghi đè cưỡng bức toàn bộ biến `DATABASE_URL`, `R2_*`, `TMDB_*`, `SMTP_*` trước mỗi phiên chạy |

## 12. Quy Trình Quản Lý Lỗi (Defect Lifecycle)

Hệ thống sử dụng sổ lỗi chuẩn hóa trong kho mã nguồn ([`HS06_DEFECT_REGISTER.csv`](./HS06_DEFECT_REGISTER.csv) — lưu ý: repository không mở GitHub Issues để theo dõi bug, toàn bộ vòng đời lỗi được quản lý qua CSV register và PR/commit Git):

`OPEN` → `IN_PROGRESS` → `FIXED_PENDING_RETEST` → `VERIFIED_CLOSED` *(chỉ chuyển sang đóng khi có commit sửa lỗi + kết quả retest/regression test xác thực)*.

Các trường hợp ngoài lỗi chức năng hoặc chưa xử lý do đóng băng được phân loại rõ:
- `DEFERRED`: nợ kỹ thuật / lỗi nhẹ `Minor` hoãn sau bảo vệ theo Feature Freeze.
- `KNOWN_LIMITATION`: giới hạn hạ tầng / dữ liệu đã biết (ví dụ: `/api/v1/health` `404`).
- Tách riêng `record_type`: `DEFECT`, `TECHNICAL_DEBT`, `INFRA_LIMITATION`, `ACADEMIC_GAP`.

## 13. Quy Trình Kiểm Thử Hồi Quy (Regression Testing)

1. Mỗi khi khắc phục lỗi (`P0`/`P1`/bảo mật/UAT/RecSys/Subtitle), bắt buộc bổ sung **regression test tự động** tái hiện đúng lỗi gốc (ví dụ: `test_recommendation_fixes.py`, `test_auth_remediation_f02_f03.py`, `test_jwt_compatibility.py`, `test_postgres_integration.py`, `test_metadata_matching_and_staging.py`).
2. Trước khi hợp nhất hoặc đóng gói phát hành, thực thi lại toàn bộ **`BE + PG16 + FE + TEC + Quality/Security Gates`** thông qua GitHub Actions và/hoặc môi trường cục bộ cô lập.
3. Đối chiếu chéo kết quả mới với đường cơ sở lịch sử (`1,244` tests tại `FIN-04G-R2A` → `1,264` offline passes + `22` PG-only tests = `1,286` unique automated nodes tại `ef5a4930`), xác nhận **`0` hồi quy**.
