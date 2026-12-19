# Chỉ Mục Minh Chứng HS01 (`HS01_EVIDENCE_INDEX.md`)

- **Gói nén nộp bài**: `MovSug_HS01_MEMBER_CONTRIBUTION_EVIDENCE_FINAL.zip` (`< 5,000,000` bytes; mã băm tại `MovSug_HS01_MEMBER_CONTRIBUTION_EVIDENCE_FINAL.zip.sha256`)
- **Repository**: <https://github.com/DungNgo13/movie-recommendation-system>
- **Xác minh toàn vẹn tệp**: [`SHA256SUMS.txt`](./SHA256SUMS.txt)

---

## 1. Danh Mục Tệp Trong `docs/finalization/HS01/`

| Tệp | Nội dung |
|---|---|
| [`HS01_MEMBER_ASSIGNMENT_REPORT.md`](./HS01_MEMBER_ASSIGNMENT_REPORT.md) | Báo cáo tổng hợp phân công & đóng góp thành viên (tiếng Việt) |
| [`HS01_WORK_BREAKDOWN_STRUCTURE.xlsx`](./HS01_WORK_BREAKDOWN_STRUCTURE.xlsx) | Bảng tính WBS 5 sheet tiếng Việt có công thức Excel (`COUNTIF`, `SUMIF`, `SUM`) |
| [`HS01_CONTRIBUTION_MATRIX.csv`](./HS01_CONTRIBUTION_MATRIX.csv) | Ma trận WBS `32` dòng (`6` lịch sử + `22` `M02` + `4` mở rộng), `19` cột chuẩn |
| [`HS01_DUNG_CONTRIBUTION.md`](./HS01_DUNG_CONTRIBUTION.md) | Báo cáo đóng góp cá nhân của Ngô Đình Dũng (`24810080`) theo 8 nhóm công việc |
| [`HS01_HOANG_CONTRIBUTION.md`](./HS01_HOANG_CONTRIBUTION.md) | Báo cáo đóng góp cá nhân của Nguyễn Thanh Hoàng (`24810082`) theo 8 nhóm công việc |
| [`HS01_M02_TRACEABILITY.md`](./HS01_M02_TRACEABILITY.md) | Đối chiếu ngưỡng `M02 >= 80%` và phân tách toàn nhóm vs cá nhân |
| [`HS01_MEMBER_CONFIRMATION.md`](./HS01_MEMBER_CONFIRMATION.md) | Phiếu xác nhận hai thành viên & bổ sung minh chứng ngoài Git (chưa ký) |
| [`HS01_SUBMISSION_CONTENT.md`](./HS01_SUBMISSION_CONTENT.md) | Nội dung tiếng Việt sẵn sàng dán vào cổng nộp |
| [`HS01_EVIDENCE_INDEX.md`](./HS01_EVIDENCE_INDEX.md) | Tệp chỉ mục này |
| [`SHA256SUMS.txt`](./SHA256SUMS.txt) | Danh sách mã băm SHA-256 cho toàn bộ tệp trong gói `HS01` |

## 2. Liên Kết GitHub Trực Tiếp (Truy Cập Công Khai)

- **PR #1 (TMDB VI fallback provenance)**: <https://github.com/DungNgo13/movie-recommendation-system/pull/1> (`582234a1`)
- **PR #2 (FIN-06A Linux & PG16 CI)**: <https://github.com/DungNgo13/movie-recommendation-system/pull/2>
- **PR #3 (FIN-04D R2/HLS streaming, tham chiếu)**: <https://github.com/DungNgo13/movie-recommendation-system/pull/3>
- **PR #4 (FIN-06B quality gates, tham chiếu)**: <https://github.com/DungNgo13/movie-recommendation-system/pull/4>
- **PR #5 (Release integration + PyJWT)**: <https://github.com/DungNgo13/movie-recommendation-system/pull/5> (`9e752da2`)
- **PR #5 Review bởi `hoangrua974` (`Nguyễn Thanh Hoàng`)**: <https://github.com/DungNgo13/movie-recommendation-system/pull/5#pullrequestreview-6372332527> (`APPROVED`, `2026-12-16T13:41:00Z`)
- **PR #6 (UAT Hotfix #1)**: <https://github.com/DungNgo13/movie-recommendation-system/pull/6> (`035a23ba`)
- **PR #7 (UAT Hotfix #2 — Production SHA `ef5a4930`)**: <https://github.com/DungNgo13/movie-recommendation-system/pull/7> (`ef5a4930`)
- **PR #8 (Docs-only traceability reconciliation)**: <https://github.com/DungNgo13/movie-recommendation-system/pull/8> (`21e56522`)
- **GitHub Actions CI Run `#37` (`ef5a4930`, `6/6` xanh)**: <https://github.com/DungNgo13/movie-recommendation-system/actions/runs/49982582838>
- **GitHub Actions CI Run `#39` (`21e56522`, `6/6` xanh)**: <https://github.com/DungNgo13/movie-recommendation-system/actions/runs/50319081810>

## 3. Tham Chiếu Nội Bộ Repository & Gói Bảo Toàn

- Kế hoạch phân công & chính sách: [`FIN-02/STUDENT_CONTRIBUTION_MATRIX.md`](../FIN-02/STUDENT_CONTRIBUTION_MATRIX.md), [`FIN-03/STUDENT_WORK_ALLOCATION_PLAN.md`](../FIN-03/STUDENT_WORK_ALLOCATION_PLAN.md), [`FIN-03/student_work_allocation.csv`](../FIN-03/student_work_allocation.csv)
- Nhật ký sử dụng AI: [`FIN-07/AI_USAGE_LOG.md`](../FIN-07/AI_USAGE_LOG.md)
- Báo cáo kiểm thử & CI/CD đã hoàn tất: [`HS06/HS06_SOFTWARE_TESTING_REPORT.md`](../HS06/HS06_SOFTWARE_TESTING_REPORT.md), [`HS07/HS07_CICD_DEPLOYMENT_REPORT.md`](../HS07/HS07_CICD_DEPLOYMENT_REPORT.md)
- Hồ sơ `M05` đã đóng (nguyên vẹn): `.local/final-evidence/M05_PRODUCTION_EVIDENCE_FINAL.zip` (`SHA-256: 7f4777ba...`)
- Hồ sơ `HS07` (nguyên vẹn): `.local/final-evidence/MovSug_HS07_CICD_DEPLOYMENT_EVIDENCE_FINAL.zip` (`SHA-256: d573d770...`)
- Hồ sơ `HS06` (nguyên vẹn): `.local/final-evidence/MovSug_HS06_SOFTWARE_TESTING_EVIDENCE_FINAL.zip` (`SHA-256: b1b548ec...`)

## 4. Tài Liệu Ngoài Workspace Chưa Có Mặt Cục Bộ (`MISSING_FROM_WORKSPACE`)

- `SRC-01`: `Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`
- `SRC-02`: `Mục tiêu của đề tài.docx`
- `SRC-03`: `MovSug_Ban_cam_ket_san_pham_va_metric_DU_THAO.docx`
- `SRC-04..SRC-10`: `Báo cáo tuần 1–7.docx`
- `SRC-11`: `Bao cao KLTN Xay dung website goi y phim.docx`
- `SRC-12..SRC-13`: `Architecture Diagram.drawio`, `Use Case UML.drawio`
- `SRC-14`: `MovSug_Week10_H01-H09_Hoang.docx`
