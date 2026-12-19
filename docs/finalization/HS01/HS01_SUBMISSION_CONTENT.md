# HS01 — Nội Dung Nộp Bài (Tiếng Việt — Sẵn Sàng Dán)

**Hồ sơ minh chứng HS01 — Bảng phân công công việc & đóng góp theo từng thành viên (MovSug / Laetus)**

- **Repository**: `https://github.com/DungNgo13/movie-recommendation-system` (Production: `https://tltn.laetus.io.vn`, SHA `ef5a4930712f03ccb2eec3d50a789d464e522554`)
- **Hạn nộp**: `25/12/2026, 16:48 UTC+7`
- **Thành viên nhóm (`DEC-02`)**:
  - **Ngô Đình Dũng** — MSSV `24810080` (GitHub: `DungNgo13`)
  - **Nguyễn Thanh Hoàng** — MSSV `24810082` (GitHub: `hoangrua974`)
  - **GVHD**: `TS. PHAN THỊ THỂ`
- **Cấu trúc WBS (`32` dòng, tách rõ 3 lớp để không tính trùng `M02`)**:
  - `6` gói lịch sử trước `FIN-03` (`WP-HIST-01..06`, `wbs_weight_m02 = 0`): `5` gói kỹ thuật `VERIFIED_COMPLETED`, `1` gói `W1–W7`/sơ đồ ban đầu `NOT_VERIFIED` do thiếu file gốc.
  - **`22` gói `M02` chính thức (`100` điểm kế hoạch)**: `WP-D01..D12` (`55` điểm Dũng) + `WP-H01..H10` (`45` điểm Hoàng — gắn nhãn `PROPOSED_REMAINING_WORK_ALLOCATION`).
  - `4` gói mở rộng & đóng gói minh chứng (`WP-EXT-01..04`, `wbs_weight_m02 = 0`): `FIN-04G` (`F11/F12`), `M05` (`CLOSED`), `HS07`, `HS06`.
- **Tóm tắt minh chứng thực tế đã xác minh**:
  - **Ngô Đình Dũng (`24810080`)**: `284` commits trên `origin/main` (`2026-03-19` → `2026-12-18`); triển khai chính Backend/Frontend/DB (`e4b8c3f1a907`), RecSys `TF-IDF v1.1`, bảo mật Auth/PyJWT, streaming HLS/R2, CI/CD & triển khai Production (`HS07`), kiểm thử tự động `1,264/1,264` active pass (`HS06`), `M05` (`CLOSED`). Đạt **`24/55` điểm `VERIFIED_COMPLETED` + `11/55` điểm `COMPLETED_PENDING_VERIFICATION`**.
  - **Nguyễn Thanh Hoàng (`24810082`)**: `0` commits Git; minh chứng xác minh được gồm **PR #5 guided member review [`#6372332527`](https://github.com/DungNgo13/movie-recommendation-system/pull/5#pullrequestreview-6372332527) (`APPROVED`, `HCR-01..05`, ghi rõ hỗ trợ Dũng & AI)**, `2` dòng `AI_USAGE_LOG` (`AI-004`, `AI-010`, chờ xác nhận prompt), và video kiểm thử phát ngắn một phần (`FIN-04D`). Các tệp ngoài workspace (`SRC-04..10` W1–W7, `W10`, `SRC-14`, Rights CSV, `STK-01..03`) được ghi trung thực `NOT_VERIFIED`; `M08` (`WP-H05/H06`) đang `BLOCKED` (`0/15` người dùng thật).
- **Đối chiếu `M02` (`>= 80%`) & nguyên tắc công bằng**:
  - Toàn nhóm hiện có `24/100` `VERIFIED_COMPLETED` + `11/100` `COMPLETED_PENDING_VERIFICATION` = **`35/100` điểm kỹ thuật** → **`M02_STATUS = PARTIAL / NOT_READY_FOR_PASS`**.
  - **Không** ấn định tỷ lệ đóng góp `50/50` hay `55/45`, **không** bịa đặt giờ công/commit/chữ ký, và **không** coi AI là thành viên sinh viên độc lập.
- **Trạng thái**: **`HS01_STATUS = READY_FOR_MEMBER_REVIEW`** *(chờ cả hai thành viên rà soát, bổ sung minh chứng ngoài Git nếu có, và ký xác nhận tại `HS01_MEMBER_CONFIRMATION.md`)*.
- **Gói đính kèm**: `MovSug_HS01_MEMBER_CONTRIBUTION_EVIDENCE_FINAL.zip` (`< 5,000,000` bytes, gồm báo cáo tiếng Việt, file Excel 5 sheet có công thức `HS01_WORK_BREAKDOWN_STRUCTURE.xlsx`, `HS01_CONTRIBUTION_MATRIX.csv`, báo cáo từng thành viên, đối chiếu `M02`, phiếu xác nhận & `SHA256SUMS.txt`).
