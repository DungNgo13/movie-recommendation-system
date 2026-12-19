# HS07 — Danh Mục & Truy Xuất Nguồn Gốc Minh Chứng (Evidence Index)

Tất cả các tệp trong gói `docs/finalization/HS07/` đều được tính mã băm tại [`SHA256SUMS.txt`](./SHA256SUMS.txt). **Không tệp minh chứng gốc nào bị sửa đổi hoặc ghi đè.**

---

## 1. Thành Phần Trong Gói HS07 (`docs/finalization/HS07/`)

| Tệp trong gói HS07 | Nội dung / Vai trò | Nguồn gốc (Provenance) | Trạng thái bằng chứng |
|---|---|---|---|
| `HS07_CICD_DEPLOYMENT_REPORT.md` | Báo cáo học thuật chính bằng tiếng Việt (tách bạch 6 ranh giới bắt buộc) | Tổng hợp từ toàn bộ nguồn `VERIFIED` dưới đây | **`VERIFIED`** |
| `HS07_OFFICIAL_RUBRIC_RECONCILIATION.md` | Đối chiếu Rubric `TC2.6` & cổng `G6` (loại bỏ `≤ 60 min` khỏi L3; `PARTIAL_LEVEL_3_ALIGNMENT`) | Nội dung đối chiếu `SRC-01` do Owner chuyển lại *(DOCX chưa có cục bộ)* | **`OWNER_REPORTED_SECONDARY_SOURCE`** |
| `HS07_RUBRIC_TRACEABILITY.md` | Ma trận chấm điểm `TC2.6` (định lượng + định tính), công thức, loại trừ, `G6`, `SUP-02 = PENDING` | `HS07_OFFICIAL_RUBRIC_RECONCILIATION.md` + `FIN-03` | **`PARTIAL_LEVEL_3_ALIGNMENT`** |
| `HS07_PIPELINE_INVENTORY.md` | Kiểm kê `.github/workflows/ci.yml`, 6 jobs, triggers, lịch sử 6 commits | `.github/workflows/ci.yml` + Git log + GitHub API | **`VERIFIED`** |
| `HS07_CI_RUN_HISTORY.csv` | Toàn bộ `39` lượt chạy GitHub Actions (`2026-12-04 → 2026-12-18`) | Public GitHub REST API (`runs_p1.json` + `run_jobs/*.json`) | **`VERIFIED`** |
| `HS07_DEPLOYMENT_HISTORY.csv` | Lịch sử triển khai phân tách rõ từng loại thực thi (`manual`, `CI-only`, `dry-run/sim`, `auto=0`) | `deployment-steps.log`, GitHub API, `FIN-06C2/C3` | **`VERIFIED`** |
| `HS07_PRODUCTION_ENVIRONMENT.md` | Hồ sơ môi trường `https://tltn.laetus.io.vn`, SHA, DB rev, kiến trúc đã ẩn nhạy cảm | `FINAL_RELEASE_ACCEPTANCE.txt`, probe `2026-12-19`, `FIN-06C1/C3` | **`VERIFIED`** *(DB rev tham chiếu log, không query trực tiếp DB prod)* |
| `HS07_OPERATIONS_AND_ROLLBACK.md` | Lock, firewall, backup/restore PG16, rollback scripts & giới hạn, secret/logging/monitoring | `deployment-steps.log`, `FIN-06C3-B`, `DEPLOYMENT_AND_ROLLBACK_READINESS.md` | **`VERIFIED`** |
| `HS07_EVIDENCE_INDEX.md` | Danh mục & bảng truy xuất nguồn gốc này | Nội bộ HS07 | **`VERIFIED`** |
| `HS07_SUBMISSION_CONTENT.md` | Nội dung ngắn gọn sẵn sàng dán lên cổng nộp bài (tiếng Việt) | Tổng hợp từ báo cáo chính | **`VERIFIED`** |
| `HS07_OWNER_REVIEW_CHECKLIST.md` | Danh sách kiểm tra cho Project Owner trước khi phê duyệt | Kiểm tra cuối gói HS07 | **`READY_FOR_FINAL_OWNER_APPROVAL`** |
| `HS07_FINAL_OWNER_ACCEPTANCE.md` | Hồ sơ nghiệm thu cuối chờ chữ ký Project Owner (`OWNER_REVIEW = PENDING`, `SUP-02 = PENDING`) | Tổng hợp đường cơ sở đã chấp nhận về nguyên tắc | **`READY_FOR_FINAL_OWNER_APPROVAL`** |
| `SHA256SUMS.txt` | Danh sách mã băm SHA-256 của mọi tệp trong `docs/finalization/HS07/` | Sinh tự động sau khi tạo xong toàn bộ tệp | **`VERIFIED`** |
| `evidence/workflows/ci.yml` | Bản sao nguyên vẹn tệp cấu hình pipeline thật (`488` dòng, `19,158 B`) | `.github/workflows/ci.yml` (`SHA-256: 323cb99708f13b47c6881acb4ee0f0b4ce4f9d80da2a9f33f3abb06762d7f969`) | **`VERIFIED`** |
| `evidence/logs/deployment-steps.sanitized.log` | Bản sao đã ẩn username OS & IP probe từ nhật ký Cutover/Hotfix | `.local/final-evidence/deployment-steps.log` (`Orig SHA-256: 003e2a720b32ae767efc7890262f90ecc17ffe09416cb7636d6567a2eac613a8`) | **`VERIFIED_SANITIZED`** |
| `evidence/logs/FINAL_RELEASE_ACCEPTANCE.sanitized.txt` | Bản sao hồ sơ đóng Cutover Production (`27` dòng, `617 B`) | `.local/final-evidence/FINAL_RELEASE_ACCEPTANCE.txt` (`SHA-256: ac112bd95d0c374860b491205c667f778e001848f0f4afc4b60ab529de13c17b`) | **`VERIFIED`** |
| `evidence/logs/M10_production_performance.json` | Đo độ trễ `GET /api/v1/movies` trên Production (`p95 = 327.671 ms`, `20/20 HTTP 200`) | `.local/final-evidence/M10_production_performance.json` (`SHA-256: 1e686fda1cab893e83648d948ec64982e22fd53fa7dd284e209966d34af97e49`) | **`VERIFIED`** |
| `evidence/logs/final-public-catalog.json` | Snapshot API catalog công khai lúc đóng cutover (`total: 27`) | `.local/final-evidence/final-public-catalog.json` (`SHA-256: 469e9573935687e6871fddf1c16c0ce9b2c5a765bf5e7b186f6daa9b3fb3f097`) | **`VERIFIED`** |
| `evidence/logs/final-public-index.html` | HTML Production snapshot lúc cutover (`index-Dc2_WCm4.js`, `index-BmechDy9.css`) | `.local/final-evidence/final-public-index.html` (`SHA-256: 01da6f1188fef8ae0e6ddc3b0e770579bdffc7b02f18bcb906a871ab2e4293d5`) | **`VERIFIED`** |
| `evidence/logs/live_readonly_probe_20261219.txt` | Kết quả probe HTTP read-only trực tiếp `2026-12-19T07:53:02Z` | Chạy `curl` HEAD/GET không auth tới `https://tltn.laetus.io.vn` | **`VERIFIED`** |
| `evidence/logs/github_api_summary_20261219.json` | Snapshot JSON đã rút gọn & làm sạch từ GitHub REST API (`39` runs, `229` jobs, `8` PRs, `0` deployments) | `https://api.github.com/repos/DungNgo13/movie-recommendation-system/...` | **`VERIFIED`** |
| `evidence/screenshots/SCREENSHOT_PROVENANCE.md` | Bảng ánh xạ tên gốc → tên chuẩn, dung lượng và SHA-256 của `8` ảnh chụp | Sao lưu nguyên byte từ ảnh Owner cung cấp (`2026-12-19`) và gói `M05` | **`VERIFIED`** |
| `evidence/screenshots/HS07_01_GITHUB_ACTIONS_HISTORY_p01.png` | Trang danh sách GitHub Actions ("39 workflow runs", `#39 → #33`, `241,070 B`) | Owner cung cấp `HS07_01_GITHUB_ACTIONS_HISTORY (1).png` (`SHA-256: eda1e23b...`) | **`VERIFIED`** |
| `evidence/screenshots/HS07_01_GITHUB_ACTIONS_HISTORY_p02.png` | Danh sách GitHub Actions — phần cuộn tiếp (`300,032 B`) | Owner cung cấp `HS07_01_GITHUB_ACTIONS_HISTORY (2).png` (`SHA-256: 5e756518...`) | **`VERIFIED`** |
| `evidence/screenshots/HS07_01_GITHUB_ACTIONS_HISTORY_p03.png` | Danh sách GitHub Actions — phần cuộn tiếp (`293,759 B`) | Owner cung cấp `HS07_01_GITHUB_ACTIONS_HISTORY (3).png` (`SHA-256: eb4f3340...`) | **`VERIFIED`** |
| `evidence/screenshots/HS07_01_GITHUB_ACTIONS_HISTORY_p04.png` | Danh sách GitHub Actions — phần cuộn tiếp (`265,176 B`) | Owner cung cấp `HS07_01_GITHUB_ACTIONS_HISTORY (4).png` (`SHA-256: 0e480ae1...`) | **`VERIFIED`** |
| `evidence/screenshots/HS07_01_GITHUB_ACTIONS_HISTORY_p05.png` | Danh sách GitHub Actions — phần cuộn tiếp (`253,364 B`) | Owner cung cấp `HS07_01_GITHUB_ACTIONS_HISTORY (5).png` (`SHA-256: ef2e1601...`) | **`VERIFIED`** |
| `evidence/screenshots/HS07_01_GITHUB_ACTIONS_HISTORY_p06.png` | Trang 2 GitHub Actions (`#9 → #1`, `250,798 B`) | Owner cung cấp `HS07_01_GITHUB_ACTIONS_HISTORY (6).png` (`SHA-256: dafa84cc...`) | **`VERIFIED`** |
| `evidence/screenshots/HS07_02_CI_RUN_SUCCESS.png` | Chi tiết Run `#37` (`49982582838`, `ef5a493`, `Success`, `2m 59s`, `6/6` xanh, `110,497 B`) | Owner cung cấp `HS07_02_CI_RUN_SUCCESS.png` (`SHA-256: 10e10854...`) | **`VERIFIED`** |
| `evidence/screenshots/prod_cs_05_ui_vi_cold_start.png` | Ảnh chụp giao diện tiếng Việt thật trên Production `https://tltn.laetus.io.vn` (`896,030 B`) | Trích sao từ `.local/final-evidence/m05-production/screenshots/prod_cs_05_ui_vi_cold_start.png` *(thuộc gói M05 đã đóng)* | **`VERIFIED`** |

---

## 2. Minh Chứng Gốc Liên Quan Giữ Ngoài ZIP (Bảo Toàn Nguyên Vẹn / Quá Dung Lượng / Chứa Chi Tiết Nội Bộ)

| Tài liệu gốc (trên repo / máy cục bộ) | Dung lượng / SHA-256 gốc | Lý do giữ ngoài ZIP `< 5 MB` |
|---|---|---|
| `.local/final-evidence/M05_PRODUCTION_EVIDENCE_FINAL.zip` | `7,903,920 B` / `7f4777ba5689a10dfb6573f096d557e1ffd7c27b6b165b2cc8dfc10d2c1eba5f` | Gói M05 đã đóng & được duyệt riêng (lớn hơn `5 MB`, tuyệt đối không sửa). |
| `.local/fin-product-release-readiness/PRODUCTION_RELEASE_RUNBOOK.md` | `66,144 B` / `49651e765412d94818082a406ce7854d2b0e3bc2236d8a1350faabb0329e6aa0` | Có chứa chi tiết IP nội bộ/proxy/cổng SSH quản trị — không đính kèm bản thô vào ZIP nộp công khai. |
| `.local/fin-product-release-readiness/deploy-movsug.sh` | `48,103 B` / `d9b376a5fcefb7bc8fbc6050ee32bc2b68b848b6caebc101dc76e97b8b3e5c6a` | Script vận hành chứa tham chiếu hạ tầng nội bộ VPS (tham khảo đọc nội bộ, không chạy). |
| `.local/fin-product-release-readiness/rollback-movsug.sh` | `17,630 B` / `d8c2edce77cfb5535cde53527594e6c997aea22ec32193785affebdb0302682f` | Script rollback nội bộ VPS (tham khảo đọc nội bộ). |
| `.local/fin-06c2-script/` (`45` mock scenarios) & `.local/fin-06c3-pre/` (`53` mock scenarios) | Hàng trăm log sandbox | Chỉ là dry-run/simulation trên Windows Git Bash — **EXCLUDED** khỏi số lần deploy. |
| `.local/final-evidence/deployment-steps.log` (bản thô) | `1,560 B` / `003e2a720b32ae767efc7890262f90ecc17ffe09416cb7636d6567a2eac613a8` | Giữ nguyên bản gốc; chỉ đưa bản đã ẩn thông tin nhạy cảm (`deployment-steps.sanitized.log`) vào ZIP. |
| `.local/final-evidence/MovSug_HS07_CICD_DEPLOYMENT_EVIDENCE.zip` | `945,357 B` / `ef28856f2f0d36a08beab7d12ac98ddc2320734da3c0d523016387f310c13cbf` | Bản nháp gói HS07 vòng 1 (bảo toàn nguyên vẹn). |
| `.local/final-evidence/MovSug_HS07_CICD_DEPLOYMENT_EVIDENCE_FINAL_v1_20261219T1512.zip` | `950,154 B` / `e734dcba9eba351b9760f348dd08626782cefc5218b756ce3f22255c90a88b5d` | Bản gói FINAL trước khi chèn ảnh Owner và đối chiếu `SRC-01` (bảo toàn nguyên vẹn làm lịch sử). |
| `.local/final-evidence/hs07-owner-screenshots-original/` | `7` tệp PNG gốc | Bản sao nguyên tên & nguyên byte của ảnh GitHub do Owner cung cấp ngày `2026-12-19`. |
| `.local/final-evidence/MovSug_HS07_CICD_DEPLOYMENT_EVIDENCE_FINAL.zip.sha256` | Metadata checksum ngoài ZIP | Ghi SHA-256 và dung lượng thực tế của gói `FINAL.zip` hiện hành (tránh hash vòng). |
| `Rubric_Do_An_Mon_Hoc_CNPM_v2.docx` (`SRC-01`) | Không có cục bộ | **`OWNER_REPORTED_SECONDARY_SOURCE`** — ChatGPT đã đọc trực tiếp theo Owner; tệp không có tại `.local/graduation-inputs/` để agent tự kiểm lại. |

---

## 3. Minh Chứng Còn Thiếu / Hạn Chế Đã Công Khai (Không Tạo Giả)

1. **Bản cục bộ `SRC-01` (`Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`)**: chưa đặt tại `.local/graduation-inputs/`; đối chiếu hiện giữ nhãn **`OWNER_REPORTED_SECONDARY_SOURCE`**.
2. **Xác nhận GVHD `SUP-02`** (`DEC-09` — không dùng Docker): **`PENDING_SUPERVISOR_CONFIRMATION`** (chưa được phê duyệt).
3. Tệp `Dockerfile` / `docker-compose.yml`, pipeline CD tự động, GitHub Deployments/Environments, Git tags/Releases, môi trường Staging.
4. Endpoint `GET /api/v1/health` (đang trả `404`), hệ thống monitoring/alerting tập trung và centralized logging.
5. Bản sao lưu DB ngoài máy chủ (off-host) và sao lưu tệp media/subtitle vật lý.
6. Truy vấn trực tiếp DB Production (`SELECT version_num FROM alembic_version`) trong phiên HS07 (revision `e4b8c3f1a907` được tham chiếu chéo từ log cutover và acceptance).
7. Ảnh chụp terminal nội bộ VPS (không đưa vào gói nộp công khai; thay bằng log cutover đã ẩn thông tin nhạy cảm).
