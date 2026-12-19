# HS07 — Đối chiếu Rubric chính thức `TC2.6` và cổng chặn `G6`

## 1. Trạng thái nguồn

- **Tệp gốc**: `Rubric_Do_An_Mon_Hoc_CNPM_v2.docx` (`SRC-01`)
- **`RUBRIC_SOURCE_VERIFICATION = OWNER_REPORTED_SECONDARY_SOURCE`**
  - Theo Project Owner, ChatGPT đã đọc trực tiếp tệp DOCX gốc.
  - Đến `2026-12-19 15:38 +07:00`, tệp **không có** tại `.local/graduation-inputs/Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`. Agent đã tìm thêm trong workspace và thư mục Downloads nhưng cũng không thấy.
  - Vì vậy, agent **chưa tự đối chiếu lại** nội dung dưới đây với DOCX. Các ngưỡng được ghi theo nội dung Owner chuyển lại.
- **Điều chỉnh so với bản HS07 trước**:
  - Bảng HS07 đầu tiên lấy theo prompt ban đầu, trong đó Level 3 có thêm điều kiện "commit-to-staging ≤ 60 phút".
  - Bản đối chiếu Owner cung cấp **không** có điều kiện này ở Level 3.
  - Điều kiện đó đã được **gỡ khỏi Level 3**. Yêu cầu về thời gian lên staging chỉ được tính từ Level 4 (≤ 30 phút) và Level 5 (≤ 15 phút).

## 2. Ngưỡng `TC2.6` theo nguồn đối chiếu

| Mức | Yêu cầu định tính | Yêu cầu định lượng |
|---|---|---|
| **Level 3** | Pipeline ≥ 2 stage. CI build/test tự động. Mô tả định tính **cho phép deploy thủ công**. | Tỷ lệ build thành công ≥ 60%. **≥ 1 lần deploy tự động**. |
| **Level 4** | ≥ 4 stage. Deploy tự động. Có health check. | Tỷ lệ build thành công ≥ 80%. ≥ 5 lần deploy tự động. Thời gian lên staging ≤ 30 phút. |
| **Level 5** | ≥ 6 stage, trong đó có đóng gói Docker và deploy tự động. Có quản lý secret, versioning, rollback, log tập trung, monitoring và alerting. | Tỷ lệ build thành công ≥ 90%. ≥ 10 lần deploy tự động, phân bố trong cả học kỳ. Thời gian lên staging ≤ 15 phút. |
| **G6 (cổng chặn)** | Nếu không có pipeline CI/CD nào hoạt động tại thời điểm bảo vệ, TC2.6 bị giới hạn ở **Level 2 (≤ 2.75 điểm)**. | — |

## 3. Đối chiếu MovSug với từng tiêu chí

| Tiêu chí | Thực tế MovSug | L3 | L4 | L5 |
|---|---|:-:|:-:|:-:|
| Số stage | 6 CI job chạy **song song**. Không có stage CD hay Docker. | ✓ (≥ 2) | ✓ về số lượng job; thiếu deploy tự động | ✗ (thiếu Docker và deploy) |
| CI build/test tự động | Có. Workflow `.github/workflows/ci.yml` đã chạy 39 lần. | ✓ | ✓ | ✓ |
| Tỷ lệ build thành công | `28/39 = 71.79%` | ✓ (≥ 60%) | ✗ (< 80%) | ✗ |
| Deploy tự động | **0 lần**. Có 3 lần deploy Production thủ công đã xác minh. | ✗ về định lượng (cần ≥ 1); ✓ về định tính (cho phép thủ công) | ✗ | ✗ |
| Thời gian lên staging | Không có môi trường staging. | — (L3 không yêu cầu) | ✗ | ✗ |
| Health check | `GET /api/v1/health` trả `404`. Chỉ có kiểm tra smoke thủ công. | — | ✗ | ✗ |
| Docker | Không có. | — | — | ✗ |
| Quản lý secret / versioning / rollback | Một phần: có `.env` + gitleaks, có SHA + Alembic nhưng không có tag, có rollback được tài liệu hóa và diễn tập. | — | — | Một phần |
| Log tập trung / monitoring / alerting | Không có. | — | — | ✗ |

## 4. Kết luận

- **`TC2_6_ALIGNMENT = PARTIAL_LEVEL_3_ALIGNMENT`**
  - **Đã đạt**: CI build/test tự động, số stage ≥ 2, tỷ lệ build thành công ≥ 60%.
  - **Chưa đạt**: yêu cầu định lượng có ≥ 1 lần deploy tự động (thực tế = 0).
- **Không** gán điểm số chính thức. **Không** tuyên bố Level 4 hay Level 5.
- **`G6 = NOT_TRIGGERED_AS_OF_2026-12-19`**
  - Workflow `ci.yml` đang ở trạng thái `active`.
  - Run gần nhất (#39, `50319081810`) thành công ngày `2026-12-18`.
  - Cần giữ CI hoạt động cho đến buổi bảo vệ (`2027-01-21`). Tài liệu này không khẳng định gì cho các thời điểm sau ngày đối chiếu.
- **`SUP-02 = PENDING_SUPERVISOR_CONFIRMATION`**: GVHD chưa xác nhận việc triển khai VPS không dùng Docker (`DEC-09`).
