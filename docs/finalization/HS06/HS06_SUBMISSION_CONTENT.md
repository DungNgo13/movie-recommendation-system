# HS06 — Nội Dung Nộp Bài (Tiếng Việt — Sẵn Sàng Dán)

**Hồ sơ minh chứng HS06 — Kế hoạch kiểm thử, bộ test case, mã nguồn test tự động, báo cáo độ phủ, danh sách defect và trạng thái (MovSug / Laetus)**

- **Repository**: `https://github.com/DungNgo13/movie-recommendation-system`
- **Production URL**: `https://tltn.laetus.io.vn` (Runtime SHA: `ef5a4930712f03ccb2eec3d50a789d464e522554`, DB Alembic: `e4b8c3f1a907`)
- **Xác minh đồng nhất mã nguồn**: `git diff ef5a493 -- backend frontend test_center .github` rỗng (bộ test chạy cục bộ ngày `2026-12-19` giống hệt từng byte so với Production).
- **Các tầng kiểm thử đã triển khai (`5` tầng)**:
  1. Unit Testing (`pytest`, `Vitest`)
  2. Integration / API / Security & PostgreSQL 16 CI (`TestClient`, `postgres:16-alpine`)
  3. System / E2E Browser (`FIN-04D1` local HLS, `FIN-04D2-R1` live R2, `FIN-04G-R2B` headed native fullscreen Chrome `159`)
  4. Automated Acceptance (`M05` Cold-Start Production `5/5 PASS` — đã `CLOSED` ngày `2026-12-18`)
  5. Non-Functional (`M10` `p95 = 327.671 ms`, load test loopback `1500/1500` `p95 = 18.235 ms`, SAST/CVE/Secret gates)
- **Kết quả thực thi tự động (`2026-12-19`, môi trường cô lập ngoại tuyến)**:
  - **Backend `pytest`**: **`712 passed`**, **`22 skipped`** (toàn bộ do thiếu PostgreSQL cục bộ), `0 failed`, `0 errors` (`87.66s`).
  - **Frontend `Vitest`**: **`501/501 passed`** trên `39` tệp, `0 failed`, `0 errors` (`12.67s`).
  - **TEC Self-Tests**: **`51/51 passed`** trên `6` module, `0 failed`, `0 errors` (`0.90s`).
  - **Tổng hợp**: **`1,264 / 1,264` (`100.00%`) active pass** (`1,286` unique automated nodes gồm `22` PG-only skip cục bộ, đã xác nhận xanh trên CI PG 16: Run `#30` raw log `27/27`, Run `#37`/`#39` `6/6` job xanh).
  - **Đối chiếu đường cơ sở lịch sử `1,244`**: Khớp chính xác `FIN-04G-R2A` (`697 BE + 496 FE + 51 TEC = 1,244`); tăng `+20` pass offline & `+1` PG-only sau PR #5/#6/#7.
- **Tỷ lệ tự động hóa test case (`M07`, tách biệt số lượng test function)**:
  - Chuẩn chặt trên danh mục thiết kế: **`20 / 40 = 50.00%`** (`21/40 = 52.50%` tính cả `1` partial; `20/22 = 90.91%` `AC-*`).
  - Kiểm tra độ nhạy nếu cộng `32` case thủ công ngoài workspace (`SRC-14`): **`20 / 72 = 27.78%`** (vẫn `>= 20%`).
- **Độ phủ mã nguồn (tách riêng Backend & Frontend, không cộng trung bình)**:
  - **Backend**: Toàn bộ `app/` **`79.24%`** stmts (`8,130/10,260`, `68.48%` br); Runtime non-eval **`87.81%`** stmts (`6,439/7,333`, `74.51%` br); **Core (`42` tệp)**: **`86.65%`** stmts (`4,045/4,668`, `75.34%` br).
  - **Frontend**: Toàn bộ `src/` **`71.63%`** lines (`2,233/3,117`, `68.47%` stmts, `56.90%` br, `65.16%` fn); **Core (`29` tệp, gồm `AdminMoviesPage.tsx` `0%`)**: **`76.12%`** lines (`1,495/1,964`, `71.90%` stmts).
- **Quản lý lỗi (`HS06_DEFECT_REGISTER.csv` — `41` mục)**:
  - **`26` `DEFECT`**: `24` `VERIFIED_CLOSED` (`2` Blocker, `11` Critical, `9` Major, `2` Minor), **`0` lỗi Blocker/Critical/Major mở**; `2` Minor hoãn/giới hạn (`OBS-UI-GUEST-BACK-BTN-01`, `OBS-MEDIA-FOSSILS-POSTER-01`).
  - Tách riêng: `8` `TECHNICAL_DEBT`, `3` `INFRA_LIMITATION` (gồm `/api/v1/health` `404`), `4` `ACADEMIC_GAP` (`SRC-14`, `M08`, `Rubric DOCX` cục bộ).
- **Kết luận `M07` & `TC2.5`**:
  - **`M07_STATUS = READY_FOR_OWNER_REVIEW`**: đạt **4/4** ngưỡng cam kết chính thức (`>= 1` tầng, `>= 20%` auto, `>= 30%` coverage, `>= 80%` pass). *Không dùng tỷ lệ CI workflow (`71.79%`) thay cho tỷ lệ pass test case.*
  - **`TC2_5_ALIGNMENT = LEVEL_4_DEFENSIBLE`**: đạt Level 5 ở số tầng (`5`), core coverage (`86.65%` BE / `76.12%` FE), active pass rate (`100%`) và `0` lỗi Blocker/Critical mở; **chưa tuyên bố Level 5** do tỷ lệ tự động hóa test case đạt `50.00% < 70%` (và còn thiếu log manual `SRC-14`, raw log CI `#37`/`#39`, tệp DOCX gốc cục bộ).
- **Gói đính kèm**: `MovSug_HS06_SOFTWARE_TESTING_EVIDENCE_FINAL.zip` (`< 5,000,000` bytes, kèm đầy đủ báo cáo, CSV truy vết, **93 tệp mã nguồn test**, JUnit/XML/coverage logs đã làm sạch, 6 ảnh chụp xác thực và `SHA256SUMS.txt`).
