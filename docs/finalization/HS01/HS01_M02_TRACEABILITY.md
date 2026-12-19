# Đối Chiếu Chỉ Số M02 — Khối Lượng Công Việc Đã Nghiệm Thu (`HS01_M02_TRACEABILITY.md`)

- **Ngưỡng cam kết chính thức `M02`**: **Tối thiểu `80%` khối lượng công việc đã cam kết được chấp nhận (`>= 80 / 100` điểm WBS chính thức)** *(nguồn: [`student_work_allocation.csv`](../FIN-03/student_work_allocation.csv), `FIN03-DOC-17`)*.
- **Trạng thái `M02` hiện tại (`2026-12-19`)**: **`M02_STATUS = PARTIAL / NOT_READY_FOR_PASS`**
- **Có thể tự động trình Owner duyệt `PASS` cho `M02` không?**: **KHÔNG** *(còn thiếu minh chứng xác thực của `45+` điểm WBS và chưa có chữ ký xác nhận GVHD/thành viên)*.

---

## 1. Phân Tách Tuyệt Đối: Khối Lượng Toàn Nhóm vs Đóng Góp Cá Nhân

| Nhóm trạng thái (`22` gói `OFFICIAL_M02_WBS`) | Trọng số Dũng (`55đ`) | Trọng số Hoàng (`45đ`) | Tổng toàn nhóm (`100đ`) | Ý nghĩa đối với `M02` |
|---|---:|---:|---:|---|
| **`VERIFIED_COMPLETED`** | `24` (`D03, D04, D05, D06, D09`) | `0` | **`24 / 100`** | Có đầy đủ bằng chứng kỹ thuật/test/CI xác thực |
| **`COMPLETED_PENDING_VERIFICATION`** | `11` (`D02, D08`) | `0` | **`11 / 100`** | Đã chạy Production, chờ `/health` hoặc `SUP-02` |
| **`IN_PROGRESS`** | `16` (`D01, D07, D10, D11`) | `8` (`H03, H09`) | **`24 / 100`** | Đã có một phần bằng chứng, còn hạng mục mở |
| **`NOT_VERIFIED`** | `0` | `17` (`H01, H02, H04, H07`) | **`17 / 100`** | Chưa có tệp minh chứng trong workspace |
| **`BLOCKED`** | `0` | `12` (`H05, H06`) | **`12 / 100`** | Bị chặn bởi `M08` (`0/15` người dùng thật) |
| **`PLANNED`** | `4` (`D12`) | `8` (`H08, H10`) | **`12 / 100`** | Hạn nộp tương lai (`2026-12-26` → `2027-01-21`) |
| **TỔNG CỘNG** | **`55`** | **`45`** | **`100`** | **Không tính trùng Layer A (`WP-HIST-*`) & Layer C (`WP-EXT-*`)** |

---

## 2. Đánh Giá Ngưỡng Cam Kết `>= 80 / 100` Điểm

- **Tối đa có bằng chứng kỹ thuật rõ hiện nay (cấp toàn nhóm)**: `24` (`VERIFIED_COMPLETED`) + `11` (`COMPLETED_PENDING_VERIFICATION`) = **`35 / 100` điểm (`35%`)**.
- **Khoảng cách tối thiểu tới ngưỡng `80%`**: **`45` điểm** (ngay cả khi GVHD phê duyệt chấp nhận cả `WP-D02` và `WP-D08`).
- **Tỷ lệ chính thức được GVHD chấp nhận (`accepted_weight / 100`)**: **`PENDING_FORMAL_ACCEPTANCE`** — không tự bịa đặt con số `%` đạt chuẩn.
- **Không thay đổi ngưỡng cam kết**: Giữ nguyên ngưỡng **`>= 80%`**; không loại bỏ `WP-H05`/`WP-H06`/`WP-H08` khỏi mẫu số `100` điểm để nâng phần trăm nhân tạo.

---

## 3. Minh Chứng Tối Thiểu Còn Thiếu Để Chốt `M02` Trước `30/12/2026` (`DEL-14`)

1. **Từ Hoàng (`24810082`)**:
   - Nộp **`SRC-14`** (log kiểm thử thủ công) & **`Rights CSV`** (`WP-H02`, `WP-H03` — `10đ`).
   - Thực hiện **User Study thật `M08`** tối thiểu `3–5` người (`WP-H05`, `WP-H06` — `12đ`).
   - Nộp **`STK-01..03`** & bảng so sánh đối thủ (`WP-H04` — `4đ`), báo cáo tuần (`WP-H07` — `4đ`), Hướng dẫn sử dụng + Ch.1/5 KLTN (`WP-H08` — `5đ`), xác nhận `AI-004`/`AI-010` (`WP-H09` — `3đ`).
2. **Từ Dũng (`24810080`)**:
   - Hoàn thiện tài liệu `SDD`/`.drawio`, xác nhận prompt `AI-001..007`, viết Ch.2–4 KLTN (`WP-D01`, `WP-D10` — `8đ`).
   - Thực hiện phản biện `21/12` (`WP-D11` — `3đ`) và hoàn tất chu kỳ `WP-D07` (`5đ`) + `WP-D12` (`4đ`).
3. **Từ GVHD (`TS. PHAN THỊ THỂ`)**:
   - Xác nhận **`G1`/`SUP-01`** (cam kết), **`SUP-02`** (VPS không Docker cho `WP-D08`), **`SUP-03`** (`M04` cho `WP-D07`), và ký nghiệm thu bảng đóng góp cuối `30/12/2026`.
