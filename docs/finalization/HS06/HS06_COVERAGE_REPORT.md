# Báo Cáo Độ Phủ Mã Nguồn (HS06 Coverage Verification Report)

- **Phiên bản đo lường**: `HEAD = 8fb000b466b0de1773b2bcdcb09aff6c4dd4be14` *(mã nguồn `backend/`, `frontend/`, `test_center/` giống hệt từng byte với Production Runtime SHA `ef5a4930712f03ccb2eec3d50a789d464e522554`)*
- **Ngày thực thi**: `2026-12-19` (`UTC+7`)
- **Môi trường**: Windows 11, cô lập ngoại tuyến (`DATABASE_URL` SQLite tạm, `R2_*=""`, `TMDB_ENABLE_LIVE_REQUESTS="false"`, `SMTP_PASSWORD=""`)
- **Nguyên tắc báo cáo**: **KHÔNG** cộng trung bình phần trăm giữa Backend và Frontend (khác công cụ, đơn vị và mẫu số). **KHÔNG** dùng độ phủ trung bình toàn dự án để thay thế độ phủ module cốt lõi.

---

## 1. Xác Nhận Không Gian Lận Độ Phủ (Zero-Gaming Guarantee)

1. **Không thêm `# pragma: no cover`** hay chỉnh sửa cấu hình loại trừ (`pyproject.toml`, `vite.config.ts`) để nâng phần trăm nhân tạo.
   - Tổng số `excluded_lines` sẵn có trong toàn bộ `backend/app/`: **`10` dòng** (trong đó **core modules = `0` dòng bị loại trừ**).
2. **Không xóa, skip hoặc làm yếu assertion**; toàn bộ `22` bài test skip trên Backend là do máy Windows không có PostgreSQL server (`BLOCKED_POSTGRES_TEST_ENVIRONMENT`), đã được kiểm chứng riêng trên Linux CI `postgres:16-alpine` (`0 skipped`).
3. **Báo cáo đầy đủ cả file 0%**: Các trang Frontend chưa có UI test như `AdminMoviesPage.tsx` (`0%`), `AdminSecurityAuditPage.tsx` (`0%`), `RecsysMonitorPage.tsx` (`0%`) được **giữ nguyên trong mẫu số** cả ở mức tổng thể lẫn mức Core Admin (`F03`).

---

## 2. Tổng Hợp Độ Phủ Tổng Thể (Tách Riêng Backend & Frontend)

### 2.1. Backend (`backend/app/` — `pytest 9.1.1` + `pytest-cov 7.1.0` + `coverage 7.17.1`, `--cov=app --cov-branch`)

| Phạm vi đo | Số tệp | Statements (`covered / total`) | Statement % | Branches (`covered / total`) | Branch % | Excluded lines | Báo cáo gốc |
|---|---:|---:|---:|---:|---:|---:|---|
| **Toàn bộ `backend/app/`** *(gồm cả script nghiên cứu offline)* | `99` | `8,130 / 10,260` | **`79.24%`** | `1,990 / 2,906` | **`68.48%`** | `10` | `evidence/coverage/backend-coverage.xml` |
| **Runtime Non-Eval** *(loại trừ `app/recommendation_evaluation/`)* | `82` | `6,439 / 7,333` | **`87.81%`** | `1,605 / 2,154` | **`74.51%`** | `10` | *(tính từ `backend-coverage.json`)* |
| **Offline Research Eval** (`app/recommendation_evaluation/`) | `17` | `1,691 / 2,927` | **`57.77%`** | `385 / 752` | **`51.20%`** | `0` | *(tách riêng, không che giấu)* |
| **Backend Core Modules (`F01–F12`, 5 nhóm nghiệp vụ)** | `42` | `4,045 / 4,668` | **`86.65%`** | `1,219 / 1,618` | **`75.34%`** | `0` | `evidence/coverage/core-module-coverage.csv` |

- **Lý do tách riêng `app/recommendation_evaluation/` (`2,927` statements)**: Đây là bộ công cụ chạy thí nghiệm nghiên cứu ngoại tuyến trên MovieLens `ml-latest-small` (`cli.py`, `run.py`, `ablation.py`, `report_exporter.py`, v.v.), **không** chạy trong ứng dụng web FastAPI phục vụ người dùng cuối. Kể cả khi gộp chung, toàn bộ `backend/app/` vẫn đạt **`79.24%`** (`>= 30%` M07 và `>= 70%` Rubric L5).

### 2.2. Frontend (`frontend/src/` — `Vitest 4.1.12` + `@vitest/coverage-v8 4.1.12`)

| Phạm vi đo | Lines (`covered / total`) | Line % | Statements (`covered / total`) | Statement % | Branches (`covered / total`) | Branch % | Functions (`covered / total`) | Function % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Toàn bộ `frontend/src/`** | `2,233 / 3,117` | **`71.63%`** | `2,361 / 3,448` | **`68.47%`** | `1,425 / 2,504` | **`56.90%`** | `434 / 666` | **`65.16%`** |
| **Frontend Core Modules (`F01–F12`, 29 tệp)** | `1,495 / 1,964` | **`76.12%`** | `1,556 / 2,164` | **`71.90%`** | `958 / 1,597` | **`59.99%`** | `278 / 412` | **`67.48%`** |

- **Mẫu loại trừ trong `frontend/vite.config.ts`** (cấu hình gốc của repository, không thay đổi trong `HS06`):
  - `src/**/*.test.{ts,tsx}` (chính các file kiểm thử)
  - `src/test/**` (harness setup)
  - `src/main.tsx` (entry point bootstrap React DOM)
  - `src/vite-env.d.ts`, `src/**/*.d.ts` (khai báo kiểu TypeScript không có mã thực thi)
- **Tệp `0%` line coverage được giữ nguyên trong mẫu số**: `src/App.tsx`, `src/components/AvatarUpload.tsx`, `src/components/ChangePasswordForm.tsx`, `src/components/ProtectedAdminRoute.tsx`, `src/i18n/index.ts`, `src/pages/AdminMoviesPage.tsx`, `src/pages/AdminSecurityAuditPage.tsx`, `src/pages/RecsysMonitorPage.tsx`.

---

## 3. Độ Phủ Module Cốt Lõi Theo Từng Nhóm Nghiệp Vụ (Weighted Aggregate `sum(covered) / sum(total)`)

### 3.1. Backend Core Modules (`42` tệp — **`86.65%`** statements, **`75.34%`** branches)

| Nhóm nghiệp vụ | Số tệp | Statements | Statement % | Branches | Branch % | Các mô-đun tiêu biểu |
|---|---:|---:|---:|---:|---:|---|
| **Auth & Security (`F01`)** | `5` | `543 / 609` | **`89.16%`** | `148 / 186` | `79.57%` | `routers/auth.py`, `services/auth_service.py`, `core/security.py`, `core/rate_limit.py`, `core/password_validator.py` |
| **Movie Catalog, Assets & Admin (`F02/F03`)** | `12` | `1,359 / 1,550` | **`87.68%`** | `526 / 698` | `75.36%` | `routers/movies.py`, `services/movie_service.py`, `routers/admin_users.py`, `metadata_*` |
| **User Interactions (`F04/F05/F06`)** | `7` | `277 / 343` | **`80.76%`** | `29 / 56` | `51.79%` | `ratings`, `favorites`, `history`, `watch_progress`, `rating_service.py`, `favorite_service.py`, `history_service.py` |
| **Recommendation & Explanation (`F07/F08`)** | `8` | `753 / 834` | **`90.29%`** | `259 / 320` | `80.94%` | `engine.py`, `vectorizer.py`, `movie_profile.py`, `user_profile.py`, `text_builder.py`, `explainer.py`, `explainer_admin.py` |
| **Media, HLS, R2, Subtitles & Age (`F09A–F12`)** | `10` | `1,113 / 1,332` | **`83.56%`** | `257 / 358` | `71.79%` | `hls_service.py`, `r2_storage_service.py`, `upload_*`, `video_source_resolver.py`, `subtitle_service.py` |
| **TỔNG HỢP BACKEND CORE (weighted)** | **`42`** | **`4,045 / 4,668`** | **`86.65%`** | **`1,219 / 1,618`** | **`75.34%`** | **Chi tiết từng tệp: [`core-module-coverage.csv`](./evidence/coverage/core-module-coverage.csv)** |

> **Lưu ý trung thực về các nhánh chưa phủ ở Backend**: Một số module như `rating_service.py` (`74.5%` stmts) và `history_service.py` (`61.8%` stmts) còn nhánh `IntegrityError` cạnh tranh/fallback; `hls_service.py` (`74.4%` stmts) còn nhánh lỗi sâu của tiến trình FFmpeg; `subtitle_service.py` (`79.8%` stmts) còn nhánh cleanup phụ.

### 3.2. Frontend Core Modules (`29` tệp — **`76.12%`** lines, **`71.90%`** statements)

| Nhóm nghiệp vụ | Số tệp | Lines | Line % | Các mô-đun tiêu biểu |
|---|---:|---:|---:|---|
| **Auth (`F01`)** | `7` | `241 / 299` | **`80.60%`** | `LoginPage.tsx`, `RegisterPage.tsx`, `ForgotPasswordPage.tsx`, `ResetPasswordPage.tsx`, `useAuth.tsx`, `useAutoRefreshSession.ts`, `authService.ts` |
| **Movie Catalog & Interactions (`F02/F04/F05/F06`)** | `8` | `357 / 456` | **`78.29%`** | `HomePage.tsx`, `MovieDetailPage.tsx`, `FavoritesPage.tsx`, `StarRating.tsx`, `HeartIcon.tsx`, `ContinueWatchingCard.tsx`, `useFavorites.ts`, `useMovies.ts` |
| **Playback, Subtitles & Age (`F09B/F10/F11/F12`)** | `6` | `490 / 577` | **`84.92%`** | `HlsPlayer.tsx` (`93.22%+`), `AgeRatingBadge.tsx`, `AgeWarningGate.tsx`, `R2DirectUpload.tsx`, `SubtitleManager.tsx`, `useR2DirectUpload.ts` |
| **Recommendations (`F07/F08`)** | `2` | `32 / 34` | **`94.12%`** | `recommendationReason.ts`, `recommendationService.ts` |
| **Admin Core (`F03`)** | `6` | `375 / 598` | **`62.71%`** | `AdminDashboardPage.tsx`, `AdminUsersPage.tsx`, **`AdminMoviesPage.tsx` (`0%`)**, `MovieForm.tsx`, `MovieTable.tsx`, `MetadataEnrichmentPanel.tsx` |
| **TỔNG HỢP FRONTEND CORE (weighted)** | **`29`** | **`1,495 / 1,964`** | **`76.12%`** | **Chi tiết từng tệp: [`core-module-coverage.csv`](./evidence/coverage/core-module-coverage.csv)** |

---

## 4. Tệp Minh Chứng Độ Phủ Đính Kèm & Lưu Trữ Đầy Đủ

- Trong gói nộp `HS06` (`< 5 MB`):
  - [`evidence/coverage/backend-coverage.xml`](./evidence/coverage/backend-coverage.xml) (Cobertura XML chi tiết từng dòng & nhánh)
  - [`evidence/coverage/backend-coverage-term.txt`](./evidence/coverage/backend-coverage-term.txt) (bảng `term-missing` từ pytest-cov)
  - [`evidence/coverage/frontend-coverage-summary.json`](./evidence/coverage/frontend-coverage-summary.json) (JSON summary v8 từng tệp)
  - [`evidence/coverage/frontend-coverage-term.txt`](./evidence/coverage/frontend-coverage-term.txt) (bảng tóm tắt Vitest v8)
  - [`evidence/coverage/core-module-coverage.csv`](./evidence/coverage/core-module-coverage.csv) (bảng hợp nhất `71` tệp Core BE + FE)
- Bản JSON đầy đủ kích thước lớn lưu tại kho lưu trữ gốc cục bộ: `.local/final-evidence/hs06-full-evidence-archive/coverage/` (`backend-coverage.json`, `fe-coverage/coverage-final.json`).

---

## 5. Đánh Giá Theo Ngưỡng M07 và Rubric TC2.5

- **`M07` (`>= 30%`)**: **PASS rõ rệt** trên cả Backend (`79.24%` whole / `87.81%` runtime / `86.65%` core) lẫn Frontend (`71.63%` overall lines / `76.12%` core lines).
- **`TC2.5` (Core module line/statement coverage `>= 70%` ở Level 5)**: Cả **Backend Core (`86.65%` stmts, `75.34%` br)** và **Frontend Core (`76.12%` lines, `71.90%` stmts)** đều **đạt ngưỡng `>= 70%`** mà không cần cộng trung bình hay loại trừ `AdminMoviesPage.tsx` (`0%`). *(Lưu ý: tổng mức Rubric `TC2.5` bị giới hạn ở Level 4 bởi chỉ số tỷ lệ tự động hóa `50.00% < 70%` — xem [`HS06_RUBRIC_TRACEABILITY.md`](./HS06_RUBRIC_TRACEABILITY.md).)*
