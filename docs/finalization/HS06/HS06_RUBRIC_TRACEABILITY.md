# Đối Chiếu Rubric Chính Thức TC2.5 & Cổng Chặn G5 (HS06)

- **Tiêu chí**: `TC2.5 — Testing Rigor, Coverage & Browser Playback QA` (`5 / 100` điểm)
- **Nguồn đối chiếu**: **`RUBRIC_SOURCE_VERIFICATION = RUBRIC_DOCX_UNAVAILABLE_LOCALLY`**
  - Tệp gốc `Rubric_Do_An_Mon_Hoc_CNPM_v2.docx` (`SRC-01`) **không có mặt** tại `.local/graduation-inputs/` trong workspace để agent kiểm tra trực tiếp từng câu chữ gốc.
  - Bảng định lượng và định tính dưới đây đối chiếu theo [`docs/finalization/FIN-03/OFFICIAL_RUBRIC_REQUIREMENTS.md`](../FIN-03/OFFICIAL_RUBRIC_REQUIREMENTS.md), [`RUBRIC_BLOCKING_RULES_REGISTER.md`](../FIN-03/RUBRIC_BLOCKING_RULES_REGISTER.md) và tiêu chí chuẩn của đề bài `HS06`.
- **Mức cao nhất có thể bảo vệ vững chắc**: **`LEVEL_4_DEFENSIBLE`** *(không gán điểm số chính thức; **KHÔNG** tuyên bố Level 5)*

---

## 1. Đối Chiếu Ngưỡng Định Lượng (`TC2.5`)

| Chỉ số | Level 3 | Level 4 | Level 5 | Thực tế đã xác minh (`ef5a493` / `2026-12-19`) | Mức đạt |
|---|---:|---:|---:|---|:---:|
| **Số tầng kiểm thử (Testing levels)** | `>= 1` | `>= 2` | `>= 4` | **5 tầng**: (1) Unit, (2) Integration/API & PG16 CI, (3) System/E2E Browser (`FIN-04D1`, `FIN-04D2-R1`, `FIN-04G-R2B`), (4) Automated Acceptance (`M05` `5/5`), (5) Non-Functional (`M10`, Load `1500/1500`, Security/SAST/SCA) | **L5** |
| **Độ phủ dòng/statement module cốt lõi** | `>= 30%` | `>= 50%` | `>= 70%` | **Backend Core** (`42` tệp): **`86.65%`** stmts (`4,045/4,668`, `75.34%` br). **Frontend Core** (`29` tệp, gồm cả `AdminMoviesPage.tsx` `0%`): **`76.12%`** lines (`1,495/1,964`, `71.90%` stmts). *(Không cộng trung bình BE/FE)* | **L5** |
| **Tỷ lệ test case tự động hóa** | `>= 20%` | `>= 50%` | `>= 70%` | **`20 / 40 = 50.00%`** chuẩn chặt (`21/40 = 52.50%` gồm partial; *cảnh báo độ nhạy nếu cộng `32` case ngoài `SRC-14`: `20/72 = 27.78%` → tụt về vùng L3*) | **L4** *(chặn L5)* |
| **Tỷ lệ pass kiểm thử CI gần nhất** | `>= 80%` | `>= 95%` | `100%` | **`100.00%`** active pass cục bộ trên mã đồng nhất `ef5a4930` (`1,264/1,264` offline + PG16 CI `27/27` ở Run `#30`, Run `#37`/`#39` `6/6` job xanh; *caveat*: raw log `#37`/`#39` cần `GITHUB_TOKEN`) | **L5** *(có caveat raw log)* |
| **Số lỗi Critical/Blocker tồn đọng** | `<= 3` | `<= 1` | `0` | **`0`** lỗi `Critical/Blocker` sản phẩm/runtime mở (toàn bộ `DEF-01..06`, `DEF-PG-RACE-01`, `DEF-HLS-DEVPROXY-01`, `DEF-FIN05A-CS02`, `DEF-FIN04G-SUB-RACE-01`, `DEF-SEC-F02-F03`, `DEF-FIN06B-01/04/05`, `UAT-01..10` đã `VERIFIED_CLOSED`) | **L5** *(xem caveat quy trình)* |

---

## 2. Đối Chiếu Yêu Cầu Định Tính (`TC2.5`)

| Yêu cầu định tính | Bằng chứng trong HS06 | Mức đáp ứng | Ghi chú trung thực |
|---|---|---:|---|
| **Kế hoạch kiểm thử (Test Plan)** | [`HS06_TEST_PLAN.md`](./HS06_TEST_PLAN.md) (`13` mục chuẩn tiếng Việt) | **Đạt** | Đầy đủ mục tiêu, phạm vi, chiến lược, công cụ, cô lập dữ liệu, entry/exit, rủi ro, vòng đời lỗi và hồi quy |
| **Truy vết tiêu chí chấp nhận (AC traceability)** | [`HS06_REQUIREMENT_TRACEABILITY.csv`](./HS06_REQUIREMENT_TRACEABILITY.csv) & [`HS06_TEST_CASES.csv`](./HS06_TEST_CASES.csv) | **Đạt** | Ánh xạ đủ `22/22` `AC-*` (`F01–F10`, `INFRA-CD`) + `F11`/`F12`; không bịa mã yêu cầu hay kết quả |
| **Bao phủ Positive / Negative / Boundary** | `HS06_TEST_CASES.csv` & `HS06_AUTOMATED_TEST_INVENTORY.csv` | **Đạt** | Có đầy đủ luồng chuẩn, trường hợp lỗi (401/403/404/409/422/429, token sai, file hỏng) và biên (95%, 10 track, 5 lần sai, corpus nhỏ, danh mục rỗng) |
| **Bug tracker & vòng đời lỗi** | [`HS06_DEFECT_REGISTER.csv`](./HS06_DEFECT_REGISTER.csv) (`41` dòng chuẩn hóa) | **Đạt một phần (CSV)** | Repository **không** dùng GitHub Issues (`0` issues); quản lý qua CSV register có trạng thái/commit/retest chuẩn hóa |
| **Kiểm thử hồi quy (Regression tests)** | [`HS06_REGRESSION_REPORT.md`](./HS06_REGRESSION_REPORT.md) | **Đạt** | `17` nhóm lỗi lớn đều có regression test tự động chạy xanh ngày `2026-12-19` |
| **Minh chứng thực thi thực tế** | `evidence/logs/*`, `evidence/coverage/*`, `evidence/screenshots/*` | **Đạt (có giới hạn)** | Đủ log/JUnit/XML tươi ngày `2026-12-19` + ảnh E2E/CI thật; **thiếu** raw log GitHub Run `#37`/`#39` (không có token) và log manual `SRC-14` của Hoàng |

---

## 3. Kiểm Tra Cổng Chặn Liên Quan (`G5` và Ranh Giới Với `G6`/`G7`)

- **Cổng chặn `G5` (Kiểm chứng QA & `0` lỗi Critical/P0 mở lúc phát hành/bảo vệ)**: **`G5 = CLEARED_FOR_PRODUCT_RUNTIME`** (`0` defect `Critical/Blocker` sản phẩm mở; `P0-01..P0-12` đã xử lý; CI `6/6` job xanh; SAST/CVE/secret gates sạch; *riêng `SRC-14` cần bổ sung để hoàn thiện chứng cứ thủ công*).
- **Ranh giới tách biệt**: `G6` (CI/CD — theo dõi ở `HS07`/`TC2.6`) và `G7` (khảo sát người dùng thật `M08` — theo dõi ở `TC2.7`) **không** được gộp vào kết luận của `TC2.5`.

---

## 4. Kết Luận Mức Rubric Cao Nhất Có Thể Bảo Vệ

- **Đề xuất mức bảo vệ**: **`LEVEL_4_DEFENSIBLE`** *(với phạm vi xác minh `40` test case chuẩn trong workspace)*.
- **Lý do KHÔNG tuyên bố Level 5**:
  1. Tỷ lệ tự động hóa test case đạt **`50.00%`** (`20/40`), đạt ngưỡng **Level 4 (`>= 50%`)**, **chưa đạt Level 5 (`>= 70%`)**.
  2. Nếu cộng thêm `32` test case thủ công ngoài workspace (`SRC-14` chưa xác thực deduplication), tỷ lệ độ nhạy giảm về **`27.78%` (`20/72`)** — ở mức **Level 3**; cần cung cấp và đối chiếu `SRC-14` thực tế nếu muốn bảo vệ vững chắc ngưỡng Level 4 trước phản biện khắt khe.
  3. Chưa tự kiểm lại trực tiếp bản gốc `Rubric_Do_An_Mon_Hoc_CNPM_v2.docx` (`SRC-01`), và thiếu raw log tải trực tiếp từ GitHub Actions Run `#37`/`#39`.
- **Không gán điểm số chính thức** (điểm cuối cùng do GVHD/Hội đồng chấm).
