# HS07 — Nội Dung Nộp Bài (Tiếng Việt — Ngắn Gọn, Sẵn Sàng Dán)

**Hồ sơ minh chứng HS07 — CI/CD, Lịch sử chạy/triển khai và Môi trường Production (MovSug / Laetus)**

- **Repository**: `https://github.com/DungNgo13/movie-recommendation-system`
- **Môi trường Production**: `https://tltn.laetus.io.vn` (HTTP `200 OK`, Cloudflare HTTPS, xác minh live `2026-12-19T07:53:02Z`)
- **Runtime Release SHA**: `ef5a4930712f03ccb2eec3d50a789d464e522554` *(khớp live bundle `/assets/index-Dc2_WCm4.js`; khác `origin/main` `21e56522` — PR #8 chỉ sửa 1 tệp tài liệu, chưa deploy lại)*
- **Database Revision**: `e4b8c3f1a907` *(PostgreSQL `16.16`, `11` migrations, `14` bảng — tham chiếu từ nhật ký cutover/acceptance, không truy vấn trực tiếp DB sống trong kiểm toán HS07)*
- **Tệp cấu hình CI**: `.github/workflows/ci.yml` (`488` dòng, SHA-256 `323cb99708f13b47c6881acb4ee0f0b4ce4f9d80da2a9f33f3abb06762d7f969`) — **`6` job CI chạy SONG SONG** (`permissions: contents: read`, không có `needs:`, không có bước CD tự động).
- **Lịch sử chạy CI (`2026-12-04` → `2026-12-18`)**: **`39`** runs (**`28`** thành công, **`11`** thất bại, `0` hủy) — tỷ lệ thành công chính **`28/39 = 71.79%`** (`main`: `4/4`, job-level: `212/229 = 92.58%`). Run tương ứng bản Production `ef5a4930`: [49982582838](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/49982582838) (`6/6` job `success`, `179s`).
- **Lịch sử triển khai (tách bạch theo loại)**:
  - **Triển khai tự động CD**: **`0`** (`deployments=0`, `environments=0`, `releases=0`, `tags=0`).
  - **Triển khai thủ công Production xác minh log**: **`3`** (`9e752da` Cutover `2026-12-16` migrate `c9f1d4e8a723 → e4b8c3f1a907`; `035a23b` Hotfix #1 `2026-12-17`; `ef5a493` Hotfix #2 `2026-12-17`, đóng Cutover `15:09:56+07:00`).
  - **Loại trừ khỏi số liệu deploy**: `1` baseline cũ không có log deploy gốc (`b71b8be`), `39` CI-only runs (kể cả `#04 workflow_dispatch`), và `98` kịch bản mock sandbox (`45` + `53`).
- **Vận hành, hiệu năng & rollback**:
  - `M10` lịch sử (`2026-12-17`): `GET /api/v1/movies` `20/20 HTTP 200`, `p95 = 327.671 ms`, `catalog_total = 27`. *(Phân biệt với probe đơn lẻ `2026-12-19`: `HEAD /` `200`, `GET /api/v1/movies?limit=1` `200`, `total = 29`, `GET /api/v1/health` `404`.)*
  - Có `pg_dump` trước migrate, diễn tập restore PG16 cô lập (`306/306` bản ghi), và script/runbook rollback (`LC-01..13`: `12 PASS`, `1 PASS_WITH_LIMITATIONS`). Số lần rollback thực tế trên Production = **`0`**.
- **Hạn chế công khai & hạng mục chờ**:
  - Chưa có CD tự động, Staging (`commit-to-staging = N/A`), Docker packaging (**`SUP-02 = PENDING_SUPERVISOR_CONFIRMATION`**), `/api/v1/health`, monitoring/alerting, centralized logging, off-host DB backup; `3` lần deploy tập trung trong `16–17/12/2026`.
  - Tệp Rubric gốc `SRC-01` (`Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`) và 2 ảnh chụp GitHub Actions từ Owner đang được theo dõi bổ sung; không tuyên bố Level 4/5 hay điểm số chính thức khi chưa đối chiếu `SRC-01`.
- **Gói đính kèm**: `MovSug_HS07_CICD_DEPLOYMENT_EVIDENCE_FINAL.zip` (`< 5,000,000` bytes, đã ẩn thông tin nhạy cảm, kèm `SHA256SUMS.txt`).
