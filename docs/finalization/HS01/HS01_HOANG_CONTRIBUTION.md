# Báo Cáo Đóng Góp Cá Nhân — Nguyễn Thanh Hoàng (`24810082`)

- **Họ và tên**: Nguyễn Thanh Hoàng
- **MSSV**: `24810082`
- **GitHub Handle**: [`hoangrua974`](https://github.com/hoangrua974)
- **Trạng thái đối chiếu**: `CLOSED` *(đã ghi nhận xác nhận `OWNER_REPORTED_CONFIRMATION` ngày `2026-12-20 19:26:42 +07:00`; không tạo chữ ký giả)*
- **Nguyên tắc trung thực bắt buộc**: **KHÔNG** bịa đặt commit, giờ làm việc, tài liệu ngoài workspace hay kết quả khảo sát. **Đồng thời KHÔNG** kết luận Hoàng không đóng góp ngoài Git chỉ dựa trên `0` commit author — báo cáo này ghi nhận **chính xác những gì có bằng chứng** và **liệt kê rõ các tài liệu còn thiếu để Hoàng bổ sung**.

---

## 1. Phân Tách Đóng Góp Theo 8 Nhóm Công Việc

### 1.1. Technical Implementation (Triển khai kỹ thuật)
- **Minh chứng Git**: **`0` commits** mang tên/email `Nguyễn Thanh Hoàng` hoặc `hoangrua974` trên toàn bộ lịch sử `291` commits (`--all`).
- **Liên kết gián tiếp**: Dòng `AI-004` trong [`AI_USAGE_LOG.md`](../FIN-07/AI_USAGE_LOG.md) ghi nhận Hoàng phối hợp xử lý trùng khóa JSON EN/VI (`P0-03` / `DEF-03`), nhưng commit tích hợp `dbd8c4c4` đứng tên `DungNgo13` và `AI-004` đang ở trạng thái `NEEDS_PROMPT_CONFIRMATION`.

### 1.2. Analysis and Design (Phân tích & thiết kế)
- **Phân công kế hoạch (`WP-H01`, `4` điểm)**: Rà soát `KPI-01..07`, viết mô tả Use Case nghiệp vụ và kiểm tra căn chỉnh dự thảo `12-12`.
- **Bằng chứng thực tế trong workspace**: **`NOT_VERIFIED`** (`0` tệp Word/UC riêng của Hoàng có mặt trong kho mã nguồn hoặc `.local/graduation-inputs/`).

### 1.3. Testing and Quality Assurance (Kiểm thử & đảm bảo chất lượng)
- **Bằng chứng xác minh được**:
  - Tham gia kiểm thử phát video ngắn một phần được ghi nhận trong `FIN-04D` (`TC-F10-01-MAN`: `PASS_PARTIAL_HOANG_VIDEO_ONLY`).
  - Có tên trong dòng `AI-010` (`FIN-06B` căn chỉnh ma trận `TEST_AUTOMATION_TRACEABILITY.csv`, trạng thái `NEEDS_PROMPT_CONFIRMATION`).
- **Bằng chứng còn thiếu**:
  - `WP-H02` (`5` điểm): Chưa có bảng `Rights CSV` cho `>= 4` video MP4 thử nghiệm.
  - `WP-H03` (`5` điểm): Bộ tài liệu/log kiểm thử thủ công từng case **`SRC-14` (`MovSug_Week10_H01-H09_Hoang.docx` / `QA_cases.csv`) không có trong workspace**.

### 1.4. User Research (Nghiên cứu người dùng)
- **Phân công kế hoạch (`WP-H04`, `WP-H05`, `WP-H06` = `16` điểm)**:
  - `WP-H04` (`4` điểm): Tham vấn `>= 3` stakeholder (`STK-01..03`) & so sánh `>= 3` nền tảng đối thủ → **`NOT_VERIFIED`** (`0` tệp trong workspace).
  - `WP-H05` (`6` điểm): Khảo sát Round 1 `15` người dùng thật + SUS (`M08`) → **`BLOCKED`** (`0/15` người dùng, `0/75` quan sát, `SUS = NOT_MEASURED`).
  - `WP-H06` (`6` điểm): Khảo sát Round 2 sau cải tiến → **`BLOCKED`** (phụ thuộc `WP-H05`).

### 1.5. Documentation (Tài liệu hóa)
- **Phân công kế hoạch (`WP-H08`, `5` điểm)**: Hướng dẫn sử dụng song ngữ (`Guest/User/Admin`), Chương 1 (Bài toán) và Chương 5 (Đánh giá người dùng) KLTN → **`PLANNED`** *(chưa có file trong workspace; Chương 5 phụ thuộc kết quả `M08` thật)*.

### 1.6. Deployment and Operations (Triển khai & vận hành)
- Không được phân công chính trong mảng triển khai hạ tầng VPS / CI/CD (`WP-D08` do Dũng phụ trách).

### 1.7. Project Management (Quản lý dự án)
- **Phân công kế hoạch (`WP-H07`, `WP-H10` = `7` điểm)**:
  - `WP-H07` (`4` điểm): Soạn báo cáo tiến độ tuần `W10`, `W12`, `W14` → **`NOT_VERIFIED`** (`0` tệp trong workspace).
  - `WP-H10` (`3` điểm): Đối chiếu đóng góp `30/12`, rà soát trích dẫn/đạo văn `31/12`, `M13.02` & bảo vệ `21/01/2027` → **`PLANNED`**.

### 1.8. Human Review of AI-Assisted Work (Kiểm soát & rà soát đầu ra AI)
- **Minh chứng xác thực mạnh nhất trên GitHub**:
  - **PR #5 Guided Member Review**: [`#pullrequestreview-6372332527`](https://github.com/DungNgo13/movie-recommendation-system/pull/5#pullrequestreview-6372332527)
  - **Tài khoản**: `hoangrua974` (`Nguyễn Thanh Hoàng`)
  - **Trạng thái**: **`APPROVED`** trên commit ứng viên `ab8154e2dec4aa34b0e718eff6707335bda4be8c`
  - **Thời điểm**: `2026-12-16T13:41:00Z` (`20:41 ICT`)
  - **Phạm vi**: Hoàn thành checklist có hướng dẫn `HCR-01..05` (`PASS_15_OF_15`).
  - **Giới hạn ghi nhận trung thực (theo [`HUMAN_REVIEW_STATUS.md`](../../../.local/fin-product-release-readiness/HUMAN_REVIEW_STATUS.md))**: Báo cáo review ghi rõ có sự hỗ trợ kỹ thuật từ Ngô Đình Dũng và AI; **không** tuyên bố là chuyên gia review bảo mật độc lập (`SPECIALIST_REVIEW = DEFERRED_BY_OWNER_RISK_ACCEPTANCE`).
- **Nhật ký AI**: `2` dòng (`AI-004`, `AI-010`) đang `NEEDS_PROMPT_CONFIRMATION` (`WP-H09`).

---

## 2. Tổng Hợp Trọng Số `M02` Kế Hoạch (`WP-H01..WP-H10` = `45` Điểm)

- `VERIFIED_COMPLETED`: **`0 / 45`** điểm
- `COMPLETED_PENDING_VERIFICATION`: **`0 / 45`** điểm
- `IN_PROGRESS`: **`26 / 45`** điểm (`WP-H01` [`4`], `WP-H02` [`5`], `WP-H03` [`5`], `WP-H07` [`4`], `WP-H08` [`5`], `WP-H09` [`3`] — lưu ý các tệp gốc mới nhập ghi metadata `Will Dung`, không gán nhầm cho Hoàng)
- `NOT_VERIFIED`: **`4 / 45`** điểm (`WP-H04` [`4`])
- `BLOCKED`: **`12 / 45`** điểm (`WP-H05` [`6`], `WP-H06` [`6`])
- `PLANNED`: **`3 / 45`** điểm (`WP-H10` [`3`])

## 3. Tài Liệu Hoàng Cần Bổ Sung Để Bảo Vệ Đóng Góp Thực Tế (Trước `25/12/2026`)

1. Xác nhận prompt gốc cho `AI-004` và `AI-010` trong `AI_USAGE_LOG.md`.
2. Nộp `SRC-14` (bộ log test case thủ công đã chạy) và `Rights CSV` cho video test (`WP-H02`, `WP-H03`).
3. Nộp các tệp báo cáo tuần đã thực hiện ngoài Git (`W1–W7`, `W10`) nếu có (`WP-HIST-06`, `WP-H07`).
4. Nộp biên bản `STK-01..03` / bảng so sánh đối thủ (`WP-H04`) và thực hiện tối thiểu `3–5` người dùng thật cho `M08` (`WP-H05`).
5. Ký xác nhận hoặc ghi chú điều chỉnh tại [`HS01_MEMBER_CONFIRMATION.md`](./HS01_MEMBER_CONFIRMATION.md).
