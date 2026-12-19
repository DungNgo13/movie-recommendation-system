# HS07 — Hồ Sơ Nghiệm Thu & Phê Duyệt Cuối Của Project Owner

- **Trạng thái hồ sơ hiện tại**: **`HS07_STATUS = PENDING_OWNER_SUPPLIED_FILES`** *(đã hoàn thiện kiểm toán trên bằng chứng hiện có; **chưa** nhận đủ `SRC-01` `.docx` và 2 ảnh GitHub Actions do Owner cung cấp; **chưa** `CLOSED`)*
- **Quyết định của Project Owner**: **`OWNER_REVIEW = PENDING`** *(chờ ký duyệt sau khi hoàn tất 3 đầu vào còn thiếu bên dưới)*
- **Xác nhận GVHD (`SUP-02` — kiến trúc VPS không dùng Docker theo `DEC-09`)**: **`SUP-02 = PENDING_SUPERVISOR_CONFIRMATION`** *(theo dõi riêng biệt, **chưa** được phê duyệt)*
- **Bối cảnh giữ nguyên**: `Feature Freeze = ACTIVE`, `M05_STATUS = CLOSED (PASS 5/5)`, `CUTOVER_STATUS = CLOSED` (`2026-12-17T15:09:56+07:00`)

---

## 1. Đường Cơ Sở Bằng Chứng Đã Được Chấp Nhận Về Nguyên Tắc (Accepted Evidence Baseline)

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
| **Database Revision** | `e4b8c3f1a907` *(PostgreSQL `16.16`, tham chiếu từ hồ sơ cutover; không query trực tiếp DB sống)* | `FINAL_RELEASE_ACCEPTANCE.txt` & `deployment-steps.log` |
| **Production URL** | `https://tltn.laetus.io.vn` | HTTP `200 OK` (probe `2026-12-19T07:53:02Z`) |
| **Endpoint `/api/v1/health`** | **Chưa tồn tại** (`HTTP 404 Not Found`) | `backend/app/main.py` + probe `2026-12-19T07:53:02Z` |
| **`M10` lịch sử vs Probe hiện tại** | `M10` (`2026-12-17`): `p95 = 327.671 ms` (`20/20`, `total = 27`). Probe (`2026-12-19`): `1` req (`200`, `total = 29`). | Không đánh đồng 2 mốc đo |
| **Rollback tài liệu/diễn tập vs thực tế** | Rehearsal PG16 `306/306` + `LC-01..13` (`12 PASS`, `1 PASS_WITH_LIMITATIONS`). Rollback Production thực tế: **`0`**. | `FIN-06C3-B` + `DEPLOYMENT_AND_ROLLBACK_READINESS.md` |

---

## 2. Các Đầu Vào Chờ Owner Cung Cấp Trước Khi Đóng `CLOSED`

- [ ] **1. Tệp Rubric gốc `SRC-01`**: `Rubric_Do_An_Mon_Hoc_CNPM_v2.docx` *(chưa tìm thấy trong workspace, `D:\TLTN\`, `Downloads`, `Desktop`, `Documents`)*. Cần cung cấp đường dẫn cục bộ hoặc đặt vào `.local/graduation-inputs/` để đối chiếu nguyên văn `TC2.6` và mọi gating rule.
- [ ] **2. Ảnh chụp `GitHub Actions run history`**: chưa tìm thấy trên máy cục bộ.
- [ ] **3. Ảnh chụp `CI Run 49982582838`**: chưa tìm thấy trên máy cục bộ.
- *(Ghi chú: ảnh `Live Production website` đã có bản sao xác thực từ gói `M05`: `evidence/screenshots/prod_cs_05_ui_vi_cold_start.png`, `896,030 B`; nếu Owner có ảnh mới hơn có thể thay thế/bổ sung.)*

---

## 3. Hạng Mục Theo Dõi Độc Lập Của Giảng Viên Hướng Dẫn

- [ ] **`SUP-02` (`DEC-09` — kiến trúc VPS không dùng Docker)**: **`PENDING_SUPERVISOR_CONFIRMATION`**. Chưa được xác nhận; không được ghi là "đã chấp nhận" trong báo cáo nộp bài hay slide trước khi có phản hồi văn bản từ `TS. PHAN THỊ THỂ`.

---

## 4. Ràng Buộc Đã Tuân Thủ

- Không sửa đổi mã nguồn ứng dụng (`git diff --stat` rỗng).
- Không triển khai CI/CD, Docker hoặc Staging mới.
- Không rerun workflow, không deploy/restart/migrate Production.
- Không commit/push khi chưa có phê duyệt riêng.
- Không mở lại `M05` hoặc `Cutover`; bảo toàn nguyên vẹn `M05_PRODUCTION_EVIDENCE_FINAL.zip` (`SHA-256: 7f4777ba5689a10dfb6573f096d557e1ffd7c27b6b165b2cc8dfc10d2c1eba5f`).
- Gói ZIP cuối (`MovSug_HS07_CICD_DEPLOYMENT_EVIDENCE_FINAL.zip`) giữ dung lượng `< 5,000,000` bytes và đã kiểm tra ẩn toàn bộ thông tin nhạy cảm.

---

## 5. Khối Ký Phê Duyệt Của Project Owner *(Chưa Ký)*

- **Project Owner**: Ngô Đình Dũng
- **Quyết định**: `[ ] APPROVED — Chuyển HS07_STATUS = CLOSED` | `[ ] REVISE — Yêu cầu cập nhật`
- **Xác nhận đã đối chiếu `SRC-01` gốc**: `[ ] YES` | `[ ] NO (giữ ghi chú BLOCKED_SOURCE_ACCESS)`
- **Xác nhận đính kèm đủ ảnh chụp thực tế**: `[ ] YES` | `[ ] NO (chỉ dùng ảnh Production hiện có)`
- **Trạng thái `SUP-02` tại thời điểm ký**: `[ ] PENDING` | `[ ] APPROVED_BY_SUPERVISOR` *(đính kèm minh chứng riêng)*
- **Ngày giờ phê duyệt (`UTC+7`)**: `____-__-__ __:__ +07:00`
- **Chữ ký / Ghi chú chấp nhận**: ________________________________________________
