# Báo Cáo Phân Công Công Việc & Minh Chứng Đóng Góp Thành Viên — HS01 (`MovSug / Laetus`)

- **Hồ sơ học thuật**: `HS01 — Bảng phân công công việc theo từng thành viên`
- **Dự án**: MovSug / Laetus — Hệ thống Gợi ý và Phát phim Trực tuyến (`DungNgo13/movie-recommendation-system`)
- **Production URL**: <https://tltn.laetus.io.vn> (`ef5a4930712f03ccb2eec3d50a789d464e522554`, DB `e4b8c3f1a907`)
- **Hạn nộp**: `25/12/2026, 16:48 UTC+7`
- **Ngày lập báo cáo**: `2026-12-19` (`UTC+7`)
- **Trạng thái đề xuất**: **`HS01_STATUS = CLOSED`** *(đã đóng ngày `2026-12-20 19:26:42 +07:00` theo xác nhận của 2 thành viên & phê duyệt Owner; không tạo chữ ký giả)*
- **Trạng thái `M02` liên kết**: **`M02_STATUS = PARTIAL / NOT_READY_FOR_PASS`** *(không tự động kết luận đạt `M02 >= 80%`)*

---

## 1. Tóm Tắt Điều Hành (Executive Summary)

1. **Nhóm thực hiện chính thức** (`DEC-02`, `OWNER_CONFIRMED`):
   - **Ngô Đình Dũng** — MSSV `24810080` (GitHub: `DungNgo13`; commits ghi nhận dưới tên `DungNgo13` & `Đình Dũng`)
   - **Nguyễn Thanh Hoàng** — MSSV `24810082` (GitHub: `hoangrua974`)
   - **Giảng viên hướng dẫn**: `TS. PHAN THỊ THỂ`
2. **Phạm vi WBS tổng hợp ([`HS01_CONTRIBUTION_MATRIX.csv`](./HS01_CONTRIBUTION_MATRIX.csv) & [`HS01_WORK_BREAKDOWN_STRUCTURE.xlsx`](./HS01_WORK_BREAKDOWN_STRUCTURE.xlsx))**:
   - Tổng cộng **`32` dòng công việc**, phân thành **3 lớp tách biệt** để **không tính trùng** mẫu số `100` điểm của `M02`:
     - **Lớp A (`HISTORICAL_PRE_FIN03`)**: `6` gói lịch sử học kỳ (`WP-HIST-01..06`, `wbs_weight_m02 = 0`) — `5` gói kỹ thuật có commit Git xác minh, `1` gói `W1–W7` & sơ đồ ban đầu ở trạng thái `NOT_VERIFIED` do thiếu file gốc (`SRC-04..10`, `SRC-12..13`).
     - **Lớp B (`OFFICIAL_M02_WBS`)**: Đúng **`22` gói cam kết `M02`** (`WP-D01..D12` = `55` điểm Dũng; `WP-H01..H10` = `45` điểm Hoàng; **Tổng = `100` điểm**).
     - **Lớp C (`POST_FIN03_EXTENSION_EVIDENCE`)**: `4` gói mở rộng & đóng gói minh chứng (`WP-EXT-01..04`, `wbs_weight_m02 = 0`): `FIN-04G` (`F11/F12`), `M05` (`CLOSED`), `HS07`, `HS06`.
3. **Thống kê theo 6 trạng thái chuẩn (`32` dòng / `100` điểm `M02`)**:
   - `VERIFIED_COMPLETED`: `13` dòng (**`24 / 100` điểm `M02`** — gồm `WP-HIST-06` Layer A `0đ` đã khôi phục)
   - `COMPLETED_PENDING_VERIFICATION`: `4` dòng (**`11 / 100` điểm `M02`**)
   - `IN_PROGRESS`: `10` dòng (**`42 / 100` điểm `M02`** — sau khi nhập `15` tệp gốc `WP-H01`, `WP-H07`, `WP-H08`)
   - `BLOCKED`: `2` dòng (**`12 / 100` điểm `M02`** — `WP-H05`, `WP-H06` phụ thuộc `M08`)
   - `NOT_VERIFIED`: `1` dòng (**`4 / 100` điểm `M02`** — chỉ còn `WP-H04` thiếu phỏng vấn thật `STK-01..03`)
   - `PLANNED`: `2` dòng (**`7 / 100` điểm `M02`** — `WP-D12`, `WP-H10`)
4. **Nguyên tắc công bằng & trung thực học thuật**:
   - **KHÔNG** ấn định tỷ lệ đóng góp `50/50` hay `55/45` cho kết quả thực tế (vì `55/45` chỉ là trọng số **kế hoạch phần việc còn lại** `PROPOSED_REMAINING_WORK_ALLOCATION`).
   - **KHÔNG** suy diễn Hoàng không đóng góp chỉ vì Git ghi nhận `0` commit mang tên Hoàng; **cũng KHÔNG** bịa đặt commit, giờ công, báo cáo tuần hay chữ ký.
   - **KHÔNG** coi AI Agent / ChatGPT là thành viên sinh viên đóng góp độc lập.

---

## 2. Kiểm Toán Nguồn Minh Chứng

| Nguồn minh chứng | Tình trạng | Phát hiện chính |
|---|---|---|
| Lịch sử Git (`origin/main`) | Đã kiểm toán | **`284` commits** (`2026-03-19` → `2026-12-18`); `291` trên `--all` (`273` `DungNgo13`, `18` `Đình Dũng`; `0` Hoàng) |
| GitHub PRs & Reviews (`#1`–`#8`) | Đã kiểm toán | `PR #1, #2, #5, #6, #7, #8` đã merge; `PR #3, #4` còn mở (mã đã tích hợp qua PR #5). **PR #5 review [`6372332527`](https://github.com/DungNgo13/movie-recommendation-system/pull/5#pullrequestreview-6372332527)** do `hoangrua974` (`Nguyễn Thanh Hoàng`) gửi `APPROVED` (`2026-12-16T13:41:00Z`) |
| `AI_USAGE_LOG.md` (`FIN-07`) | Đã kiểm toán | `13` dòng (`11` Dũng, `2` Hoàng: `AI-004`, `AI-010`). Các dòng `AI-001..007` & `AI-010` đang gắn `NEEDS_PROMPT_CONFIRMATION` |
| `M05`, `HS06`, `HS07`, `FIN-04*` | Bảo toàn nguyên trạng | `M05 = CLOSED (5/5)`; `HS07 = READY_FOR_FINAL_OWNER_APPROVAL`; `HS06/M07 = READY_FOR_OWNER_REVIEW` |
| Tài liệu ngoài workspace (`SRC-01..14`) | `PARTIAL (16 tệp gốc đã có)` | Đã nhập `Rubric (1)`, `Mục tiêu`, `Bản cam kết` (chưa ký), `W1–W7`, `W9–W11`, `KLTN Ch.1–6`, `Architecture/UC PNG`; còn thiếu `.drawio`, `W8`, `SRC-14` gốc, `STK-01..03`, `M08` |

---

## 3. Phân Biệt Rạch Ròi: Kế Hoạch vs Thực Tế & Phương Pháp Tính Tỷ Lệ `%`

### 3.1. Tại sao chưa chốt tỷ lệ `%` đóng góp cá nhân?
- Trọng số **`55` (Dũng) / `45` (Hoàng)** trong `docs/finalization/FIN-03/student_work_allocation.csv` được gắn nhãn rõ **`PROPOSED_REMAINING_WORK_ALLOCATION`** — chỉ phản ánh **phân công dự kiến** từ `FIN-03` đến `FIN-10`, **KHÔNG phải** tỷ lệ đóng góp thực tế đã nghiệm thu.
- Hiện còn `4` điểm `M02` ở trạng thái `NOT_VERIFIED` (gap xác minh chính thức: `56đ`; gap có điều kiện sau `11đ` chờ: `45đ`) (ngoài Git, thiếu file gốc `SRC-04..10`, `SRC-14`, Rights CSV, `STK-01..03`) và `12` điểm `BLOCKED` (`M08`).

### 3.2. Công thức minh bạch khi chốt cuối kỳ (`30/12/2026`, `DEL-14`)
Chỉ sau khi **cả hai thành viên** bổ sung đầy đủ minh chứng còn thiếu và ký xác nhận tại [`HS01_MEMBER_CONFIRMATION.md`](./HS01_MEMBER_CONFIRMATION.md), tỷ lệ đóng góp thực tế theo `M02` mới được tính bằng:

$$\text{Tỷ lệ thành viên } i = \frac{\sum \text{Trọng số các gói WP của } i \text{ được xác minh \& nghiệm thu}}{\sum \text{Tổng trọng số các gói WP toàn nhóm được xác minh \& nghiệm thu}} \times 100\%$$

---

## 4. Tóm Tắt Đóng Góp Thực Tế Theo Thành Viên

- **Ngô Đình Dũng (`24810080`)**: Xem báo cáo chi tiết 8 mảng tại [`HS01_DUNG_CONTRIBUTION.md`](./HS01_DUNG_CONTRIBUTION.md). Thực hiện chính phần kiến trúc, backend/frontend, CSDL/migration (`e4b8c3f1a907`), RecSys `TF-IDF v1.1`, bảo mật Auth/PyJWT, streaming HLS/R2, CI/CD & triển khai Production, kiểm thử tự động (`1,264/1,264` active pass), và đóng gói `M05`/`HS06`/`HS07`. Có `5` gói `M02` đã `VERIFIED_COMPLETED` (`24` điểm) + `2` gói `COMPLETED_PENDING_VERIFICATION` (`11` điểm) = **`35/55` điểm kế hoạch của Dũng**.
- **Nguyễn Thanh Hoàng (`24810082`)**: Xem báo cáo chi tiết 8 mảng tại [`HS01_HOANG_CONTRIBUTION.md`](./HS01_HOANG_CONTRIBUTION.md). Minh chứng xác minh được trong kho/GitHub gồm: **PR #5 guided review [`#6372332527`](https://github.com/DungNgo13/movie-recommendation-system/pull/5#pullrequestreview-6372332527) (`APPROVED`, `HCR-01..05`)**, **2 dòng nhật ký AI (`AI-004`, `AI-010`, chờ xác nhận prompt)**, và **1 video kiểm thử phát ngắn một phần (`FIN-04D`)**. Các đầu việc lớn (`WP-H01..H10`, `45` điểm) còn lại đang ở trạng thái `IN_PROGRESS` (`17` điểm — có phần Dũng/AI Agent tiếp quản ngày `2026-12-20`), `NOT_VERIFIED` (`8` điểm), `BLOCKED` (`12` điểm) hoặc `PLANNED` (`8` điểm).

---

## 5. Vai Trò Của Công Cụ AI (AI Assistance Boundary)

- AI Coding Assistant / ChatGPT / Playwright AI Agent được sử dụng như **công cụ hỗ trợ kỹ thuật, tổng hợp tài liệu và chạy kiểm thử tự động dưới sự kiểm soát của sinh viên**, ghi nhận tại [`docs/finalization/FIN-07/AI_USAGE_LOG.md`](../FIN-07/AI_USAGE_LOG.md) (`13` dòng bắt lỗi thực tế).
- **Tuyệt đối KHÔNG** coi AI là thành viên sinh viên thứ 3 hoặc tính công sức của AI như công sức thủ công không có review của con người (ví dụ: `M05` ghi rõ `HUMAN_MANUAL_UAT = NOT_CLAIMED`, PR #5 ghi rõ hỗ trợ từ Dũng & AI).

---

## 6. Liên Kết `M02` & Việc Cần Làm Trước Hạn `25/12/2026`

Chi tiết đối chiếu ngưỡng `M02 >= 80%` xem tại [`HS01_M02_TRACEABILITY.md`](./HS01_M02_TRACEABILITY.md). Kết luận hiện tại: **`M02` chưa thể tự động chuyển sang `PASS`**.

Trước **`25/12/2026, 16:48 UTC+7`**, hai thành viên cần:
1. **Hoàng** bổ sung các tệp ngoài workspace (nếu đã làm): `SRC-04..10` (`W1–W7`), `W10`, `SRC-14` (QA logs), `Rights CSV`, `STK-01..03`, và xác nhận prompt cho `AI-004`/`AI-010`.
2. **Dũng** xác nhận prompt cho `AI-001..007`, đồng bộ `SDD`/`.drawio` mới, và theo dõi `SUP-01`/`SUP-02`/`SUP-03` với GVHD.
3. **Cả hai** rà soát và ký xác nhận tại [`HS01_MEMBER_CONFIRMATION.md`](./HS01_MEMBER_CONFIRMATION.md).
