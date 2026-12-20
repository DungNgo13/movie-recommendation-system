# Đối Chiếu Nhật Ký Sử Dụng AI — Phase F (`HOANG_AI_USAGE_RECONCILIATION.md`)

- **Thời điểm đối chiếu**: `2026-12-20 19:02:18 +07:00`
- **Nguồn đối chiếu**: `docs/finalization/FIN-07/AI_USAGE_LOG.md` (`AI-001..AI-013`) ↔ `.local/graduation-submissions/HS04/HS04_NHAT_KY_PROMPT_DAY_DU.md` (`137` prompt nguyên văn/đã che xác minh được).
- **Quy tắc trung thực**: **KHÔNG** dựng lại prompt giả cho các mục của Hoàng; giữ nguyên **`NEEDS_PROMPT_CONFIRMATION`** khi chưa có prompt gốc từ chính người gửi.

## 1. Các mục liên quan đến Nguyễn Thanh Hoàng (`24810082`)

| Mã `FIN-07` | Mã `HS04` | Công cụ AI | Bằng chứng prompt gốc | Đầu ra AI & Đóng góp con người đã xác minh | Kiểm chứng & Commit | Trạng thái |
|---|---|---|---|---|---|---|
| **`AI-004`** (`P0-03`, `DEF-03`) | `HS04-052` | AI Coding Assistant *(Hoàng chưa xác nhận tên cụ thể)* | **Chưa tìm thấy trên máy làm việc này** *(chỉ có mô tả trong `FIN-07/AI_USAGE_LOG.md`)* | Hợp nhất block trùng `"favorites"` trong `frontend/src/i18n/locales/{en,vi}/movies.json` thành 10 khóa chuẩn + test parity JSON | `npx vitest run` (`467/467` FE); commit tích hợp `dbd8c4c4d44f` *(đứng tên `DungNgo13`)* | **`NEEDS_PROMPT_CONFIRMATION`** |
| **`AI-010`** (`FIN-06B`, `M07.04`) | `HS04-063` | AI Coding Assistant *(Hoàng chưa xác nhận tên cụ thể)* | **Chưa tìm thấy trên máy làm việc này** | Căn chỉnh `docs/finalization/FIN-06/FIN-06B/TEST_AUTOMATION_TRACEABILITY.csv`, gắn `OPEN` cho QA thủ công | Đối chiếu `FIN-03/acceptance_criteria.csv` (nhánh `quality/fin-06b-quality-security-gates`) | **`NEEDS_PROMPT_CONFIRMATION`** |
| *(Khác)* | `HS04-140` | Chưa xác minh | Không có log AI cá nhân của Hoàng trong workspace | Cần Hoàng xác nhận có/không dùng AI cho QA thủ công, tài liệu, báo cáo tuần hoặc PR #5 | PR #5 guided review `#6372332527` *(Dũng chuẩn bị prompt `HS04-108`/`HS04-113`)* | **`PENDING_MEMBER_INPUT`** |

*(Lưu ý: Hai prompt `HS04-108` và `HS04-113` là do **Ngô Đình Dũng** gửi để chuẩn bị hướng dẫn review cho Hoàng, **không** gán nhầm thành prompt do Hoàng gửi.)*

## 2. Các mục của Ngô Đình Dũng (`24810080`) đã khôi phục liên kết prompt gốc từ `HS04`

| Mã `FIN-07` | Liên kết prompt nguyên văn/đã che trong `HS04` | Trạng thái đối chiếu |
|---|---|---|
| `AI-001` | HS04-050 (ORIGINAL, 2026-12-03); HS04-051 (ORIGINAL, 2026-12-03); HS04-053 (ORIGINAL, 2026-12-04); HS04-054 (ORIGINAL, 2026-12-04) | **`LINKED_TO_HS04_ARCHIVE`** |
| `AI-002` | HS04-050 (ORIGINAL, 2026-12-03); HS04-051 (ORIGINAL, 2026-12-03); HS04-053 (ORIGINAL, 2026-12-04); HS04-054 (ORIGINAL, 2026-12-04) | **`LINKED_TO_HS04_ARCHIVE`** |
| `AI-003` | HS04-053 (ORIGINAL, 2026-12-04); HS04-054 (ORIGINAL, 2026-12-04); HS04-055 (ORIGINAL, 2026-12-04); HS04-056 (ORIGINAL, 2026-12-05) | **`LINKED_TO_HS04_ARCHIVE`** |
| `AI-005` | HS04-054 (ORIGINAL, 2026-12-04); HS04-055 (ORIGINAL, 2026-12-04); HS04-056 (ORIGINAL, 2026-12-05); HS04-057 (ORIGINAL, 2026-12-05) | **`LINKED_TO_HS04_ARCHIVE`** |
| `AI-006` | HS04-061 (ORIGINAL, 2026-12-05); HS04-062 (ORIGINAL, 2026-12-05); HS04-064 (ORIGINAL, 2026-12-06); HS04-065 (ORIGINAL, 2026-12-06) | **`LINKED_TO_HS04_ARCHIVE`** |
| `AI-007` | HS04-061 (ORIGINAL, 2026-12-05); HS04-062 (ORIGINAL, 2026-12-05); HS04-064 (ORIGINAL, 2026-12-06); HS04-065 (ORIGINAL, 2026-12-06) | **`LINKED_TO_HS04_ARCHIVE`** |
| `AI-008` | HS04-065 (ORIGINAL, 2026-12-06); HS04-067 (ORIGINAL, 2026-12-06); HS04-068 (ORIGINAL, 2026-12-07); HS04-069 (ORIGINAL, 2026-12-07) | **`LINKED_TO_HS04_ARCHIVE`** |
| `AI-009` | HS04-065 (ORIGINAL, 2026-12-06); HS04-067 (ORIGINAL, 2026-12-06); HS04-068 (ORIGINAL, 2026-12-07); HS04-069 (ORIGINAL, 2026-12-07) | **`LINKED_TO_HS04_ARCHIVE`** |
| `AI-011` | HS04-068 (ORIGINAL, 2026-12-07); HS04-069 (ORIGINAL, 2026-12-07); HS04-070 (ORIGINAL, 2026-12-07) | **`LINKED_TO_HS04_ARCHIVE`** |
| `AI-012` | HS04-070 (ORIGINAL, 2026-12-07); HS04-071 (ORIGINAL, 2026-12-08); HS04-072 (ORIGINAL, 2026-12-08); HS04-074 (ORIGINAL, 2026-12-08) | **`LINKED_TO_HS04_ARCHIVE`** |
| `AI-013` | HS04-079 (ORIGINAL, 2026-12-09); HS04-080 (ORIGINAL, 2026-12-10) | **`LINKED_TO_HS04_ARCHIVE`** |

## 3. Tài liệu tham chiếu
- [HS04_NHAT_KY_PROMPT_DAY_DU.md](../../.local/graduation-submissions/HS04/HS04_NHAT_KY_PROMPT_DAY_DU.md)
- [HS04_NHAT_KY_PROMPT.xlsx](../../.local/graduation-submissions/HS04/HS04_NHAT_KY_PROMPT.xlsx)
- [HS04_MISSING_RECORDS.md](../../.local/graduation-submissions/HS04/HS04_MISSING_RECORDS.md)
