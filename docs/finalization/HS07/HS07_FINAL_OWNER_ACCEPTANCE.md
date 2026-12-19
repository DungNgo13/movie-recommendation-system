# HS07 — Hồ Sơ Nghiệm Thu & Phê Duyệt Cuối Của Project Owner

- **Trạng thái hồ sơ hiện tại**: **`HS07_STATUS = READY_FOR_FINAL_OWNER_APPROVAL`** *(gói nộp đã đầy đủ, làm sạch và kiểm chứng toàn vẹn; **chưa** đánh dấu `CLOSED` cho tới khi Project Owner phê duyệt rõ ràng)*
- **Quyết định của Project Owner**: **`OWNER_REVIEW = PENDING`**
- **Căn chỉnh Rubric `TC2.6`**: **`TC2_6_ALIGNMENT = PARTIAL_LEVEL_3_ALIGNMENT`** *(không gán điểm số chính thức, không tuyên bố Level 4/5)*
- **Nguồn đối chiếu Rubric**: **`RUBRIC_SOURCE_VERIFICATION = OWNER_REPORTED_SECONDARY_SOURCE`** *(theo Owner, ChatGPT đã đọc trực tiếp `Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`; tệp chưa có tại `.local/graduation-inputs/` để agent tự đối chiếu lại)*
- **Cổng chặn `G6`**: **`G6 = NOT_TRIGGERED_AS_OF_2026-12-19`** *(workflow `ci.yml` đang `active`, run `#39` ngày `2026-12-18` đạt `success`; cần giữ CI hoạt động tới bảo vệ `2027-01-21`)*
- **Xác nhận GVHD (`SUP-02` — kiến trúc VPS không dùng Docker theo `DEC-09`)**: **`SUP-02 = PENDING_SUPERVISOR_CONFIRMATION`** *(theo dõi độc lập, **chưa** được phê duyệt)*
- **Bối cảnh giữ nguyên**: `Feature Freeze = ACTIVE`, `M05_STATUS = CLOSED (PASS 5/5)`, `CUTOVER_STATUS = CLOSED` (`2026-12-17T15:09:56+07:00`)

---

## 1. Đường Cơ Sở Bằng Chứng Đã Xác Minh

| Hạng mục | Giá trị xác minh | Phân loại / Nguồn |
|---|---|---|
| **CI Workflow** | `.github/workflows/ci.yml` (`6` parallel CI jobs; `0` `needs:`, `0` CD steps) | `CI_ONLY_WORKFLOW` |
| **Tổng CI Runs** | **`39`** (`2026-12-04` → `2026-12-18`, mọi run `attempt = 1`) | Public GitHub REST API (`HS07_CI_RUN_HISTORY.csv`) |
| **Thành công / Thất bại** | **`28` success / `11` failure** (`0` cancelled) | Public GitHub REST API |
| **Tỷ lệ thành công CI (chính)** | **`28 / 39 = 71.79%`** *(tham khảo: `main` `4/4`, job-level `212/229 = 92.58%`)* | `HS07_RUBRIC_TRACEABILITY.md` |
| **Triển khai Production thủ công xác minh** | **`3`** (`9e752da`, `035a23b`, `ef5a493`) | `deployment-steps.sanitized.log` |
| **Triển khai tự động CD** | **`0`** (`deployments=0`, `environments=0`, `releases=0`, `tags=0`) | Public GitHub REST API + `ci.yml` |
| **Kịch bản mô phỏng bị loại trừ** | **`98`** (`45` `FIN-06C2-SCRIPT` + `53` `FIN-06C3-PRE`) | Mock sandbox Windows Git Bash (`EXCLUDED`) |
| **Production Runtime SHA** | `ef5a4930712f03ccb2eec3d50a789d464e522554` *(khớp `/assets/index-Dc2_WCm4.js`)* | `FINAL_RELEASE_ACCEPTANCE.txt` + probe `2026-12-19` |
| **Origin `main` HEAD (khác biệt)** | `21e56522b720e7bba0ded7620718e5b7520a3bf4` (PR #8 docs-only, chưa deploy lại) | Git / GitHub API |
| **Database Revision** | `e4b8c3f1a907` *(PostgreSQL `16.16`, tham chiếu lịch sử cutover; không query trực tiếp DB sống)* | `FINAL_RELEASE_ACCEPTANCE.txt` & `deployment-steps.log` |
| **Production URL** | `https://tltn.laetus.io.vn` | HTTP `200 OK` (probe `2026-12-19T07:53:02Z`) |
| **Endpoint `/api/v1/health`** | **Chưa tồn tại** (`HTTP 404 Not Found`) | `backend/app/main.py` + probe `2026-12-19T07:53:02Z` |
| **`M10` lịch sử vs Probe hiện tại** | `M10` (`2026-12-17`): `p95 = 327.671 ms` (`20/20`, `total = 27`). Probe (`2026-12-19`): `1` req (`200`, `total = 29`). | Không đánh đồng 2 mốc đo |
| **Rollback tài liệu/diễn tập vs thực tế** | Rehearsal PG16 `306/306` + `LC-01..13` (`12 PASS`, `1 PASS_WITH_LIMITATIONS`). Rollback Production thực tế: **`0`**. | `FIN-06C3-B` + `DEPLOYMENT_AND_ROLLBACK_READINESS.md` |

---

## 2. Ảnh Chụp Màn Hình Xác Thực Đã Đính Kèm

Xem chi tiết ánh xạ tên gốc và SHA-256 tại [`evidence/screenshots/SCREENSHOT_PROVENANCE.md`](./evidence/screenshots/SCREENSHOT_PROVENANCE.md):

- **Lịch sử GitHub Actions (`39 workflow runs`)**: `6` ảnh [`p01`](./evidence/screenshots/HS07_01_GITHUB_ACTIONS_HISTORY_p01.png) … [`p06`](./evidence/screenshots/HS07_01_GITHUB_ACTIONS_HISTORY_p06.png) do Owner cung cấp ngày `2026-12-19`.
- **Chi tiết CI Run `#37` (`49982582838`, `ef5a493`, `Success`, `2m 59s`, `6/6` xanh)**: [`HS07_02_CI_RUN_SUCCESS.png`](./evidence/screenshots/HS07_02_CI_RUN_SUCCESS.png) do Owner cung cấp ngày `2026-12-19`.
- **Giao diện Production trực tiếp (`https://tltn.laetus.io.vn`)**: [`prod_cs_05_ui_vi_cold_start.png`](./evidence/screenshots/prod_cs_05_ui_vi_cold_start.png) sao chép nguyên trạng từ gói `M05` đã nghiệm thu.

---

## 3. Hạn Chế Đã Biết & Hạng Mục Theo Dõi Riêng

- **`0`** lần deploy tự động CD (chưa đáp ứng yêu cầu định lượng `≥ 1` auto-deploy của Level 3, dù mô tả định tính L3 cho phép deploy thủ công).
- Không có môi trường Staging (không áp dụng ở L3; cần cho L4/L5).
- Không có Docker packaging (**`SUP-02 = PENDING_SUPERVISOR_CONFIRMATION`** — chưa được GVHD phê duyệt).
- Không có endpoint `GET /api/v1/health` (`404`), không có monitoring/alerting và centralized logging.
- Không có off-host DB backup; dump DB không bao gồm media/subtitle vật lý; `0` lần rollback Production thực tế.
- `3` lần deploy xác minh tập trung trong `16–17/12/2026`; `0` Git tags/Releases.
- DB revision `e4b8c3f1a907` tham chiếu từ hồ sơ cutover lịch sử (không truy vấn trực tiếp DB sống).
- Bản cục bộ `SRC-01` (`Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`) không có tại `.local/graduation-inputs/` (`OWNER_REPORTED_SECONDARY_SOURCE`).

---

## 4. Kết Quả Kiểm Chứng Gói Nộp & Tuân Thủ Ràng Buộc

- Không sửa đổi mã nguồn ứng dụng (`git diff --stat` rỗng); không triển khai CI/CD, Docker hoặc Staging mới; không rerun workflow, deploy, migrate, commit hay push.
- Không mở lại `M05` hoặc `Cutover`. Bảo toàn nguyên vẹn:
  - `M05_PRODUCTION_EVIDENCE_FINAL.zip` (`SHA-256: 7f4777ba5689a10dfb6573f096d557e1ffd7c27b6b165b2cc8dfc10d2c1eba5f`)
  - Bản nháp HS07 `MovSug_HS07_CICD_DEPLOYMENT_EVIDENCE.zip` (`SHA-256: ef28856f2f0d36a08beab7d12ac98ddc2320734da3c0d523016387f310c13cbf`)
  - Bản lịch sử HS07 `MovSug_HS07_CICD_DEPLOYMENT_EVIDENCE_FINAL_v1_20261219T1512.zip` (`SHA-256: e734dcba9eba351b9760f348dd08626782cefc5218b756ce3f22255c90a88b5d`)
- Dung lượng, mã băm SHA-256 chính xác của gói `MovSug_HS07_CICD_DEPLOYMENT_EVIDENCE_FINAL.zip` (`< 5,000,000` bytes) được ghi tại tệp `.local/final-evidence/MovSug_HS07_CICD_DEPLOYMENT_EVIDENCE_FINAL.zip.sha256` đi kèm và trong phản hồi bàn giao cuối.
- Toàn bộ liên kết nội bộ, kiểm tra ẩn thông tin nhạy cảm (`0` hits), CRC ZIP và manifest `SHA256SUMS.txt` đã được xác minh đạt `PASS`.

---

## 5. Khối Ký Phê Duyệt Của Project Owner *(Chưa Ký)*

- **Project Owner**: Ngô Đình Dũng
- **Quyết định**: `[ ] APPROVED — Chuyển HS07_STATUS = CLOSED` | `[ ] REVISE — Yêu cầu cập nhật`
- **Ghi nhận căn chỉnh Rubric**: `TC2_6_ALIGNMENT = PARTIAL_LEVEL_3_ALIGNMENT`, `G6 = NOT_TRIGGERED_AS_OF_2026-12-19`, `RUBRIC_SOURCE_VERIFICATION = OWNER_REPORTED_SECONDARY_SOURCE`
- **Trạng thái `SUP-02` tại thời điểm ký**: `[ ] PENDING_SUPERVISOR_CONFIRMATION` | `[ ] APPROVED_BY_SUPERVISOR` *(đính kèm minh chứng văn bản riêng)*
- **Ngày giờ phê duyệt (`UTC+7`)**: `____-__-__ __:__ +07:00`
- **Chữ ký / Ghi chú chấp nhận**: ________________________________________________
