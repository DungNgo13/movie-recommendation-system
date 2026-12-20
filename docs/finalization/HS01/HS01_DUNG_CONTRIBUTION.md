# Báo Cáo Đóng Góp Cá Nhân — Ngô Đình Dũng (`24810080`)

- **Họ và tên**: Ngô Đình Dũng
- **MSSV**: `24810080`
- **GitHub Handle**: [`DungNgo13`](https://github.com/DungNgo13) *(ghi nhận dưới 2 tên Git `DungNgo13` và `Đình Dũng`)*
- **Trạng thái đối chiếu**: `CLOSED` *(đã ghi nhận xác nhận `OWNER_REPORTED_CONFIRMATION` ngày `2026-12-20 19:26:42 +07:00`; không tạo chữ ký giả)*
- **Nguyên tắc**: Phân tách rõ **8 nhóm công việc**, dẫn chiếu bằng chứng xác thực và **không** tự quy số giờ hay tỷ lệ `%` đóng góp cuối khi chưa có xác nhận hai bên.

---

## 1. Phân Tách Đóng Góp Thực Tế Theo 8 Nhóm Công Việc

### 1.1. Technical Implementation (Triển khai kỹ thuật)
- **Lịch sử Git**: `284` commits trên `origin/main` (`2026-03-19` → `2026-12-18`), `291` commits trên `--all` (`273` `DungNgo13` + `18` `Đình Dũng`).
- **Đầu việc chính đã xác minh**:
  - Khung FastAPI/React 19/Vite, mô hình SQLAlchemy & `11` Alembic migrations (`e4b8c3f1a907`, `14` bảng nghiệp vụ) — [`75d37667`](https://github.com/DungNgo13/movie-recommendation-system/commit/75d37667c76134640382041e580c786401d8f8b5), [`a7b1131`](https://github.com/DungNgo13/movie-recommendation-system/commit/a7b1131), [`47c4ebe5`](https://github.com/DungNgo13/movie-recommendation-system/commit/47c4ebe5f383adc76dca20a2f6266cb32fb02ae5).
  - Xác thực & gia cố bảo mật `F01` (`P0-04..07`, `F-01/02/03`, di chuyển `python-jose` → `PyJWT==2.15.1` sạch CVE, SHA-256 reset token digest, bỏ password oracle) — [`1adb825f`](https://github.com/DungNgo13/movie-recommendation-system/commit/1adb825f42822a86373255b074ab204f06f5f4d3), [`ab8154e2`](https://github.com/DungNgo13/movie-recommendation-system/commit/ab8154e2dec4aa34b0e718eff6707335bda4be8c).
  - Engine gợi ý `TF-IDF v1.1` (`R1/R2/R3`), giải thích có căn cứ `F08`, sửa lỗi cold-start `CS-02` & corpus nhỏ — [`bd9a4f00`](https://github.com/DungNgo13/movie-recommendation-system/commit/bd9a4f004f69223a7c57911564ea52525d37bf55), [`8b38b198`](https://github.com/DungNgo13/movie-recommendation-system/commit/8b38b1988336d296d22a8e4552bf8d75927fe8fd), [`9bfe649f`](https://github.com/DungNgo13/movie-recommendation-system/commit/9bfe649f25ce5a353a6c347674e215942fbf7b52).
  - Streaming video `F09A`/`F09B`/`F10`, TMDB HITL & provenance VI ([PR #1](https://github.com/DungNgo13/movie-recommendation-system/pull/1)), phụ đề WebVTT `F11` & cảnh báo tuổi `F12` (`53608899`, `c6a2d33e`), hotfix UAT PR #6 (`9f1b40ad`) & PR #7 (`f82a6d72`).

### 1.2. Analysis and Design (Phân tích & thiết kế)
- Thiết kế kiến trúc tổng thể, Option A DB bootstrap (`DEC-04`), mô hình bảo mật `DEC-05`, chiến lược R2 source + VPS HLS, và chuẩn hóa bộ tài liệu `FIN-02` / `FIN-03` (`DEC-01..DEC-09`, `M01–M14`).
- **Còn thiếu**: Chưa có tệp `.drawio` cập nhật theo schema `e4b8c3f1a907` và văn bản `SUP-01` (`WP-D01`).

### 1.3. Testing and Quality Assurance (Kiểm thử & đảm bảo chất lượng)
- Xây dựng và chạy lại toàn bộ bộ test tự động (`91` tệp: `46` BE, `39` FE, `6` TEC): **`1,264/1,264` active pass** (`BE` whole `79.24%` / core `86.65%`, `FE` lines `71.63%` / core `76.12%`, `PG16 CI 27/27` ở Run `#30`).
- Thực hiện `FIN-04D1` (`2/2` local MP4), `FIN-04D2-R1` (`2/2` live R2, `18/25` S3 ops, `0` orphan), `FIN-04G` (`72/72` + `8/8` PG concurrency + headed Chrome native fullscreen), `M10` (`p95=327.671 ms`), load test loopback (`1500/1500`), và điều phối `M05` (`CLOSED`, `5/5`).
- Tổng hợp bộ hồ sơ [`HS06`](../HS06/HS06_SOFTWARE_TESTING_REPORT.md) (`M07 = READY_FOR_OWNER_REVIEW`).

### 1.4. User Research (Nghiên cứu người dùng)
- Hoàn thành phần nghiên cứu offline (`ml-latest-small`, `PROTO-HIST`/`PROTO-TEMP`/`Popularity`) và sửa lỗi `FIN-05A-R1` (`WP-D07`).
- **Chưa hoàn tất**: Chu kỳ cải tiến `Round 1 → Round 2` gắn với người dùng thật (`M08 = 0/15` người) và xác nhận `SUP-03` từ GVHD.

### 1.5. Documentation (Tài liệu hóa)
- Biên soạn các hồ sơ `FIN-01..FIN-07`, `HS07`, `HS06`, `HS01`, và `11` dòng trong [`AI_USAGE_LOG.md`](../FIN-07/AI_USAGE_LOG.md), hồ sơ `HS04` (`137` prompt xác minh), `HS05` (`TC2.4`), và các gói tiếp quản `HOANG_EVIDENCE_RECOVERY` (`2026-12-20`).
- **Cập nhật `2026-12-20`**: Đã có bản thảo `Báo cáo KLTN xây dựng website gợi ý phim.docx` (`Ch.1–6`, `19/12/2026`), `W1–W7`, `W9–W11`, `Architecture Diagram.png`, `Use Case UML.png` (tất cả metadata `Will Dung`). Còn thiếu tệp `.drawio` chỉnh sửa được.

### 1.6. Deployment and Operations (Triển khai & vận hành)
- Cấu hình `.github/workflows/ci.yml` (`6` job song song, `39` runs, `28/39 = 71.79%`, Run [`49982582838`](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/49982582838) `6/6` xanh).
- Thực hiện `3` lần triển khai thủ công lên `https://tltn.laetus.io.vn` (`9e752da`, `035a23b`, `ef5a493`), sao lưu `pg_dump`, kiểm thử diễn tập khôi phục PG16 (`306/306`), cấu hình firewall & proxy, và đóng gói [`HS07`](../HS07/HS07_CICD_DEPLOYMENT_REPORT.md).
- **Giới hạn ghi nhận**: `0` auto-CD, không Docker (`SUP-02` chờ GVHD), không có endpoint `/api/v1/health` (`404`).

### 1.7. Project Management (Quản lý dự án)
- Quản trị `Feature Freeze`, `Cutover`, phê duyệt rủi ro `B01`, chốt đóng `M05` (`2026-12-18`), và chuẩn bị diễn tập `M09=PASS` (`12/12` UAT, `10/10` defect retest).
- **Còn mở**: Trình bày phản biện `2026-12-21` (`WP-D11`) và bảo vệ cuối `2027-01-21` (`WP-D12`).

### 1.8. Human Review of AI-Assisted Work (Kiểm soát & rà soát đầu ra AI)
- Thực hiện `GUIDED_OWNER_REVIEW = COMPLETE_15_OF_15` trên PR #5 (`ab8154e2`), rà soát kết quả CI/SAST/CVE và chốt đóng `M05` sau independent artifact review.
- Ghi nhận **`11` dòng** (`AI-001..003, 005..009, 011..013`) trong `AI_USAGE_LOG.md` *(đã đối chiếu nguyên văn với `HS04_NHAT_KY_PROMPT_DAY_DU.md` tại `HOANG_AI_USAGE_RECONCILIATION.md`)*.

---

## 2. Tổng Hợp Trọng Số `M02` Kế Hoạch (`WP-D01..WP-D12` = `55` Điểm)

- `VERIFIED_COMPLETED`: **`24 / 55`** điểm (`WP-D03`, `D04`, `D05`, `D06`, `D09`)
- `COMPLETED_PENDING_VERIFICATION`: **`11 / 55`** điểm (`WP-D02`, `D08`)
- `IN_PROGRESS`: **`16 / 55`** điểm (`WP-D01`, `D07`, `D10`, `D11`)
- `PLANNED`: **`4 / 55`** điểm (`WP-D12`)
