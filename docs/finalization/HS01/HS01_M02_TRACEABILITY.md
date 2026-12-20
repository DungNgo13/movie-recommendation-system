# Đối Chiếu Chỉ Số M02 & Yêu Cầu Xác Nhận GVHD (`HS01_M02_TRACEABILITY.md`)

- **Cập nhật**: `2026-12-20 19:20:23 +07:00` *(đối chiếu đủ `16` tệp học thuật gốc trong `.local/graduation-inputs/`; bảo toàn nguyên mẫu số `22` gói = `100` điểm & ngưỡng `>= 80%`)*
- **Trạng thái `M02`**: **`M02_STATUS = PARTIAL / NOT_READY_FOR_PASS`**
- **Điểm `VERIFIED_COMPLETED`**: **`24 / 100`** (`WP-D03, D04, D05, D06, D09`)
- **Điểm `COMPLETED_PENDING_VERIFICATION`**: **`11 / 100`** (`WP-D02` `5đ`, `WP-D08` `6đ`)
- **Official verified gap (`80 - verified`)**: **`56` điểm** (`80 - 24 = 56`)
- **Conditional gap after pending verification (`80 - verified - pending`)**: **`45` điểm** (`80 - 35 = 45`)

## 1. Bảng tổng hợp M02 (`22` gói chính thức = `100` điểm)

| Trạng thái | Phân bổ Dũng (`55đ`) | Phân bổ Hoàng (`45đ`) | Tổng (`100đ`) | Thay đổi sau khi đối chiếu tệp gốc |
|---|---:|---:|---:|---|
| **`VERIFIED_COMPLETED`** | `24` | `0` | **`24`** | `0` gói M02 mới (`WP-HIST-06` Layer A `0đ` lên `VERIFIED_COMPLETED`) |
| **`COMPLETED_PENDING_VERIFICATION`** | `11` | `0` | **`11`** | Giữ nguyên (`WP-D02` thiếu `/api/v1/health`; `WP-D08` chờ `SUP-02`) |
| **`IN_PROGRESS`** | `16` | `26` | **`42`** | `+9đ` (`WP-H01` `4đ` & `WP-H08` `5đ` do đã có tệp gốc của `Will Dung`) |
| **`NOT_VERIFIED`** | `0` | `4` | **`4`** | `-4đ` (chỉ còn `WP-H04` `4đ`: thiếu phỏng vấn thật `STK-01..03`) |
| **`BLOCKED`** | `0` | `12` | **`12`** | Giữ nguyên (`WP-H05`, `WP-H06`: `M08 = 0` người thật) |
| **`PLANNED`** | `4` | `3` | **`7`** | `-5đ` (còn `WP-D12` `4đ`, `WP-H10` `3đ`) |
| **TỔNG CỘNG** | **`55`** | **`45`** | **`100`** | Không cộng trùng Layer A / Layer C |

## 2. Yêu cầu xác nhận gửi GVHD (`TS. Phan Thị Thể`) cho `11` điểm chờ (`WP-D08` & `WP-D02`)

> **Mẫu nội dung gửi trực tiếp cho GVHD (không tự ký thay GVHD):**
>
> Kính gửi Cô **TS. Phan Thị Thể**,  
> Nhóm **MovSug / Laetus** (`Ngô Đình Dũng — 24810080`, `Nguyễn Thanh Hoàng — 24810082`) kính trình Cô xem xét xác nhận 2 hạng mục vận hành để bảo toàn **Feature Freeze** trước buổi phản biện:
> 1. **`SUP-02` (`WP-D08`, `6` điểm — `TC2.6` VPS không Docker)**: Hệ thống đang vận hành ổn định tại `https://tltn.laetus.io.vn` (`ef5a4930`, `M05 = CLOSED`, `Cutover = CLOSED`) với **6 job CI song song** (`39` lần chạy, `28/39 = 71.79%`, Run `49982582838` `6/6` xanh), **3 lần triển khai thủ công có log xác minh**, diễn tập khôi phục PG16 **`306/306`**, quét `gitleaks` & `pip-audit` sạch. Nhóm xin Cô xác nhận chấp nhận triển khai trực tiếp trên **Linux + Nginx + Uvicorn + systemd** (không dùng Docker) là tương đương về mặt vận hành cho đồ án (ghi nhận trung thực `0` auto-CD / `0` Docker).
> 2. **Miễn trừ/hoãn `FIN4-09` (`WP-D02`, `5` điểm — `GET /api/v1/health`)**: Các phần chính của `WP-D02` (`Option A` PostgreSQL bootstrap, sửa `seed.py`, ghim `requirements.txt`, `PyJWT 2.15.1` sạch CVE, `27/27` PG16 CI) đều đã hoạt động trên Production. Do đang đóng băng mã nguồn (`Feature Freeze`), endpoint `GET /api/v1/health` hiện trả `HTTP 404` (chỉ có `GET /` và smoke test công khai `GET /api/v1/movies` `20/20 HTTP 200`, `p95 = 327.671 ms`). Nhóm xin phép Cô xác nhận **chấp nhận kiểm tra smoke thay thế tạm thời** (hoặc nhóm sẽ bổ sung `/api/v1/health` trong PR bảo trì riêng sau ngày `25/12/2026`).

## 3. Lộ trình ngắn nhất hoàn tất `17` gói `M02` còn mở (Tổng `76` điểm)

| Ưu tiên | Gói | Điểm | Trạng thái | Tiêu chí còn thiếu chính xác | Hành động ngắn nhất | Người thực hiện | Ước lượng | Phụ thuộc ngoài |
|---:|---|---:|---|---|---|---|---|---|
| 1 | `WP-D02` | `5đ` | `COMPLETED_PENDING_VERIFICATION` | FIN4-09: GET /api/v1/health returns HTTP 200 (currently HTTP 404 in main.py) | Xin GVHD/Owner miễn trừ tạm FIN4-09 dưới Feature Freeze (hoặc mở PR riêng thêm /health sau freeze) | Ngô Đình Dũng + GVHD | 0.5h (waiver) / 2h (PR) | Quyết định GVHD/Owner |
| 2 | `WP-D08` | `6đ` | `COMPLETED_PENDING_VERIFICATION` | SUP-02 (VPS không Docker tương đương TC2.6) & /api/v1/health (0 auto-CD) | Gửi yêu cầu xác nhận SUP-02 đính kèm sẵn trong HS01_M02_TRACEABILITY.md cho GVHD | Ngô Đình Dũng + GVHD | 0.5h | TS. Phan Thị Thể ký SUP-02 |
| 3 | `WP-D01` | `4đ` | `IN_PROGRESS` | Chữ ký xác nhận SUP-01 trên Bản cam kết sản phẩm & metric | Ký bản cam kết 2 sinh viên và xin xác nhận văn bản SUP-01 từ GVHD | Dũng + Hoàng + GVHD | 0.5h | TS. Phan Thị Thể ký SUP-01 |
| 4 | `WP-H01` | `4đ` | `IN_PROGRESS` | Ghi chú review Use Case riêng của Hoàng & chữ ký cam kết | Hoàng đọc xác nhận UC/KPI & ký cam kết; Dũng chốt SUP-01 | Hoàng (+ Dũng) | 1h | Phản hồi của Hoàng & GVHD |
| 5 | `WP-H07` | `4đ` | `IN_PROGRESS` | Báo cáo tuần W12 (28/12) & W14 (11/01) + xác nhận W10 | Hoàng xác nhận W10/W11; nộp W12 (28/12) & W14 (11/01) đúng hạn | Dũng / Hoàng | 2–3h (tổng W12+W14) | Mốc lịch học kỳ |
| 6 | `WP-H09` | `3đ` | `IN_PROGRESS` | Xác nhận prompt gốc AI-004/AI-010 & slide đồng trình bày 21/12 | Hoàng xác nhận AI-004/AI-010 & log AI cá nhân (nếu có); chuẩn bị demo 21/12 | Nguyễn Thanh Hoàng | 1h | Phản hồi của Hoàng |
| 7 | `WP-D11` | `3đ` | `IN_PROGRESS` | Diễn ra phản biện chính thức 21/12/2026 & biên bản lỗi phản biện | Thực hiện phản biện 21/12, lưu slide & biên bản nhận xét | Dũng + Hoàng | 2–4h | Lịch hội đồng 21/12 |
| 8 | `WP-D10` | `4đ` | `IN_PROGRESS` | Đồng bộ tệp nguồn .drawio với schema e4b8c3f1a907 & rà soát cuối KLTN Ch.2–4 | Xuất/lưu .drawio cập nhật (hoặc xác nhận PNG cuối) & hoàn thiện biên tập Ch.2–4 | Ngô Đình Dũng | 3–5h | Không |
| 9 | `WP-H08` | `5đ` | `IN_PROGRESS` | Hướng dẫn sử dụng song ngữ tách riêng & điền dữ liệu M08 thật vào KLTN Ch.5 | Viết User Manual EN/VI ngắn gọn; cập nhật Ch.5 sau khi có dữ liệu M08 thật | Dũng / Hoàng | 4–6h | Dữ liệu M08 thật (WP-H05) |
| 10 | `WP-H03` | `5đ` | `IN_PROGRESS` | Test tay trên điện thoại thật / bộ log gốc SRC-14 của Hoàng | Chạy checklist tay ngắn (~10 phút) trên điện thoại thật & xác nhận SRC-14 | Dũng hoặc Hoàng | 0.5–1h | Không |
| 11 | `WP-H02` | `5đ` | `IN_PROGRESS` | Xác nhận bản quyền phim thương mại mẫu đang NOT_VERIFIED & prompt AI-004 | Rà soát/gỡ hoặc gắn rõ nhãn học thuật/giấy phép cho các phim NOT_VERIFIED; xác nhận AI-004 | Dũng + Hoàng | 2–4h | Xác nhận AI-004 của Hoàng |
| 12 | `WP-D07` | `5đ` | `IN_PROGRESS` | Xác nhận SUP-03 (M04) & chu kỳ cải tiến Round 1→2 từ M08 thật | Xin GVHD duyệt SUP-03; chạy Round 2 sau khi có dữ liệu M08 (nếu Owner duyệt cải tiến) | Ngô Đình Dũng + GVHD | 2–6h | SUP-03 & WP-H05 |
| 13 | `WP-H04` | `4đ` | `NOT_VERIFIED` | Biên bản phỏng vấn thật 3 stakeholder (STK-01..03) & bảng so sánh đối thủ | Thực hiện 3 buổi trao đổi thật (15–20 phút/người), ghi ẩn danh & hoàn thiện bảng đối thủ | Dũng hoặc Hoàng | 3–4h | 3 người stakeholder thật |
| 14 | `WP-H05` | `6đ` | `BLOCKED` | Tối thiểu 3 người dùng thật (>=60% hoàn thành + phản hồi); L4=5–9; L5=10–15 | Tuyển 3–15 người dùng thật ngoài lớp, chạy 5 tác vụ + SUS & nhập M08_RAW_DATA.xlsx | Dũng hoặc Hoàng | 3–8h | Người tham gia thật |
| 15 | `WP-H06` | `6đ` | `BLOCKED` | Round 2 đo lặp trên cùng tập người dùng & bảng trước/sau | Sau Round 1 + cải tiến được Owner duyệt, mời lại cùng nhóm chạy Round 2 | Dũng hoặc Hoàng | 3–6h | WP-H05 + Owner auth |
| 16 | `WP-D12` | `4đ` | `PLANNED` | Gói nộp cuối 31/12, tài khoản demo, M13.02 Q&A & bảo vệ 21/01/2027 | Đóng gói cuối, tạo tài khoản demo hội đồng, diễn tập Q&A & bảo vệ | Ngô Đình Dũng | 4–6h | Lịch bảo vệ 21/01/2027 |
| 17 | `WP-H10` | `3đ` | `PLANNED` | Đối chiếu đóng góp 30/12, rà soát đạo văn 31/12, M13.02 & bảo vệ 21/01/2027 | Ký đối chiếu đóng góp 30/12, rà soát đạo văn & tham gia bảo vệ | Nguyễn Thanh Hoàng | 3–5h | Lịch 30/12 & 21/01 |
