# HS01 — Bảng Phân Công Công Việc Và Minh Chứng Đóng Góp Thành Viên (MovSug / Laetus)

- **Đề tài**: Xây dựng website gợi ý phim (MovSug / Laetus)
- **Repository**: https://github.com/DungNgo13/movie-recommendation-system
- **Phiên bản đối soát**: `HEAD` `e710ed1c819074c4cb108852fbb148247ed3ed35` *(mã nguồn tương đương Production `ef5a4930712f03ccb2eec3d50a789d464e522554`, DB `e4b8c3f1a907`)*
- **Hạn nộp**: `25/12/2026, 16:48 UTC+7`
- **Trạng thái hồ sơ**: **`HS01_STATUS = CLOSED`** *(hai thành viên đã xác nhận và Project Owner phê duyệt hoàn tất lúc `2026-12-20 19:26:42 +07:00` — ghi nhận theo hình thức `OWNER_REPORTED_CONFIRMATION`, không tạo chữ ký giả)*
- **Gói đính kèm**: `MovSug_HS01_MEMBER_CONTRIBUTION_EVIDENCE_FINAL.zip` (`< 5 MB`, kèm `SHA256SUMS.txt`)

## 1. Thành viên thực hiện & phân công chính thức (`32` dòng WBS / `22` gói `M02` = `100` điểm)

1. **Ngô Đình Dũng (`24810080` — GitHub `DungNgo13`)** — Phân bổ kế hoạch `M02`: **`55 / 100` điểm** (`WP-D01..WP-D12`):
   - **Git**: `291` commits trên `--all` (`273` `DungNgo13`, `18` `Đình Dũng`; `284` commits trên `origin/main`).
   - **Phụ trách chính**: Kiến trúc, CSDL & Alembic Option A (`e4b8c3f1a907`), Backend/Frontend, xác thực & bảo mật `PyJWT 2.15.1`, thuật toán gợi ý `TF-IDF v1.1` & giải thích `F08`, streaming R2/FFmpeg/HLS (`F09A/F09B/F10`), phụ đề WebVTT & cảnh báo tuổi (`F11/F12`), CI/CD & triển khai Production (`ef5a4930`), kiểm thử tự động (`1,264/1,264` active pass), nghiệm thu `M05` (`CLOSED`), và các hồ sơ `HS04`/`HS05`/`HS06`/`HS07`.
   - **Tài liệu gốc đã đối chiếu (metadata `Will Dung`)**: `W1–W7`, `W9–W11`, `Mục tiêu của đề tài.docx`, `Bản cam kết sản phẩm cuối cùng và bộ metric đánh giá.docx` (chưa ký), `Báo cáo KLTN xây dựng website gợi ý phim.docx` (bản thảo Ch.1–6 ngày `19/12/2026`), `Architecture Diagram.png`, `Use Case UML.png`.
   - **Trạng thái `M02` nhóm gói `WP-D`**: `24đ` `VERIFIED_COMPLETED` (`D03, D04, D05, D06, D09`) · `11đ` `COMPLETED_PENDING_VERIFICATION` (`D02` thiếu `/api/v1/health`, `D08` chờ `SUP-02`) · `16đ` `IN_PROGRESS` (`D01, D07, D10, D11`) · `4đ` `PLANNED` (`D12`).

2. **Nguyễn Thanh Hoàng (`24810082` — GitHub `hoangrua974`)** — Phân bổ kế hoạch `M02`: **`45 / 100` điểm** (`WP-H01..WP-H10`):
   - **Git**: `0` commit author trên toàn lịch sử `291` commits *(không đồng nghĩa với việc không có đóng góp ngoài Git)*.
   - **Minh chứng xác minh trực tiếp**: Rà soát có hướng dẫn trên GitHub **PR #5** (`#pullrequestreview-6372332527`, `APPROVED` `2026-12-16T13:41:00Z`, `HCR-01..05` `15/15 PASS`, ghi rõ có hỗ trợ kỹ thuật từ Dũng & AI) và kiểm thử phát video ngắn một phần `FIN-04D` (`TC-F10-01-MAN`).
   - **Nhật ký AI (`WP-H09`)**: `2` dòng `AI-004` (`P0-03`) và `AI-010` (`FIN-06B`) giữ nguyên trạng thái `NEEDS_PROMPT_CONFIRMATION` trong phạm vi `HS04`/`FIN-07`.
   - **Trạng thái `M02` nhóm gói `WP-H`**: `26đ` `IN_PROGRESS` (`H01, H02, H03, H07, H08, H09` — tách bạch rõ các phần do Dũng/`Will Dung` hoặc AI Agent tiếp quản) · `4đ` `NOT_VERIFIED` (`H04` thiếu phỏng vấn `STK-01..03`) · `12đ` `BLOCKED` (`H05, H06` chờ `M08` người dùng thật) · `3đ` `PLANNED` (`H10`).

## 2. Xác nhận thành viên & minh bạch đóng góp

- Cả **Ngô Đình Dũng (`24810080`)** và **Nguyễn Thanh Hoàng (`24810082`)** đã thống nhất và xác nhận nội dung bảng phân công công việc và báo cáo đóng góp cá nhân trong hồ sơ `HS01` (ghi nhận tại `HS01_MEMBER_CONFIRMATION.md`, `HS01_DUNG_MEMBER_CONFIRMATION.docx`, `HS01_HOANG_MEMBER_CONFIRMATION.docx` theo hình thức `OWNER_REPORTED_CONFIRMATION`; **không** tạo chữ ký giả).
- **Không** ấn định tỷ lệ đóng góp cuối `50/50` hay `55/45` cho kết quả thực tế khi chưa hoàn tất các gói ngoài Git (`55/45` là phân bổ **kế hoạch** phần việc còn lại).
- **Không** tính công sức của công cụ AI / Playwright Agent thành đóng góp sinh viên độc lập.

## 3. Trạng thái thực tế của `M02` và `M08` (giữ nguyên, không gộp vào điều kiện đóng `HS01`)

- **`M02_STATUS = PARTIAL / NOT_READY_FOR_PASS`**: `24/100` `VERIFIED_COMPLETED`, `11/100` `COMPLETED_PENDING_VERIFICATION` (`WP-D02`, `WP-D08`), `42/100` `IN_PROGRESS`, `4/100` `NOT_VERIFIED`, `12/100` `BLOCKED`, `7/100` `PLANNED`. **Official verified gap (`80 - 24`) = `56` điểm**; **conditional gap (`80 - 35`) = `45` điểm**.
- **`M08_STATUS = NOT_EXECUTED / READY_FOR_HUMAN_STUDY`**: `0/3` người dùng thật tối thiểu (`SUS = NOT_MEASURED`).
- **`FEATURE_FREEZE = ACTIVE`** · **`CUTOVER_STATUS = CLOSED`** · **`M05_STATUS = CLOSED`**.

## 4. Thành phần chính trong gói ZIP đính kèm

- `HS01_MEMBER_ASSIGNMENT_REPORT.md`
- `HS01_WORK_BREAKDOWN_STRUCTURE.xlsx` (`3` sheet: `WBS_32_Rows`, `M02_Score_Summary`, `Shortest_M02_Path`)
- `HS01_CONTRIBUTION_MATRIX.csv` (`32` dòng chuẩn)
- `HS01_DUNG_CONTRIBUTION.md` & `HS01_HOANG_CONTRIBUTION.md`
- `HS01_DUNG_MEMBER_CONFIRMATION.docx` & `HS01_HOANG_MEMBER_CONFIRMATION.docx`
- `HS01_MEMBER_CONFIRMATION.md`, `HS01_M02_TRACEABILITY.md`, `HS01_EVIDENCE_INDEX.md`, `HS01_SUBMISSION_CONTENT.md`, `SHA256SUMS.txt`
