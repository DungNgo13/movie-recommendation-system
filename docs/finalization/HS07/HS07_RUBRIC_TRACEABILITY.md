# HS07 — Ma Trận Truy Vết Rubric `TC2.6` (CI/CD & Operations)

- **Tiêu chí**: `TC2.6 — CI/CD and Operations` (tối đa `5 / 100` điểm)
- **Nguồn khung Rubric**: Bảng tiêu chí chính thức do Project Owner cung cấp trong tác vụ HS07, đối chiếu cùng [`docs/finalization/FIN-03/OFFICIAL_RUBRIC_REQUIREMENTS.md`](../FIN-03/OFFICIAL_RUBRIC_REQUIREMENTS.md) và [`docs/finalization/FIN-03/METRIC_REGISTRY.md`](../FIN-03/METRIC_REGISTRY.md).
- **Lưu ý nguồn gốc (`SRC-01`)**: Tệp Word Rubric gốc (`Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`) hiện **chưa tồn tại trong workspace** (`BLOCKED_SOURCE_ACCESS` / `PENDING_OWNER_SUPPLIED_FILES`), kể cả sau khi rà soát lại ngày `2026-12-19`. Chưa đối chiếu được nguyên văn từng câu chữ và toàn bộ gating rule của `SRC-01`; không tuyên bố mức điểm hoặc điểm số chính thức khi chưa kiểm tra trực tiếp tệp gốc.
- **Trạng thái xác nhận GVHD (`SUP-02`)**: **`SUP-02 = PENDING_SUPERVISOR_CONFIRMATION`** *(theo dõi riêng biệt, chưa được phê duyệt)*.

---

## 1. Bảng Đánh Giá Định Lượng (`5` Chỉ Số Chính)

| Chỉ số | Ngưỡng L3 | Ngưỡng L4 | Ngưỡng L5 | Giá trị thực tế | Tử số / Mẫu số & Công thức | Phạm vi đo & Loại trừ | Bằng chứng nguồn | Mức đạt phòng thủ được |
|---|---|---|---|---|---|---|---|---|
| **1. Pipeline stages** | `≥ 2` | `≥ 4` | `≥ 6` | **`6` parallel CI jobs** *(+ `0` CD stage)* | Đếm job chạy **song song** trong `.github/workflows/ci.yml`: `Backend Linux (3.12)`, `Backend Linux (3.14)`, `PostgreSQL Integration (PG 16)`, `Frontend Verification (Node 24)`, `TEC Safe Verification & Self-Tests`, `Quality & Security Gates (FIN-06B)` (tương ứng 6 nhóm công đoạn kiểm chứng CI; **KHÔNG phải** pipeline phát hành tuần tự 6 stage) | **Chỉ bao gồm CI**. Thiếu stage Docker build, stage CD deploy và stage post-deploy health check. *(5 lần chạy đầu `#01–#05` chỉ có 5 job; `#06–#39` có 6 job.)* | `evidence/workflows/ci.yml`; `HS07_PIPELINE_INVENTORY.md` | **Level 5 về số lượng CI job (`6 ≥ 6`)** *(kèm lưu ý rõ: **CI-only song song**, không phải 6 stage CI/CD tuần tự; thiếu CD/Docker/health)* |
| **2. Build success rate** | `≥ 60%` | `≥ 80%` | `≥ 90%` | **`71.79%`** *(primary)* | `28 / 39 × 100% = 71.79%` (không loại trừ các lần lỗi thật; `0` cancelled; mọi run `attempt = 1`) | Toàn bộ `39` workflow runs đã hoàn tất trên GitHub Actions từ `2026-12-04` đến `2026-12-18` (mọi branch, mọi trigger). **Không** thay bằng `main`-only (`4/4`) hay job-level (`212/229`) | `HS07_CI_RUN_HISTORY.csv`; `evidence/logs/github_api_summary_20261219.json` | **Level 3 (`71.79% ≥ 60%`, `< 80%`)** |
| **3. Automatic deployments** | `≥ 1` | `≥ 5` | `≥ 10` | **`0`** *(thủ công xác minh: `3`)* | `0` workflow CD tự động + `0` workflow CD `workflow_dispatch` + `0` GitHub Deployments/Environments | **Loại trừ**: `39` CI-only runs (kể cả `#04 workflow_dispatch`), `45` kịch bản mock `FIN-06C2-SCRIPT`, `53` kịch bản mock `FIN-06C3-PRE`, `1` baseline lịch sử chưa có log deploy gốc (`b71b8be`), `1` PR #8 docs-only chưa deploy | `HS07_DEPLOYMENT_HISTORY.csv`; `evidence/logs/github_api_summary_20261219.json`; `evidence/logs/deployment-steps.sanitized.log` | **Chưa đạt Level 3 (`0 < 1`)** theo nghĩa đen "automatic" *(có `3` manual server deploys)* |
| **4. Commit-to-staging duration** | `≤ 60 min` | `≤ 30 min` | `≤ 15 min` | **`N/A (NOT_MEASURED)`** | Không tồn tại môi trường Staging hay pipeline auto-deploy commit → staging | **Nghiêm cấm thay thế** bằng thời gian chạy CI (`130s–251s`, median `174s`) hoặc thời gian deploy Production thủ công (`7m45s`, `37m20s`, `48m30s` — ghi riêng chỉ để tham khảo vận hành) | `evidence/logs/deployment-steps.sanitized.log`; `HS07_PRODUCTION_ENVIRONMENT.md` | **Chưa đạt Level 3 (thiếu môi trường Staging)** |
| **5. Post-deployment monitoring** | Không bắt buộc | Health check | Monitoring và alert | **Smoke check thủ công + `journald`** *(không có `/api/v1/health`)* | `/api/v1/health` → **HTTP `404`**; `GET /api/v1/movies?limit=1` → HTTP `200`; `0` hệ thống monitoring/alert tự động | Đã kiểm chứng trực tiếp mã nguồn `backend/app/main.py` và HTTP probe `2026-12-19T07:53:02Z`. Chưa có Prometheus/Grafana/Uptime-Kuma/Alertmanager/Sentry | `evidence/logs/live_readonly_probe_20261219.txt`; `backend/app/main.py`; `HS07_OPERATIONS_AND_ROLLBACK.md` | **Level 3** *(không bắt buộc)*; **chưa đạt Level 4/5** |

### Bảng Phân Rã Độ Nhạy Cho Chỉ Số `Build success rate` (Chỉ Tham Khảo — Không Thay Thế `28/39`)

| Lát cắt (Sensitivity slice) | Công thức & Tử/Mẫu | Tỷ lệ | Giải thích / Cảnh báo |
|---|---|---:|---|
| **Chỉ số chính — Toàn bộ runs** | `28 / 39` | **`71.79%`** | Mẫu số đầy đủ, bao gồm mọi failure trong giai đoạn hoàn thiện CI & cổng bảo mật (`FIN-06A/B`). |
| Trigger `push` | `12 / 18` | `66.67%` | 6 lỗi (`#01`, `#06`, `#07`, `#08`, `#21`, `#24`). |
| Trigger `pull_request` | `15 / 20` | `75.00%` | 5 lỗi (`#09`, `#22`, `#23`, `#25`, `#26`). |
| Trigger `workflow_dispatch` | `1 / 1` | `100.00%` | Run `#04` (CI-only, cỡ mẫu `n = 1`). |
| Nhánh `main` *(tham khảo `M12.02`)* | `4 / 4` | `100.00%` | Chỉ 4 lần merge PR #5/#6/#7/#8 (`2026-12-16`→`12-18`), cỡ mẫu nhỏ — **không** dùng đại diện cho toàn kỳ CI. |
| Theo Unique SHA (lần chạy cuối mỗi SHA) | `16 / 22` | `72.73%` | Loại trùng push+PR trên cùng commit. |
| Theo từng job riêng lẻ | `212 / 229` | `92.58%` | Đo mức ổn định job (`Backend 3.12`: `38/39`, `Backend 3.14`: `38/39`, `FE`: `39/39`, `PG16`: `35/39`, `TEC`: `38/39`, `Quality/Security`: `24/34`). |

---

## 2. Bảng Đánh Giá Các Yêu Cầu Định Tính (`TC2.6`)

| Yêu cầu định tính | Trạng thái | Minh chứng thực tế | Khoảng trống / Thiếu sót |
|---|---|---|---|
| **Docker packaging** | **`MISSING`** | Không có `Dockerfile` hoặc `docker-compose.yml` trong repository; `DEC-09` xác định Docker là tùy chọn khi triển khai trực tiếp trên VPS Ubuntu | Cần xác nhận bằng văn bản **`SUP-02`** từ GVHD chấp nhận tương đương `systemd + Nginx + PG16 + R2` (nếu rubric gốc bắt buộc Docker cho mức cao). |
| **Secret management** | **`VERIFIED (PARTIAL vs L5)`** | `.env` gitignored; `.env.example` chỉ có khóa mẫu; `ci.yml` dùng khóa ephemeral; `gitleaks` quét full Git history + `7` thư mục (`non_fp=0, dir_hits=0`); `F-01` basic VPS check `PASS` | Chưa dùng Secrets Manager/Vault, chưa có quy trình tự động xoay khóa (key rotation) hay kiểm chứng entropy mật mã. |
| **Versioning** | **`PARTIAL`** | Git 40-char SHAs bất biến (`b71b8be → 9e752da → 035a23b → ef5a493 → 21e5652`); PRs `#1–#8`; `11` Alembic DB revisions (`1780d0eefc59 → e4b8c3f1a907`); JSON schema `Release Manifest v2.0` (cho chuẩn bị/diễn tập) | **`0` Git tags**, **`0` GitHub Releases**. Chưa áp dụng semantic versioning release tag chính thức. |
| **Rollback** | **`VERIFIED_DOCUMENTED_AND_REHEARSED`** | `rollback-movsug.sh`, Runbook `Step 14A/14B`, backup `pg_dump` trước migrate + diễn tập restore PG16 cô lập (`FIN-06C3-B`, `306/306` bản ghi), tương thích rollback `LC-01..LC-13` (`12 PASS`, `1 PASS_WITH_LIMITATIONS`, `0 FAIL`) | Rollback thực tế trên Production chưa từng cần kích hoạt; backup chỉ lưu trên cùng máy chủ (chưa off-host); DB backup không bao gồm media/subtitle vật lý. |
| **Centralized logging** | **`MISSING`** | Ứng dụng dùng Python `logging.getLogger(...)`; VPS có `systemd journald` cục bộ và Nginx logs | Không có hệ thống thu thập log tập trung (Loki/ELK/CloudWatch/Datadog) hay correlation/request ID xuyên suốt. |
| **Deployment distribution throughout semester** | **`PARTIAL / CONCENTRATED`** | Lịch sử phát triển Git trải dài `2026-03-19 → 2026-12-18` (`284` commits, `9` tháng có commit); CI chạy `2026-12-04 → 2026-12-18` (`15` ngày) | `3` lần deploy Production xác minh đều tập trung trong **`2` ngày (`2026-12-16` → `2026-12-17`)** (`+` baseline cũ `b71b8be` quan sát `2026-12-09`/`12-11`). Không rải đều suốt học kỳ. |

---

## 3. Đối Chiếu Bổ Sung Với Các Chỉ Số Nội Bộ `M12.01–M12.06` (`FIN-03`)

| Metric FIN-03 | Ngưỡng nội bộ `FIN-03` | Thực tế xác minh | Đánh giá |
|---|---|---|---|
| `M12.01` | `≥ 6` stages (incl. deploy+smoke) | `6` CI jobs (`0` deploy stage) | `PARTIAL` (đủ `6` CI, thiếu CD) |
| `M12.02` | `≥ 85%` green on protected `main` | `main`: `4/4 = 100%` (tổng 39 runs: `71.79%`) | `PASS` theo phạm vi `main` (`n=4` nhỏ); nêu rõ `71.79%` toàn cục |
| `M12.03` | `≥ 3` deploys (FIN-03 ghi kỳ vọng deploy job) | `3` manual server deploys (`0` GitHub Actions deploy jobs) | `PARTIAL` (đủ số lần thật = 3, nhưng là thủ công) |
| `M12.04` | `GET /api/v1/health` = `200` | `GET /api/v1/health` = `404`; `GET /api/v1/movies?limit=1` = `200` | `FAIL` đối với `/api/v1/health` (`smoke` catalog `PASS`) |
| `M12.05` | Rollback drill `≤ 15 min` | Rehearsal DB restore & forward migrate + PG16 compat `PASS`; chưa có drill rollback live app full-stack tính giờ trên VPS | `PARTIAL` |
| `M12.06` | `DEC-09` disclosure hoặc `SUP-02` sign-off | Đã công khai rõ `DEC-09`; chờ **`SUP-02`** ký xác nhận | `PENDING_SUPERVISOR_SIGN_OFF` |

---

## 4. Mức Điểm Phòng Thủ Cao Nhất (Highest Defensible Rubric Level)

- **Điều kiện đối chiếu gốc**: `SRC-01` (`Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`) **chưa có trong workspace** — đánh giá dưới đây là tạm đối chiếu theo bảng tiêu chí đã cung cấp trong tác vụ đầu và tài liệu `FIN-03`, **chưa khẳng định mức điểm chính thức từ `SRC-01`**.
- **Theo quy tắc tối thiểu chặt trên từng hàng định lượng**: **Chưa đạt trọn vẹn mọi hàng Level 3** do `Automatic deployments = 0 (< 1)` và `Commit-to-staging = N/A (thiếu staging)`.
- **Đánh giá học thuật tổng thể công bằng & trung thực nhất**: **Tương đương Level 2–3 (`Partial Level 3` — CI song song 6 job + tỷ lệ pass `71.79%` + quy trình vận hành/sao lưu/rollback thủ công có kỷ luật trên Production thật HTTPS)**.
- **Trạng thái `SUP-02` (`DEC-09` không dùng Docker)**: **`PENDING_SUPERVISOR_CONFIRMATION`** *(chưa được GVHD phê duyệt; theo dõi tách biệt)*.
- **TUYỆT ĐỐI KHÔNG tuyên bố Level 4, Level 5 hoặc điểm số chính thức cụ thể** trong báo cáo khóa luận hoặc portal nộp bài khi chưa kiểm tra trực tiếp `SRC-01` và chưa có bằng chứng mới cho: CD tự động, staging environment, build success rate `≥ 80%/90%`, `/api/v1/health` + monitoring/alerting, centralized logging, Docker packaging (hoặc waiver `SUP-02`), và phân bổ triển khai đều trong học kỳ.
