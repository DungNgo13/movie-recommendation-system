# Các Hành Động Còn Lại Cần Con Người Thực Hiện (`REMAINING_HUMAN_ACTIONS.md`)

- **Cập nhật**: `2026-12-20 19:02:18 +07:00`
- **Nguyên tắc**: Các mục dưới đây **không thể** tự động hoàn tất hay giả lập bằng AI Agent.

## 1. Ưu tiên cao trước `25/12/2026` (Hạn nộp HS01 / HS04)

| # | Người phụ trách | Hành động cụ thể | Gói / Hồ sơ |
|---:|---|---|---|
| 1 | **Ngô Đình Dũng (`24810080`)** | Đọc & tự ký `HS01_DUNG_MEMBER_CONFIRMATION.docx` và bản dự thảo `HS04_CAM_KET_TRACH_NHIEM.docx`. | `HS01`, `HS04` |
| 2 | **Ngô Đình Dũng (`24810080`)** | Xuất `conversations.json` từ **ChatGPT Project "MovSugg"** (nếu truy cập được), lọc hội thoại dự án, che secret; kiểm tra đổi mật khẩu `sudo` `admin01` trên VPS (đã phát hiện & che trong `HS04-081`). | `HS04` |
| 3 | **Nguyễn Thanh Hoàng (`24810082`)** | Xác nhận báo cáo hồi cứu `MovSug_Week10_H01-H09_Hoang.docx` và đọc/tự ký `HS01_HOANG_MEMBER_CONFIRMATION.docx`. | `HS01`, `WP-H07` |
| 4 | **Nguyễn Thanh Hoàng (`24810082`)** | Cung cấp prompt gốc cho `AI-004` (`P0-03`) & `AI-010` (`FIN-06B`) và kê khai sử dụng AI cá nhân khác (hoặc xác nhận không có thêm). | `HS04`, `WP-H09` |
| 5 | **Nguyễn Thanh Hoàng (`24810082`)** | Nộp bản gốc `W1–W7`, `W10`, `SRC-14` nếu còn lưu ngoài Git; thực hiện kiểm thử tay ngắn (`~10 phút`) trên điện thoại thật `https://tltn.laetus.io.vn`. | `WP-H03`, `WP-H07` |

## 2. Để gỡ chặn `M08` / `HS08` (`TC2.7`) và nâng điểm `M02` (trước `30/12/2026`)

| # | Người phụ trách | Hành động cụ thể | Gói / Hồ sơ |
|---:|---|---|---|
| 6 | **Hoàng + Dũng** | Tuyển **`>= 3` người dùng thật** (tối thiểu cam kết gốc), hướng `5–9` (`TC2.7 L4`) hoặc `10–15` người ngoài lớp (`L5`/`DEC-08`); chạy bộ `m08_study_kit/` trên `https://tltn.laetus.io.vn` và nhập dữ liệu thật vào `M08_RAW_DATA.xlsx`. | `WP-H05`, `WP-H06`, `M08`, `HS08` |
| 7 | **Hoàng + Dũng** | Phỏng vấn thật `3` stakeholder (`STK-01..03`) và bổ sung bảng so sánh đối thủ có dẫn chứng (không bịa phỏng vấn). | `WP-H04`, `TC1` |
| 8 | **Hoàng / Dũng** | Hoàn tất kiểm tra/ghi nhận nguồn bản quyền cho các phim thương mại mẫu đang gắn `NOT_VERIFIED` trong `MovSug_RIGHTS_EVIDENCE.csv` (đặc biệt trên Production). | `WP-H02` |
| 9 | **Hoàng / Dũng** | Soạn Hướng dẫn sử dụng song ngữ (`Guest/User/Admin`), `KLTN Chương 1–5`, đồng bộ sơ đồ `.drawio`, nộp báo cáo tuần `W12 (28/12)` & `W14 (11/01)`. | `WP-D10`, `WP-H07`, `WP-H08` |

## 3. Xác nhận của Giảng viên hướng dẫn (`TS. Phan Thị Thể`)

| # | Hạng mục | Ý nghĩa |
|---:|---|---|
| 10 | `SUP-01` (`G1`) | Xác nhận bản cam kết đề tài & mục tiêu |
| 11 | `SUP-02` (`TC2.6` / `WP-D08`) | Xác nhận chấp nhận triển khai VPS không Docker |
| 12 | `SUP-03` (`M04` / `WP-D07`) | Xác nhận kết quả thực nghiệm `PROTO-TEMP` vs `Popularity` |
| 13 | Nghiệm thu cuối `DEL-14` (`30/12`) | Ký chốt bảng đóng góp WBS `M02` thực tế & `M13.02` vấn đáp bảo vệ (`21/01/2027`) |
