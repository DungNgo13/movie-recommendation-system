# Các Hành Động Còn Lại Dành Cho Project Owner (`REMAINING_OWNER_ACTIONS.md`)

- **Ngày lập**: `2026-12-20`
- **Người thực hiện rà soát**: Antigravity AI Coding Assistant, executed under Project Owner Ngô Đình Dũng (24810080) authorization on 2026-12-20
- **Nguyên tắc**: Mọi hạng mục dưới đây đều cần quyền truy cập cổng trường, tài khoản cá nhân, chữ ký thật hoặc người dùng thật — **không** thể và **không** được tự động giả lập bằng AI Agent.

---

## 1. Ưu Tiên Cao — Xác Minh Trực Tiếp Trên Cổng Project-FIT & Khắc Phục Tuần 6

| # | Phụ trách | Hành động bắt buộc | Tệp / Mốc liên quan |
|---:|---|---|---|
| 1 | **Ngô Đình Dũng (`24810080`)** | Đăng nhập cổng **Project-FIT** và xuất/chụp lại **bản gốc báo cáo tuần `W01–W11`** (đặc biệt **`W05`** và **`W06`**) để thực hiện đối chiếu nguyên văn câu chữ với `WEEK06_CORRECTION_NOTE.md` và lưu trữ biên nhận gốc (`SRC-04..SRC-10`). | `WEEK06_CORRECTION_NOTE.md`, `weekly_reports/` |
| 2 | **Ngô Đình Dũng (`24810080`)** | Đối chiếu bảng **`FIT-01..FIT-14`** trong `PROJECT_FIT_SUBMISSION_MATRIX.xlsx` với danh sách `14` mục thực tế trên giao diện Project-FIT để chốt chính xác mục nào nằm trong `7/14` đã nộp (kèm ảnh chụp biên nhận nếu cần lưu hồ sơ). | `PROJECT_FIT_SUBMISSION_MATRIX.xlsx` |
| 3 | **Ngô Đình Dũng (`24810080`)** | Rà soát, ký xác nhận và tải lên **`MovSug_Week06_Corrected_Report.docx`** kèm **`WEEK06_CORRECTION_NOTE.md`** lên Project-FIT; thông báo minh bạch cho GVHD (**TS. Phan Thị Thể**) về lý do đính chính Tuần 6 (không xóa dấu vết lịch sử, không lùi ngày). | `MovSug_Week06_Corrected_Report.docx` |
| 4 | **Ngô Đình Dũng (`24810080`)** | Đính kèm/trích dẫn **`CI_HISTORICAL_FAILURE_ANALYSIS.md`** và **`CI_FAILED_RUNS_REGISTER.csv`** trong phần giải trình CI/CD của Project-FIT. **Không** rerun workflow, **không** mở lại `HS07`. | `CI_HISTORICAL_FAILURE_ANALYSIS.md`, `CI_FAILED_RUNS_REGISTER.csv` |
| 5 | **Ngô Đình Dũng (`24810080`)** | Nhắc GVHD (**TS. Phan Thị Thể**) duyệt báo cáo tuần **`W10`** và **`W11`** (đang `PENDING_SUPERVISOR_APPROVAL` trên snapshot 17:53). | `W10`, `W11` |

---

## 2. Hoàn Thiện & Nộp Các Hồ Sơ Trước Hạn (`2026-12-21` → `2026-12-31`)

| # | Phụ trách | Hành động bắt buộc | Hạn / Mốc |
|---:|---|---|---|
| 6 | **Ngô Đình Dũng (`24810080`)** | Xuất `conversations.json` từ **ChatGPT Project "MovSugg"** (nếu có), che secret; kiểm tra đổi mật khẩu `sudo` `admin01` trên VPS (đã che trong `HS04-081`); ký **`HS04_CAM_KET_TRACH_NHIEM.docx`** và tải **`MovSug_HS04_AI_USAGE_LOG_FINAL.zip`** (`146` bản ghi / `137` prompts) lên Project-FIT để thay thế con số cũ `12` mục. | **`2026-12-25 22:32`** (`HS04`) |
| 7 | **Nguyễn Thanh Hoàng (`24810082`)** | Xác nhận prompt gốc `AI-004` (`P0-03`) & `AI-010` (`FIN-06B`), kê khai lịch sử AI cá nhân (nếu có), xác nhận báo cáo hồi cứu `W10` (`MovSug_Week10_H01-H09_Hoang.docx`), và tự ký **`HS01_HOANG_MEMBER_CONFIRMATION.docx`**. | **`2026-12-25`** (`HS01`, `HS04`) |
| 8 | **Ngô Đình Dũng (`24810080`)** | Tự ký **`HS01_DUNG_MEMBER_CONFIRMATION.docx`** (nộp `MovSug_HS01_MEMBER_CONTRIBUTION_EVIDENCE_FINAL.zip` `< 5 MB`, không cần chờ `M02 PASS`), và ký chốt các biên bản nội bộ **`HS06_FINAL_OWNER_ACCEPTANCE.md`** & **`HS07_FINAL_OWNER_ACCEPTANCE.md`** (hiện `OWNER_REVIEW = PENDING` trong repo). | **`2026-12-25` / `12-30`** |
| 9 | **Dũng + Hoàng** | Thực hiện khảo sát người dùng thật **`M08` / `HS08`** (`m08_study_kit/`, tối thiểu `>= 3` người theo cam kết gốc, mục tiêu `5–15` người thật ngoài lớp) và phỏng vấn `STK-01..03` để gỡ chặn `TC2.7` & `M02`. | Trước **`2026-12-30`** |
| 10 | **Dũng + Hoàng** | Chuẩn bị slide phản biện (`2026-12-21`), hoàn thiện/nhập `SRC-03` bản cam kết `G1` đã ký, sơ đồ `.drawio` (`SRC-12`/`SRC-13`), khóa luận `KLTN` (`SRC-11`) + báo cáo kiểm tra trùng lặp `<= 20%` & `>= 5` TLNN (`TC4`), báo cáo tuần **`W12 (28/12)`** và **`W14 (11/01)`**. | **`2026-12-21` / `12-31` / `01-11`** |
| 11 | **TS. Phan Thị Thể (GVHD)** | Xác nhận `SUP-01` (cam kết `G1`), `SUP-02` (triển khai VPS không Docker), `SUP-03` (kết quả `M04`), và nghiệm thu bảng đóng góp `DEL-14` (`30/12`). | Trước bảo vệ **`2027-01-21`** |

---

## 3. Lưu Ý Về Giới Hạn Dung Lượng `5,000,000` Bytes

- Mọi gói nộp trường (`HS01`, `HS04`, `HS05`, `HS06`, `HS07`, `HOANG_EVIDENCE_RECOVERY`, **`PROJECT_FIT_REMEDIATION`**) đều **`< 5,000,000` bytes**.
- Riêng **`M05_PRODUCTION_EVIDENCE_FINAL.zip`** có dung lượng **`7,903,920` bytes** (`7.90 MB`, kho minh chứng nội bộ) — **không** tải nguyên gói này vào ô giới hạn `5 MB` trên cổng trường; chỉ giữ làm minh chứng nội bộ / liên kết lưu trữ.
