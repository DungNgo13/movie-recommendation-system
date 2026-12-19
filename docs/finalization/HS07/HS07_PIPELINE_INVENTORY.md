# HS07 — Kiểm Kê Chi Tiết Pipeline CI/CD

- **Tệp cấu hình duy nhất đang hoạt động**: [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml)
- **Bản sao lưu trong gói HS07**: [`evidence/workflows/ci.yml`](./evidence/workflows/ci.yml)
- **SHA-256**: `323cb99708f13b47c6881acb4ee0f0b4ce4f9d80da2a9f33f3abb06762d7f969`
- **Số dòng / Dung lượng**: `488` dòng / `19,158` bytes
- **Tên hiển thị**: `MovSug CI (Linux & PostgreSQL Verification)`
- **Workflow ID (GitHub)**: `440502945` (`state: active`)
- **Loại pipeline**: **`CI_ONLY_WORKFLOW`** (`0` bước deploy/SSH/Docker/CD)

---

## 1. Triggers, Quyền Hạn, Concurrency & Biến Môi Trường

| Thuộc tính | Cấu hình thực tế trong `ci.yml` | Ghi chú an toàn / vận hành |
|---|---|---|
| `on.push.branches` | `main`, `ci/**`, `quality/**` | Tự động chạy CI khi đẩy mã lên nhánh chính hoặc nhánh CI/chất lượng. **Không** có trigger `release/**`, `fix/**`, `feat/**` trừ khi mở PR hoặc `workflow_dispatch`. |
| `on.pull_request.branches` | `main`, `feat/fin-04d1-local-hls-e2e` | Tự động kiểm tra PR trước khi merge (không dùng `pull_request_target` nguy hiểm). |
| `on.workflow_dispatch` | Bật (không tham số) | Kích hoạt thủ công **chỉ để chạy CI** (thực tế đã chạy 1 lần tại Run `#04` `47657243071`). |
| `permissions` | `contents: read` | Tuân thủ nguyên tắc quyền tối thiểu (least privilege). |
| `concurrency` | `group: ${{ github.workflow }}-${{ github.ref }}`, `cancel-in-progress: true` | Hủy lượt CI cũ khi đẩy commit mới trên cùng ref để tiết kiệm tài nguyên. |
| `env` cấp workflow | `SECRET_KEY` (khóa giả lập ephemeral CI), `TMDB_ENABLE_LIVE_REQUESTS="false"`, `TEC_ALLOW_R2="false"`, `TEC_ALLOW_LOAD_TEST="false"`, `TEC_ALLOW_ZAP="false"` | Cô lập hoàn toàn khỏi Production, R2 live, TMDB live, load test và ZAP. Không dùng GitHub Secrets. |
| Cơ chế phê duyệt triển khai | **Không tồn tại trên GitHub Actions** (`0` Environments, `0` Deployments) | Phê duyệt triển khai thực hiện ngoài GitHub Actions (Project Owner xác nhận runbook trước khi chạy tay trên VPS). PR #5 có GitHub review `APPROVED` (`6372332527`, `hoangrua974`). |

---

## 2. Danh Sách 6 Job & Chi Tiết Các Bước (Workflow Hiện Hành)

| # | Job ID (YAML) | Tên job | Runner / Runtime | Timeout | Các bước chính | Cổng chặn (Blocking?) | Artifact tải lên (`actions/upload-artifact@v4`) |
|---:|---|---|---|---:|---|---|---|
| 1 | `backend-linux` | `Backend Linux (${{ matrix.python-version }})` — ma trận `["3.12", "3.14"]` | `ubuntu-latest` | `20m` | `checkout@v4` → `setup-python@v5` (pip cache) → tạo venv sạch + `pip install -r backend/requirements-dev.txt` + `pip check` + `pip freeze` → kiểm tra isolated import `app.main` → `pytest backend/tests/ --junitxml --cov=app` → *(riêng Py 3.12)* cài thử `requirements-research.txt` + `pip check` | **Có** (import fail, `pip check` fail, pytest fail) | `backend-linux-py3.12`, `backend-linux-py3.14` (`if: always()`) |
| 2 | `postgres-integration` | `PostgreSQL Integration (PG 16)` | `ubuntu-latest` + service `postgres:16-alpine` (ephemeral, healthcheck `pg_isready`) | `20m` | `checkout@v4` → Python `3.12` venv → chờ PG sẵn sàng (`30` lần thử) → `backend/scripts/init_db.py` (Option A bootstrap) → reset schema public → `backend/scripts/validate_migration_pg.py --confirm-disposable` → `pytest` (`test_postgres_integration.py`, `test_db_bootstrap.py`, `test_auth_security.py -k postgres`) → kiểm tra JUnit XML **`failures=0, errors=0, skipped=0`** | **Có** (`REQUIRE_POSTGRES_TESTS=1`, zero-skip gate) | `postgres-integration-artifacts` (`if: always()`) |
| 3 | `frontend-verification` | `Frontend Verification (Node 24)` | `ubuntu-latest` / Node `24` (npm cache) | `15m` | `checkout@v4` → `npm ci` → `npm run lint` (`ESLint`) → `npx tsc --noEmit` → `npx vitest run --coverage` + JUnit → `npm run build` (`vite build`) | **Có** (lint/tsc/test/build fail) | `frontend-verification-artifacts` (`if: always()`) |
| 4 | `tec-verification` | `TEC Safe Verification & Self-Tests` | `ubuntu-latest` / Py `3.12` + Node `24` | `20m` | Cài venv BE + `npm --prefix frontend ci` → `python -m test_center doctor` → `python -m test_center run --suite all-safe` → `pytest test_center/tests/ --junitxml` | **Có** (suite fail hoặc self-test fail) | `tec-verification-artifacts` (`if: always()`) |
| 5 | `quality-security-gates` | `Quality & Security Gates (FIN-06B)` | `ubuntu-latest` / Py `3.12` + Node `24`, `fetch-depth: 0` | `15m` | Ruff critical (`E9,F63,F7,F82`) → Ruff debt ceiling (`<= 871`) → Bandit SAST (`0 HIGH`, `MEDIUM` chỉ cho phép `B608` đã duyệt tại `migrate_sqlite_to_pg.py`) → `npm audit` (`--omit=dev --audit-level=high`, `--audit-level=critical`) → `jscpd@4.0.8` (`<= 3%`) → `gitleaks v8.30.1` (`git .` + `dir` tách riêng `7` thư mục, allowlist đúng 2 fingerprint Alembic revision + `scope_matrix.csv` dòng 2,5) → `pip-audit -r backend/requirements.txt --desc on` | **Có** (tất cả 7 cổng đều fail job nếu vi phạm) | `quality-security-gate-artifacts` (`if: always()`) |

*Ghi chú số lượng & mô hình thực thi*: Job `backend-linux` mở rộng ma trận thành **2 job thực thi** (`3.12` và `3.14`), nên tổng cộng có **`6` job thực thi SONG SONG** mỗi lần chạy (từ Run `#06` trở đi). **KHÔNG có từ khóa `needs:` nối phụ thuộc giữa 6 job** — do đó đây là **6 CI job song song**, **KHÔNG phải** pipeline phát hành tuần tự 6 giai đoạn (chỉ các *step* bên trong từng job mới chạy tuần tự).

---

## 3. Ánh Xạ `6` Nhóm Công Đoạn Kỹ Thuật (Pipeline Stages) & Các Công Đoạn Còn Thiếu

| Công đoạn chuẩn CI/CD | Trạng thái trong `ci.yml` | Chi tiết ánh xạ thực tế |
|---|---|---|
| Build / Cài đặt phụ thuộc & kiểm tra import | **CÓ** | `pip install` + `pip check` + isolated `app.main` import; `npm ci` + `npm run build` |
| Lint & Static Analysis | **CÓ** | `ESLint`, `tsc --noEmit`, `Ruff` critical + debt ceiling (`<= 871`), `jscpd <= 3%` |
| Automated Testing & Coverage | **CÓ** | `pytest` (Py 3.12/3.14 + `--cov=app`), `Vitest` (`--coverage`), `TEC all-safe` + self-tests |
| Database Migration & Integration | **CÓ** | Service `postgres:16-alpine`, `init_db.py`, `validate_migration_pg.py`, zero-skip PG16 gate |
| Security & Dependency Scanning | **CÓ** | `Bandit` SAST, `gitleaks` full git history + dir scan, `npm audit`, `pip-audit` |
| Packaging (Frontend bundle + CI artifacts) | **CÓ (MỘT PHẦN)** | `vite build` + `actions/upload-artifact@v4`; **KHÔNG** build Docker image / OCI container |
| **DAST / ZAP Dynamic Security Scan** | **KHÔNG** | `TEC_ALLOW_ZAP: "false"` |
| **Staging Deployment** | **KHÔNG** | Không có môi trường Staging |
| **Production Automatic Deployment (CD)** | **KHÔNG** | Triển khai thủ công ngoài GitHub Actions |
| **Post-Deploy Health Check & Auto-Rollback** | **KHÔNG** | Không có `/api/v1/health`, chỉ smoke test thủ công sau cutover |

---

## 4. Lịch Sử Tiến Hóa Tệp `.github/workflows/ci.yml` (`6` Commits)

| Ngày (`ICT`) | Commit | Thay đổi chính |
|---|---|---|
| `2026-12-04 12:18` | `951a8c3` | Khởi tạo `ci.yml` (`309` dòng, `5` jobs: BE 3.12/3.14, PG16, FE Node 24, TEC) |
| `2026-12-05 11:06` | `47c4ebe` | Siết cô lập test, xác thực migration và hardening CI gates (`+17` dòng) |
| `2026-12-06 21:23` | `f4c1314` | Bổ sung job thứ 6 `quality-security-gates` (`+132/-2` dòng) |
| `2026-12-07 13:27` | `87a4b33` | Thêm trigger `quality/**`, Ruff debt ceiling, chặn `pip-audit` trung thực |
| `2026-12-07 13:30` | `8300719` | Tách `gitleaks dir` quét từng thư mục nguồn riêng biệt (sửa lỗi `#06`) |
| `2026-12-15 11:06` | `a35d570` | Allowlist chính xác `2` fingerprint false positive Alembic revision lịch sử (sửa lỗi `#21–#26`) |
