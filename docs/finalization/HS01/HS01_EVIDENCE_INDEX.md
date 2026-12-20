# Chỉ Mục Minh Chứng HS01 (`HS01_EVIDENCE_INDEX.md`)

- **Cập nhật**: `2026-12-20 19:20:23 +07:00`
- **Gói nén nộp bài**: `MovSug_HS01_MEMBER_CONTRIBUTION_EVIDENCE_FINAL.zip` (`< 5,000,000` bytes; SHA-256 tại tệp `.sha256` đi kèm)
- **Baseline cũ bảo toàn**: `MovSug_HS01_MEMBER_CONTRIBUTION_EVIDENCE_v1_baseline_20261219.zip`

## 1. Tệp trong `docs/finalization/HS01/`

| Tệp | Nội dung |
|---|---|
| [`HS01_MEMBER_ASSIGNMENT_REPORT.md`](./HS01_MEMBER_ASSIGNMENT_REPORT.md) | Báo cáo phân công & đóng góp thành viên (đã đồng bộ `16` tài liệu gốc & dual-gap M02) |
| [`HS01_WORK_BREAKDOWN_STRUCTURE.xlsx`](./HS01_WORK_BREAKDOWN_STRUCTURE.xlsx) | 3 sheet: `WBS_32_Rows`, `M02_Score_Summary` (gap `56` / `45`), `Shortest_M02_Path` (`17` gói) |
| [`HS01_CONTRIBUTION_MATRIX.csv`](./HS01_CONTRIBUTION_MATRIX.csv) | Ma trận WBS `32` dòng (`6` lịch sử + `22` `M02` + `4` mở rộng) |
| [`HS01_DUNG_CONTRIBUTION.md`](./HS01_DUNG_CONTRIBUTION.md) | Báo cáo đóng góp Ngô Đình Dũng (`24810080`) |
| [`HS01_HOANG_CONTRIBUTION.md`](./HS01_HOANG_CONTRIBUTION.md) | Báo cáo đóng góp Nguyễn Thanh Hoàng (`24810082`) |
| [`HS01_M02_TRACEABILITY.md`](./HS01_M02_TRACEABILITY.md) | Đối chiếu M02, dual-gap (`56đ` / `45đ`), yêu cầu `SUP-02`/`FIN4-09` & lộ trình 17 gói |
| [`HS01_MEMBER_CONFIRMATION.md`](./HS01_MEMBER_CONFIRMATION.md) | Phiếu xác nhận hai thành viên (đã ghi nhận xác nhận OWNER_REPORTED_CONFIRMATION; không chữ ký giả) |
| [`HS01_DUNG_MEMBER_CONFIRMATION.docx`](./HS01_DUNG_MEMBER_CONFIRMATION.docx) | Bản Word dự thảo điền sẵn dữ liệu thực tế cho Dũng (đã ghi nhận xác nhận OWNER_REPORTED_CONFIRMATION; không chữ ký giả) |
| [`HS01_HOANG_MEMBER_CONFIRMATION.docx`](./HS01_HOANG_MEMBER_CONFIRMATION.docx) | Bản Word dự thảo điền sẵn dữ liệu thực tế cho Hoàng (đã ghi nhận xác nhận OWNER_REPORTED_CONFIRMATION; không chữ ký giả) |
| [`HS01_SUBMISSION_CONTENT.md`](./HS01_SUBMISSION_CONTENT.md) | Nội dung tiếng Việt dự kiến nộp cổng trường |
| [`SHA256SUMS.txt`](./SHA256SUMS.txt) | Mã băm SHA-256 cho toàn bộ tệp trong `HS01/` |

## 2. Kiểm kê `16` tài liệu học thuật gốc hiện có trong `.local/graduation-inputs/`

| # | Tệp | Ghi chú đối chiếu |
|---:|---|---|
| 1 | `Rubric_Do_An_Mon_Hoc_CNPM_v2 (1).docx` (`SRC-01`) | Đã có mặt (tên tệp có `(1)`, SHA-256 `97cf8d7e...`) |
| 2 | `Mục tiêu của đề tài.docx` (`SRC-02`) | Mới nhập (`creator/lastModifiedBy = Will Dung`) |
| 3 | `Bản cam kết sản phẩm cuối cùng và bộ metric đánh giá.docx` (`SRC-03`) | Mới nhập (`Will Dung`, ngày ghi `20/11/2026`, **chưa ký**) |
| 4–10 | `Báo cáo tuần 1.docx` .. `Báo cáo tuần 7.docx` (`SRC-04..10`) | Mới nhập (đủ 7 tệp, `Will Dung`) |
| 11–13 | `báo cáo tuần 9.docx`, `10.docx`, `11.docx` | Mới nhập (`Will Dung`; W11 nhắc PR #5 review của Hoàng) |
| 14 | `Báo cáo KLTN xây dựng website gợi ý phim.docx` (`SRC-11`) | Mới nhập (`10.97 MB`, bản thảo Ch.1–6 ngày `19/12/2026`; Ch.5 ghi `0` dữ liệu M08 thật) |
| 15 | `Architecture Diagram.png` | Mới nhập (`208 KB`) |
| 16 | `Use Case UML.png` | Mới nhập (`282 KB`) |

**Còn thiếu**: tệp nguồn `.drawio` gốc (`SRC-12..13`), báo cáo `W8` (nếu có), `W12`/`W14` (chưa đến hạn), bản gốc `SRC-14` manual QA log của Hoàng, biên bản phỏng vấn `STK-01..03`, dữ liệu thật `M08`, và chữ ký `SUP-01..04`.
