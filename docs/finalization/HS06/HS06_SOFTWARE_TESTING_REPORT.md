# Báo Cáo Tổng Hợp Kiểm Thử Phần Mềm — HS06 (`MovSug / Laetus`)

- **Dự án**: MovSug / Laetus — Hệ thống Gợi ý và Phát phim Trực tuyến (`DungNgo13/movie-recommendation-system`)
- **Production URL**: <https://tltn.laetus.io.vn>
- **Hồ sơ học thuật**: `HS06 — Kế hoạch kiểm thử, bộ test case, mã nguồn test tự động, báo cáo độ phủ, danh sách defect và trạng thái`
- **Hạn nộp**: `25/12/2026, 22:34 UTC+7`
- **Ngày hoàn tất kiểm toán**: `2026-12-19` (`UTC+7`)
- **Phiên bản mã nguồn**: Production Runtime SHA `ef5a4930712f03ccb2eec3d50a789d464e522554` (`HEAD = 8fb000b466b0de1773b2bcdcb09aff6c4dd4be14` — `git diff` rỗng trên `backend/`, `frontend/`, `test_center/`, `.github/`; DB Alembic `e4b8c3f1a907`; `origin/main` `21e56522` chỉ thêm tài liệu PR #8)
- **Trạng thái đề xuất**:
  - **`HS06_STATUS = READY_FOR_OWNER_REVIEW`** *(chưa đánh dấu `CLOSED`)*
  - **`M07_STATUS = READY_FOR_OWNER_REVIEW`** *(chưa đánh dấu `CLOSED`)*
  - **`TC2_5_ALIGNMENT = LEVEL_4_DEFENSIBLE`** *(không gán điểm số chính thức; **không** tuyên bố Level 5)*
- **Bảo toàn đường cơ sở đã đóng**: `Feature Freeze = ACTIVE`, `Production Cutover = CLOSED`, `M05 = CLOSED (PASS 5/5)`, `HS07` giữ nguyên không chỉnh sửa.

---

## 1. Tóm Tắt Điều Hành (Executive Summary)

1. **Thực thi kiểm thử tự động mới (`2026-12-19`, môi trường cô lập ngoại tuyến)**:
   - **Backend (`pytest 9.1.1`)**: **`712 passed`**, **`22 skipped`** (`100%` do thiếu PostgreSQL server cục bộ), **`0 failed`**, **`0 errors`**, `87.66s` (`exit_code=0`).
   - **Frontend (`Vitest 4.1.12`)**: **`501 passed`**, **`0 skipped`**, **`0 failed`**, **`0 errors`** trên `39` tệp kiểm thử, `12.67s` (`exit_code=0`).
   - **TEC Self-Tests (`pytest`)**: **`51 passed`**, **`0 failed`**, **`0 errors`** trên `6` module, `0.90s` (`exit_code=0`).
   - **Tổng hợp**: **`1,264 / 1,264` (`100.00%`) bài chạy kích hoạt PASS**; **`1,286` unique automated nodes** (kể cả `22` bài PG-only được kiểm chứng qua GitHub Actions PG 16 — Run `#30` raw log `27/27`, Run `#37`/`#39` `6/6` job xanh).
   - **Đối chiếu baseline lịch sử `1,244`**: Khớp chính xác **`FIN-04G-R2A` (`b3efe09`: `697 BE + 496 FE + 51 TEC = 1,244`)**; tăng **`+20` pass offline** và **`+1` skip PG-only** từ các bản sửa bảo mật F02/F03 (`ab8154e`) và UAT Hotfix #1/#2 (`9f1b40a`, `f82a6d7`).
2. **Tỷ lệ tự động hóa test case (`M07`)**: **`20 / 40 = 50.00%`** chuẩn chặt (`21/40 = 52.50%` tính cả `1` partial `TC-F03-01-AUTO`; `20/22 = 90.91%` theo `AC-*`; độ nhạy nếu cộng thêm `32` case ngoài `SRC-14`: **`20/72 = 27.78%`** — vẫn vượt ngưỡng `>= 20%`).
3. **Độ phủ mã nguồn xác thực (không cộng trung bình BE/FE)**:
   - **Backend `app/`**: Whole **`79.24%`** stmts (`8,130/10,260`, `68.48%` br); Runtime Non-Eval **`87.81%`** stmts (`6,439/7,333`, `74.51%` br); **Backend Core (`42` tệp)**: **`86.65%`** stmts (`4,045/4,668`, `75.34%` br).
   - **Frontend `src/`**: Overall **`71.63%`** lines (`2,233/3,117`, `68.47%` stmts, `56.90%` br, `65.16%` fn); **Frontend Core (`29` tệp, gồm cả `AdminMoviesPage.tsx` `0%`)**: **`76.12%`** lines (`1,495/1,964`, `71.90%` stmts).
4. **Sổ quản lý lỗi ([`HS06_DEFECT_REGISTER.csv`](./HS06_DEFECT_REGISTER.csv))**: `41` mục tách bạch rõ theo loại: **`26` `DEFECT`** (`2` Blocker, `11` Critical, `9` Major, `4` Minor → **`24` `VERIFIED_CLOSED`**, **`0` Blocker/Critical/Major mở**, `2` Minor hoãn/giới hạn đã biết), `8` `TECHNICAL_DEBT`, `3` `INFRA_LIMITATION`, `4` `ACADEMIC_GAP`.
5. **Kết luận `M07` & `TC2.5`**:
   - **`M07`**: Đạt **4/4** ngưỡng cam kết chính thức (`>= 1` tầng, `>= 20%` auto, `>= 30%` coverage, `>= 80%` pass) → **`READY_FOR_OWNER_REVIEW`**.
   - **`TC2.5`**: **`LEVEL_4_DEFENSIBLE`** (bị chặn lên Level 5 bởi tỷ lệ tự động hóa `50.00% < 70%`, cùng các giới hạn đã nêu rõ về `SRC-14`, raw log CI `#37`/`#39` và tệp Rubric DOCX cục bộ).

---

## 2. Nguồn Minh Chứng Đã Kiểm Toán (Phân Biệt Hiện Hành vs Lịch Sử)

| Nhóm nguồn | Loại | Commit / Ngày | Kết quả chính |
|---|---|---|---|
| `HS06` fresh `pytest` + `--cov-branch` | `CURRENT_EXECUTION` | `8fb000b` (`≡ ef5a493`) / `2026-12-19` | `712` pass, `22` skip (PG), `0` fail, `79.24%` whole / `86.65%` core |
| `HS06` fresh `Vitest` + `coverage-v8` | `CURRENT_EXECUTION` | `8fb000b` (`≡ ef5a493`) / `2026-12-19` | `501/501` pass (`39` files), `71.63%` lines / `76.12%` core |
| `HS06` fresh `TEC` self-tests | `CURRENT_EXECUTION` | `8fb000b` (`≡ ef5a493`) / `2026-12-19` | `51/51` pass (`6` modules) |
| GitHub Actions CI (`39` runs) | `HISTORICAL_EVIDENCE` | `#37` `ef5a493` (`2026-12-17`), `#39` `21e5652` (`2026-12-18`) | `6/6` job xanh; Run `#30` raw PG16 `27/27` (`0` skip); workflow rate `28/39 = 71.79%` |
| `FIN-04G` & `FIN-04G-R2A/R2B` (`F11/F12`) | `HISTORICAL_EVIDENCE` | `7fd2df7`–`a35d570` / `2026-12-15` | `72/72` reconciled, `8/8` PG concurrency, headed Chrome 159 native fullscreen `PASS` |
| `FIN-04D1` & `FIN-04D2-R1` (`M06`) | `HISTORICAL_EVIDENCE` | `a2bb288` / `0c997ef` (`2026-12-05`–`06`) | `2/2` local MP4 + `2/2` live R2 (`18/25` S3 ops, `0` orphan), resume `<= 0.943s` |
| `M05` Production E2E (`CLOSED`) | `HISTORICAL_EVIDENCE` | `ef5a493` / `2026-12-17`–`18` | `5/5 PASS` (AI Agent Playwright, Chrome 159), `OWNER_REVIEW=APPROVED` |
| `M10` & Staged Loopback Load Test | `HISTORICAL_EVIDENCE` | `ef5a493` / `2026-12-17` & `2026-12-19` | `M10`: `20/20`, `p95=327.671ms`; Load: `1500/1500`, `p95=18.235ms` |
| PR #8 `TEST_AUTOMATION_TRACEABILITY.csv` | `HISTORICAL_EVIDENCE` | `2ee64a5` / `2026-12-18` | `40` canonical TCs, tách rõ Aggregate Owner UAT vs missing `SRC-14` |
| `FINAL_RELEASE_ACCEPTANCE.txt` | `HISTORICAL_EVIDENCE` | `ef5a493` / `2026-12-17` | `FINAL_UAT=12/12_PASS`, `DEFECT_RETEST=10/10_PASS`, `M09=PASS` |

---

## 3. Phân Biệt Rạch Ròi Số Lượng Không Đánh Đồng

| Khái niệm | Giá trị thực tế | Ý nghĩa |
|---|---:|---|
| **Số tệp kiểm thử tự động** | **`91`** (`46` BE + `39` FE + `6` TEC) | Số file mã nguồn test |
| **Số định nghĩa hàm test tĩnh** | **`1,221`** (`698` BE + `472` FE + `51` TEC) | Số `def test_*` / `it()`/`test()` trong mã |
| **Số node thực thi (kể cả parameterized)** | **`1,286`** (`734` BE + `501` FE + `51` TEC) | `1,264` offline pass + `22` PG-only skip cục bộ |
| **Số test case nghiệp vụ chuẩn (`M07`)** | **`40`** (`20` strict auto, `1` partial, `1` not impl, `18` manual) | Mẫu số chính thức tính tỷ lệ tự động hóa `50.00%` |

---

## 4. Hạng Mục UAT & Minh Chứng Còn Thiếu (Không Lặp Lại `M05` / `FIN-04D` / `FIN-04G`)

Đã xác nhận **`M05` (`5/5`)**, **`FIN-04D1`/`FIN-04D2-R1` (`M06`)**, **`FIN-04G` (`72/72` + headed fullscreen)** và **`FINAL_RELEASE_ACCEPTANCE` (`12/12` aggregate)** đã hoàn tất trên bản `ef5a4930`. Chỉ giữ lại **danh sách ngắn gọn** những hạng mục thực sự còn thiếu (không chặn `M07` kỹ thuật):

### Dành cho Nguyễn Thanh Hoàng (`24810082`)
- [ ] **Thu hồi/nộp `SRC-14`** (file log kiểm thử thủ công từng case: `TC-F01-01/02-MAN`, `TC-F02-02/03-MAN`, `TC-F03-01-MAN`, `TC-F04-01-MAN`, `TC-F05-01-MAN`, `TC-F08-02-MAN`) kèm tester, thời gian, expected/actual và ảnh chụp nếu cần nâng độ chắc chắn định tính cho `HS06`.
- [ ] **Kiểm thử responsive cơ bản `1280px` & `375px`** (`TC-F02-03-MAN`) trên `https://tltn.laetus.io.vn` (xác nhận không tràn ngang).
- [ ] **Thực hiện khảo sát người dùng thật `M08` (`TC-F07-01-MAN`, `TC-F08-01-MAN`)**: tối thiểu **`3–5` người dùng thật** cho mục tiêu 6–7 điểm (chậm nhất `25/12/2026`). *(Độc lập với `M07`/`TC2.5`.)*

### Dành cho Ngô Đình Dũng (`24810080`)
- [ ] **Ký duyệt `HS06` & `M07`** tại [`HS06_FINAL_OWNER_ACCEPTANCE.md`](./HS06_FINAL_OWNER_ACCEPTANCE.md) sau khi rà soát gói ZIP và báo cáo.
- [ ] *(Tùy chọn nếu muốn tự kiểm lại nguyên văn Rubric/CI raw)*: Đặt tệp `Rubric_Do_An_Mon_Hoc_CNPM_v2.docx` vào `.local/graduation-inputs/` và xuất log thô Run `#37` (`49982582838`) từ trình duyệt GitHub đã đăng nhập.
- [ ] *(Không làm trong Feature Freeze — ghi nhận nợ kỹ thuật)*: Endpoint `GET /api/v1/health` (`TC-INFRA-01-AUTO`), UI test cho `AdminMoviesPage.tsx`, và `OBS-UI-GUEST-BACK-BTN-01`.

---

## 5. Chỉ Mục Tài Liệu HS06

Xem danh sách đầy đủ toàn bộ tệp, đường dẫn, mã băm và giới hạn lưu trữ tại [`HS06_EVIDENCE_INDEX.md`](./HS06_EVIDENCE_INDEX.md).
- Kế hoạch kiểm thử: [`HS06_TEST_PLAN.md`](./HS06_TEST_PLAN.md)
- Bộ test case: [`HS06_TEST_CASES.csv`](./HS06_TEST_CASES.csv)
- Ma trận truy vết yêu cầu: [`HS06_REQUIREMENT_TRACEABILITY.csv`](./HS06_REQUIREMENT_TRACEABILITY.csv)
- Kiểm kê test tự động: [`HS06_AUTOMATED_TEST_INVENTORY.csv`](./HS06_AUTOMATED_TEST_INVENTORY.csv)
- Kết quả thực thi hiện hành & lịch sử: [`HS06_TEST_EXECUTION_RESULTS.csv`](./HS06_TEST_EXECUTION_RESULTS.csv)
- Báo cáo độ phủ: [`HS06_COVERAGE_REPORT.md`](./HS06_COVERAGE_REPORT.md)
- Sổ lỗi: [`HS06_DEFECT_REGISTER.csv`](./HS06_DEFECT_REGISTER.csv)
- Báo cáo hồi quy: [`HS06_REGRESSION_REPORT.md`](./HS06_REGRESSION_REPORT.md)
- Báo cáo nghiệm thu `M07`: [`M07_ACCEPTANCE_REPORT.md`](./M07_ACCEPTANCE_REPORT.md)
- Đối chiếu Rubric `TC2.5`: [`HS06_RUBRIC_TRACEABILITY.md`](./HS06_RUBRIC_TRACEABILITY.md)
- Nội dung dán nộp bài: [`HS06_SUBMISSION_CONTENT.md`](./HS06_SUBMISSION_CONTENT.md)
- Hồ sơ phê duyệt Owner: [`HS06_FINAL_OWNER_ACCEPTANCE.md`](./HS06_FINAL_OWNER_ACCEPTANCE.md)
