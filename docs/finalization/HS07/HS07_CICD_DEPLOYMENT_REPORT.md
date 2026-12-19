# Báo Cáo Minh Chứng HS07 — CI/CD, Triển Khai và Vận Hành Production (MovSug / Laetus)

- **Dự án**: MovSug / Laetus — Hệ thống Gợi ý và Phát phim Trực tuyến (`DungNgo13/movie-recommendation-system`)
- **Môi trường Production công khai**: <https://tltn.laetus.io.vn>
- **Tiêu chí Rubric**: `TC2.6 — CI/CD và Vận hành` (tối đa `5` điểm / `100` điểm)
- **Yêu cầu học thuật**: *"Tệp cấu hình pipeline, lịch sử các lần chạy và triển khai, link môi trường đã triển khai."*
- **Hạn nộp Project Tracking**: `25/12/2026, 22:35`
- **Ngày kiểm toán lập hồ sơ**: `2026-12-19` (`UTC+7`)
- **Trạng thái hiện tại**: **`HS07_STATUS = READY_FOR_FINAL_OWNER_APPROVAL`** *(hồ sơ nộp đã đầy đủ ảnh chụp xác thực do Owner cung cấp, đối chiếu Rubric từ nguồn thứ cấp do Owner chuyển lại, kiểm tra toàn vẹn & làm sạch xong; **chưa** đánh dấu `CLOSED`)*
- **Xác nhận GVHD (`SUP-02` — kiến trúc VPS không dùng Docker theo `DEC-09`)**: **`SUP-02 = PENDING_SUPERVISOR_CONFIRMATION`** *(theo dõi độc lập, **chưa** được phê duyệt)*
- **Bối cảnh đóng băng**: `Production Cutover = CLOSED` (`2026-12-17T15:09:56+07:00`), `Feature Freeze = ACTIVE`, `M05 = CLOSED (PASS 5/5)`

> [!IMPORTANT]
> **Nguyên tắc trung thực học thuật & phạm vi kiểm toán:**
> - Toàn bộ quá trình lập HS07 là kiểm toán **CHỈ ĐỌC (`READ-ONLY`)** trên mã nguồn ứng dụng và hạ tầng Production; không sửa code chức năng, không merge/push/deploy/restart/migrate, không kích hoạt deploy giả tạo, không sửa các gói minh chứng đã nghiệm thu trước đó (như `M05_PRODUCTION_EVIDENCE_FINAL.zip`).
> - Tách biệt tuyệt đối giữa **CI-only workflow** (`39` lần chạy), **mô phỏng/dry-run** (`45 + 53 = 98` kịch bản mock), **triển khai thủ công lên server** (`3` lần đã xác minh nhật ký + `1` baseline lịch sử chưa có log deploy gốc) và **triển khai tự động CD** (**`0` lần**).
> - Không phơi bày mật khẩu, token, khóa riêng, username hệ điều hành máy chủ, địa chỉ IP nội bộ/proxy hay cổng SSH nhạy cảm trong hồ sơ nộp.

---

## 1. Tóm Tắt Điều Hành (Executive Summary)

1. **Cấu hình CI thực tế**: Repository có **01** tệp GitHub Actions workflow hoạt động: [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml) (bản sao đính kèm tại [`evidence/workflows/ci.yml`](./evidence/workflows/ci.yml), `488` dòng, SHA-256 `323cb99708f13b47c6881acb4ee0f0b4ce4f9d80da2a9f33f3abb06762d7f969`). Workflow này chỉ thực hiện **CI** (`permissions: contents: read`, không có bước SSH/rsync/CD deploy nào).
2. **Kiến trúc CI 6 job / 6 nhóm công đoạn**: Trong cấu hình hiện hành (`2026-12-07` đến `2026-12-18`), mỗi lần chạy gồm **6 job song song** trên `ubuntu-latest`: `Backend Linux (3.12)`, `Backend Linux (3.14)`, `PostgreSQL Integration (PG 16)`, `Frontend Verification (Node 24)`, `TEC Safe Verification & Self-Tests`, và `Quality & Security Gates (FIN-06B)`. *(Lưu ý: 5 lần chạy đầu từ `2026-12-04` đến `2026-12-06` có 5 job, trước khi thêm job thứ 6.)*
3. **Lịch sử & tỷ lệ thành công CI (đối chiếu trực tiếp GitHub REST API ngày `2026-12-19`)**:
   - Tổng số workflow run đã hoàn tất: **`39` runs** (`2026-12-04` → `2026-12-18`), tất cả đều `run_attempt = 1`.
   - **Tỷ lệ thành công toàn bộ runs (chỉ số chính)**: **`28 / 39 = 71.79%`** (`11` failure, `0` cancelled). Đạt ngưỡng **Level 3 (`≥ 60%`)**, dưới Level 4 (`≥ 80%`).
   - Phân rã tham khảo (không dùng để che giấu mẫu số chính): theo trigger `push` `12/18 (66.67%)`, `pull_request` `15/20 (75.00%)`, `workflow_dispatch` `1/1 (100%)`; riêng nhánh `main` `4/4 (100%, n=4)`; theo job `212/229 (92.58%)`; theo SHA duy nhất (lần chạy cuối) `16/22 (72.73%)`.
4. **Lịch sử triển khai thực tế**:
   - **Triển khai tự động CD (`GitHub Actions Deployments / Environments / Releases / Tags`)**: **`0`** *(đối chiếu GitHub API: `deployments=0`, `environments=0`, `releases=0`, `tags=0`)*.
   - **Workflow triển khai kích hoạt thủ công (`workflow_dispatch` CD)**: **`0`** *(lần chạy `workflow_dispatch` `#04` chỉ là CI)*.
   - **Triển khai thủ công lên Production có log xác minh**: **`3` lần** trong đợt Cutover & Hotfix (`2026-12-16` → `2026-12-17`):
     1. `9e752da28bc348de71fc52d9688c5c7bf8b79707` (PR #5 Cutover, migrate DB `c9f1d4e8a723 → e4b8c3f1a907`, `2026-12-16 21:20:32 → 21:33:43 +07:00`)
     2. `035a23ba8aaaf97ad3091004c3a9dcf87921c696` (PR #6 Hotfix #1, `2026-12-17 09:24:49 +07:00`)
     3. `ef5a4930712f03ccb2eec3d50a789d464e522554` (PR #7 Hotfix #2 — **bản Production đang chạy**, `2026-12-17 12:55:38 +07:00`, đóng cutover lúc `15:09:56 +07:00`)
   - **Baseline thủ công lịch sử trước Cutover**: `b71b8bec27f323aae1f69ac5e65cf0fe4c56d0e2` (DB `c9f1d4e8a723`), quan sát đang chạy ngày `2026-12-09`/`2026-12-11` — không tính vào số lần deploy đã xác minh log.
   - **Mô phỏng / dry-run**: `45/45` (`FIN-06C2-SCRIPT`) + `53/53` (`FIN-06C3-PRE`) kịch bản mock sandbox — **loại trừ hoàn toàn** khỏi số lượng triển khai.
5. **Danh tính bản phát hành Production**:
   - **Runtime SHA đang phục vụ**: `ef5a4930712f03ccb2eec3d50a789d464e522554` (khớp live bundle `/assets/index-Dc2_WCm4.js` và `/assets/index-BmechDy9.css` xác nhận lại lúc `2026-12-19T07:53:02Z`).
   - **Lưu ý phân biệt với `origin/main`**: Nhánh `origin/main` hiện ở `21e56522b720e7bba0ded7620718e5b7520a3bf4` (PR #8 chỉ cập nhật 1 tệp tài liệu `TEST_AUTOMATION_TRACEABILITY.csv` ngày `2026-12-18`), **chưa triển khai lại** lên runtime Production và không cần triển khai lại.
   - **Alembic DB Revision**: `e4b8c3f1a907` (PostgreSQL `16.16`, `11` migrations, `14` bảng nghiệp vụ — đối chiếu từ `FINAL_RELEASE_ACCEPTANCE.txt` và `deployment-steps.log`; không truy vấn trực tiếp DB Production trong kiểm toán này).
6. **Đánh giá mức Rubric `TC2.6` (đối chiếu chi tiết tại [`HS07_OFFICIAL_RUBRIC_RECONCILIATION.md`](./HS07_OFFICIAL_RUBRIC_RECONCILIATION.md))**:
   - **Nguồn đối chiếu**: `RUBRIC_SOURCE_VERIFICATION = OWNER_REPORTED_SECONDARY_SOURCE` (ChatGPT đã kiểm tra trực tiếp `SRC-01` `.docx` theo Owner; tệp gốc chưa có tại `.local/graduation-inputs/` để agent tự kiểm lại).
   - **Kết luận**: **`TC2_6_ALIGNMENT = PARTIAL_LEVEL_3_ALIGNMENT`**. MovSug đạt các yêu cầu CI của Level 3 (`6` CI jobs song song ≥ 2, CI build/test tự động, tỷ lệ pass `71.79% ≥ 60%`, mô tả định tính L3 cho phép deploy thủ công), nhưng có **`0`** lần deploy tự động nên chưa đạt yêu cầu định lượng `≥ 1` automated deployment của Level 3. *(Thời gian lên staging không áp dụng ở L3 theo nguồn đối chiếu; chỉ tính từ L4 ≤ 30 phút và L5 ≤ 15 phút.)*
   - **Cổng chặn `G6`**: **`G6 = NOT_TRIGGERED_AS_OF_2026-12-19`** (workflow `ci.yml` đang `active`, run `#39` ngày `2026-12-18` đạt `success`; cần giữ CI hoạt động đến ngày bảo vệ `2027-01-21`).
   - **Không** gán điểm số chính thức và **không** tuyên bố Level 4 hoặc Level 5. **`SUP-02`** theo dõi riêng ở trạng thái **`PENDING_SUPERVISOR_CONFIRMATION`**.

---

## 2. Nguồn Minh Chứng Đã Kiểm Tra

| Nhóm nguồn | Đường dẫn / URL | Loại kiểm chứng |
|---|---|---|
| GitHub Workflow Config | `.github/workflows/ci.yml` | Đọc trực tiếp tệp thật + lịch sử git (6 commit từ `951a8c3` → `a35d570`) |
| GitHub REST API (read-only) | `https://api.github.com/repos/DungNgo13/movie-recommendation-system/...` | Thu thập `1` workflow, `39` runs, `229` jobs, `8` PRs, PR reviews, `0` deployments/environments/releases/tags (ngày `2026-12-19`) |
| Nhật ký Cutover & Nghiệm thu Production | `.local/final-evidence/deployment-steps.log`, `FINAL_RELEASE_ACCEPTANCE.txt`, `M10_production_performance.json`, `final-public-catalog.json`, `final-public-index.html` | Đọc trực tiếp & đối chiếu SHA-256 |
| Thăm dò trực tuyến read-only | `https://tltn.laetus.io.vn/` (`HEAD`), `/api/v1/health` (`GET`), `/api/v1/movies?limit=1` (`GET`) | Thực hiện ngày `2026-12-19T07:53:02Z` (không auth, không thay đổi dữ liệu) |
| Hồ sơ vận hành, backup & diễn tập PG16 | `.local/fin-06c1-manual-r2/*`, `.local/fin-06c3-a/*`, `.local/fin-06c3-b/*`, `.local/fin-product-release-readiness/*` | Đọc báo cáo backup/restore, runbook `PRODUCTION_RELEASE_RUNBOOK.md`, `deploy-movsug.sh`, `rollback-movsug.sh` |
| Hồ sơ mô phỏng (loại trừ khỏi deploy) | `.local/fin-06c2-script/SIMULATION_TEST_RESULTS.md`, `.local/fin-06c3-pre/fin06c3_pre_summary.json` | Đọc để tách bạch rõ mock/dry-run (`45` + `53`) |
| Minh chứng M05 đã đóng (bảo toàn nguyên vẹn) | `.local/final-evidence/M05_FINAL_OWNER_ACCEPTANCE.md`, `M05_PRODUCTION_EVIDENCE_FINAL.zip` | Tham chiếu chéo SHA-256 (`7f4777ba...`) và trích sao 1 ảnh giao diện Production công khai sạch |
| Quy chuẩn Rubric nội bộ | `docs/finalization/FIN-03/CICD_ACCEPTANCE_SPECIFICATION.md`, `OFFICIAL_RUBRIC_REQUIREMENTS.md`, `METRIC_REGISTRY.md` & [`HS07_OFFICIAL_RUBRIC_RECONCILIATION.md`](./HS07_OFFICIAL_RUBRIC_RECONCILIATION.md) | Đối chiếu `DEC-03`, `DEC-09`, `SUP-02`, `M12.01..M12.06` (`RUBRIC_SOURCE_VERIFICATION = OWNER_REPORTED_SECONDARY_SOURCE`) |
| Ảnh chụp màn hình xác thực | `evidence/screenshots/` (chi tiết nguồn gốc tại [`SCREENSHOT_PROVENANCE.md`](./evidence/screenshots/SCREENSHOT_PROVENANCE.md)) | `6` ảnh lịch sử GitHub Actions + `1` ảnh Run `#37` (`49982582838`) do Owner cung cấp + `1` ảnh Production từ gói `M05` |

---

## 3. Kiến Trúc CI/CD Thực Tế (Phân Biệt Thiết Kế vs Thực Tế)

Tài liệu thiết kế cũ tại `FIN-03` (`CICD_ACCEPTANCE_SPECIFICATION.md`) từng đề xuất pipeline 7 giai đoạn có `.github/workflows/ci-cd.yml` tự động SSH deploy. **Thực tế triển khai đã chọn mô hình CI tự động trên GitHub Actions kết hợp triển khai VPS thủ công có khóa và runbook kiểm soát (`DEC-03` + `B04`):**

```mermaid
flowchart LR
    DEV["Developer Push / PR\n(main, ci/**, quality/**)"] --> GHA["GitHub Actions\n.github/workflows/ci.yml\n(CI-ONLY, contents:read)"]
    subgraph CI["6 Job CI Song Song (ubuntu-latest)"]
        J1["Backend Linux\n(Python 3.12)"]
        J2["Backend Linux\n(Python 3.14)"]
        J3["PostgreSQL 16\nIntegration & Alembic"]
        J4["Frontend Verification\n(Node 24 + Build)"]
        J5["TEC Safe Suite\n& Self-Tests"]
        J6["Quality & Security\n(Ruff, Bandit, Audit, jscpd, gitleaks)"]
    end
    GHA --> CI
    CI --> ART["Uploaded CI Artifacts\n(JUnit, Coverage, JSON Reports)"]
    GHA -. "KHÔNG có CD tự động\n(0 Deployments / 0 SSH steps)" .-> MAN["Thủ công bởi Project Owner\n(Runbook + Shared Lock + pg_dump)"]
    MAN --> VPS["Production VPS (Ubuntu)\nCloudflare -> Nginx -> systemd/Uvicorn (1 worker)\nPostgreSQL 16.16 + Local HLS + R2 Source"]
    VPS --> URL["https://tltn.laetus.io.vn\n(SHA: ef5a4930 | DB: e4b8c3f1a907)"]
```

---

## 4. Tổng Hợp Lịch Sử CI & Nguyên Nhân Các Lần Thất Bại

Trong `39` lần chạy `.github/workflows/ci.yml` (`2026-12-04` → `2026-12-18`), có `28` lần `success` và `11` lần `failure`. Chi tiết từng lần chạy lưu tại [`HS07_CI_RUN_HISTORY.csv`](./HS07_CI_RUN_HISTORY.csv).

| Nhóm lần lỗi | Run ID (số lần) | SHA | Nguyên nhân kỹ thuật xác thực | Khắc phục |
|---|---|---|---|---|
| Baseline CI đầu tiên | `47273033191` (`#01`) | `951a8c3` | Thiếu dummy `R2_*` env trong `test_movie_source_status.py` (BE 3.12/3.14, TEC) và lỗi cross-loop `asyncio.Queue` trên test PG16 | Sửa ở `47c4ebe` (`#02` PASS `5/5`) |
| Lỗi cú pháp `gitleaks dir` | `47763887772` (`#06`) | `87a4b33` | Gọi `gitleaks dir` nhiều thư mục trong 1 lệnh khiến quét cả `.git/` | Sửa ở `8300719` |
| Cổng chặn `pip-audit` | `47764289938`, `47764984833`, `47764993985` (`#07–#09`) | `8300719`, `bb69d3c` | `3` lỗ hổng trên `python-jose 3.5.0` & `ecdsa 0.19.2` (cố ý chặn để Owner quyết định) | Chuyển sang `PyJWT==2.15.1` ở `1adb825` (`#10` PASS `6/6`) |
| PG16 + gitleaks false positive | `49453287992`, `49453295085`, `49453298423` (`#21–#23`) | `5360889` | Kiểm thử PG16 fail (bootstrap head/subtitle concurrency) + `gitleaks` nhận nhầm 2 mã Alembic revision công khai | Sửa PG16 ở `b3efe09`; allowlist chính xác 2 fingerprint ở `a35d570` |
| gitleaks false positive còn lại | `49456589181`, `49456594152`, `49456596619` (`#24–#26`) | `b3efe09` | PG16 đã xanh; `gitleaks` vẫn chặn 2 mã Alembic revision công khai | Allowlist chính xác 2 fingerprint ở `a35d570` (`#27` PASS `6/6`) |

*Ghi chú thời gian thực thi CI*: `min = 130s`, `median = 174s (2.90 phút)`, `mean = 180.67s (3.01 phút)`, `max = 251s (4.18 phút)`. **Không dùng thời gian CI này thay thế cho chỉ số `Commit-to-staging duration` của Rubric.**

---

## 5. Vận Hành, Bảo Mật, Sao Lưu, Khôi Phục & Giới Hạn

Chi tiết đầy đủ nằm tại [`HS07_PRODUCTION_ENVIRONMENT.md`](./HS07_PRODUCTION_ENVIRONMENT.md) và [`HS07_OPERATIONS_AND_ROLLBACK.md`](./HS07_OPERATIONS_AND_ROLLBACK.md). Tóm tắt các điểm cốt lõi:

- **Quản trị bí mật (`Secret Management`)**: `.env` nằm trong `.gitignore`; `.env.example` chỉ chứa tên biến mẫu; `ci.yml` chỉ dùng khóa tạm (`ephemeral`); `gitleaks` quét toàn bộ lịch sử Git và `7` thư mục mã nguồn (`non_fp=0, dir_hits=0` sau allowlist có bằng chứng); kiểm tra cấu hình bí mật cơ bản `F-01` trên VPS đạt `PASS` *(giới hạn: chưa dùng Vault/Secrets Manager, chưa chứng minh entropy hay xoay khóa định kỳ)*.
- **Sao lưu & Diễn tập khôi phục DB**:
  - Diễn tập trên cụm PG `16.16` cô lập (`FIN-06C3-B`, `2026-12-15`): backup `113,126 bytes` (`0600`, SHA-256 `04e5d56d...`), khôi phục sạch `13` bảng / `306` bản ghi, nâng cấp thử nghiệm `c9f1d4e8a723 → d7e2a4b9c106 → e4b8c3f1a907` bảo toàn `306/306` bản ghi (`PASS`).
  - Tại cutover thực tế (`2026-12-16`): sao lưu `movie_recommendation_20261216_212016.dump` được xác minh trước khi chạy `alembic upgrade head` (`21:32:23 → 21:32:29`, `6` giây).
- **Khả năng Rollback**: Kịch bản `rollback-movsug.sh`, Runbook Bước `14A/14B`, kiểm chứng tương thích PG16 rollback (`LC-01..LC-13`: `12 PASS`, `1 PASS_WITH_LIMITATIONS`, `0 FAIL`) hỗ trợ rollback runtime `b71b8bec` đối với DB `e4b8c3f1a907` trong điều kiện ràng buộc. *(Chưa từng phải kích hoạt rollback thật trong Cutover ngày `2026-12-16`–`17`.)*
- **Khoảng trống vận hành cần nêu trung thực**:
  1. **Không có Docker packaging** (`Dockerfile` / `docker-compose.yml` vắng mặt; cần `SUP-02` xác nhận từ GVHD theo `DEC-09`).
  2. **Không có CD tự động & môi trường Staging** (`0` auto-deploy; không có staging để đo thời gian triển khai cho L4/L5).
  3. **Thiếu endpoint `/api/v1/health`** (trả HTTP `404` xác nhận lại ngày `2026-12-19T07:53:02Z`).
  4. **Thiếu giám sát tập trung & cảnh báo tự động** (chỉ có log cục bộ `journald` và Nginx log; chưa có Prometheus/Grafana/Sentry/Alertmanager/ELK).
  5. **Backup DB cùng máy chủ** (chưa có off-host backup tự động; chưa bao gồm backup tệp media/subtitle vật lý).
  6. **Phân bổ triển khai tập trung cuối kỳ** (toàn bộ 3 lần deploy xác minh đều nằm trong `2026-12-16` → `2026-12-17`; tuy lịch sử commit trải dài từ `2026-03-19` đến `2026-12-18`).

---

## 6. Bảng Phân Biệt 6 Ranh Giới Học Thuật Bắt Buộc

Để tránh hiểu nhầm hoặc phóng đại khi bảo vệ trước hội đồng, báo cáo này tách bạch rạch ròi 6 cặp khái niệm sau:

| Cặp khái niệm | Thực tế đã xác minh ở MovSug | Điều TUYỆT ĐỐI KHÔNG được gộp chung |
|---|---|---|
| **1. CI vs CD** | Có **CI** tự động trên GitHub Actions ([`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml), `39` runs). **KHÔNG có CD** (`0` deploy workflows, `0` GitHub Deployments/Environments). | Không gọi `MovSug CI` là pipeline "CI/CD tự động end-to-end". |
| **2. Manual vs Automated Deployments** | **`3`** lần triển khai Production thủ công có log xác minh (`9e752da`, `035a23b`, `ef5a493`) + `1` baseline cũ chưa có log deploy gốc (`b71b8be`). **`0`** lần triển khai tự động. | Không cộng `3` lần deploy thủ công, `39` CI runs (kể cả `#04 workflow_dispatch`), hay `98` mock dry-run vào số lần *automatic deployment*. |
| **3. Parallel CI Jobs vs Sequential Pipeline Stages** | `.github/workflows/ci.yml` định nghĩa **6 job chạy SONG SONG** (`backend-linux` `3.12`/`3.14`, `postgres-integration`, `frontend-verification`, `tec-verification`, `quality-security-gates`). Chỉ các *step* bên trong từng job mới chạy tuần tự. | Không mô tả 6 job song song thành pipeline phát hành tuần tự 6 giai đoạn có cổng nối tiếp (build → test → scan → stage → prod). |
| **4. Historical Deployment Evidence vs Live Observations** | Bằng chứng cutover (`deployment-steps.log`, `FINAL_RELEASE_ACCEPTANCE.txt`) ghi nhận sự kiện ngày `2026-12-16`–`17` (kể cả DB revision `e4b8c3f1a907`). Quan sát live read-only ngày `2026-12-19T07:53:02Z` chỉ xác nhận HTTP `/`, `/api/v1/health`, `/api/v1/movies?limit=1` và HTML bundle `/assets/index-Dc2_WCm4.js`. | Không tuyên bố HS07 đã truy vấn trực tiếp bảng `alembic_version` trên DB Production hay đã kiểm tra lại toàn bộ dịch vụ VPS nội bộ vào ngày `2026-12-19`. |
| **5. Documented/Rehearsed Rollback vs Actual Production Rollback** | Có script `rollback-movsug.sh`, Runbook `Step 14A/14B`, diễn tập khôi phục PG16 cô lập (`FIN-06C3-B`, `306/306` bản ghi) và tương thích `LC-01..13` (`12 PASS`, `1 PASS_WITH_LIMITATIONS`). **Số lần rollback thực tế đã thực thi trên Production = `0`.** | Không tuyên bố đã chứng minh thời gian rollback toàn hệ thống (app + Nginx + DB) trực tiếp trên Production live. |
| **6. Historical `M10` Measurements vs Current HTTP Probes** | `M10` đo ngày `2026-12-17T13:49:39+07:00` (`5` warmup + `20` reqs, `catalog_total = 27`, `p95 = 327.671 ms`, `20/20 HTTP 200`). Probe ngày `2026-12-19T07:53:02Z` chỉ là `1` `HEAD /`, `1` `GET /api/v1/health` (`404`), `1` `GET /api/v1/movies?limit=1` (`200`, `total = 29`). | Không dùng probe đơn lẻ ngày `2026-12-19` làm phép đo hiệu năng mới thay thế `M10`, cũng không gán ngược `total = 29` cho mẫu `M10` ngày `2026-12-17`. |

---

## 7. Kết Luận, Ảnh Chụp Đã Đính Kèm & Hạng Mục Theo Dõi

- Toàn bộ bằng chứng kỹ thuật, lịch sử chạy CI, lịch sử triển khai, báo cáo đối chiếu Rubric và ảnh chụp màn hình xác thực đã được tập hợp, làm sạch và kiểm tra SHA-256; không phát sinh thay đổi mã nguồn hay triển khai mới.
- **Ảnh chụp màn hình xác thực đã đính kèm** (xem [`evidence/screenshots/SCREENSHOT_PROVENANCE.md`](./evidence/screenshots/SCREENSHOT_PROVENANCE.md)):
  1. **Lịch sử GitHub Actions (39 runs)**: `6` ảnh [`p01`](./evidence/screenshots/HS07_01_GITHUB_ACTIONS_HISTORY_p01.png) … [`p06`](./evidence/screenshots/HS07_01_GITHUB_ACTIONS_HISTORY_p06.png) do Owner cung cấp ngày `2026-12-19`.
  2. **Chi tiết CI Run `#37` (`49982582838`, `ef5a493`, `6/6` xanh, `2m 59s`)**: [`HS07_02_CI_RUN_SUCCESS.png`](./evidence/screenshots/HS07_02_CI_RUN_SUCCESS.png) do Owner cung cấp ngày `2026-12-19`.
  3. **Giao diện Production trực tiếp (`https://tltn.laetus.io.vn`)**: [`prod_cs_05_ui_vi_cold_start.png`](./evidence/screenshots/prod_cs_05_ui_vi_cold_start.png) sao chép nguyên trạng từ gói `M05` đã nghiệm thu.
- **Hạng mục theo dõi riêng (không chặn việc nộp hồ sơ HS07)**:
  1. Bản cục bộ `SRC-01` (`Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`) không nằm tại `.local/graduation-inputs/`; đối chiếu hiện giữ nhãn **`RUBRIC_SOURCE_VERIFICATION = OWNER_REPORTED_SECONDARY_SOURCE`**.
  2. **`SUP-02 = PENDING_SUPERVISOR_CONFIRMATION`** (`DEC-09` — kiến trúc VPS Ubuntu/systemd/Nginx/PG16/R2 không dùng Docker); **chưa** được xem là đã chấp thuận.
- **Trạng thái hiện tại**: **`HS07_STATUS = READY_FOR_FINAL_OWNER_APPROVAL`** (xem mẫu ký duyệt tại [`HS07_FINAL_OWNER_ACCEPTANCE.md`](./HS07_FINAL_OWNER_ACCEPTANCE.md); **chưa** đánh dấu `CLOSED`).
