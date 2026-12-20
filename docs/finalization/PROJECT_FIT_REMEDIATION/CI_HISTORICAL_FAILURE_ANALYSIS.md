# Phân Tích Điều Tra 11 Lần Chạy CI Thất Bại Lịch Sử (`CI_HISTORICAL_FAILURE_ANALYSIS.md`)

- **Dự án**: MovSug / Laetus (`DungNgo13/movie-recommendation-system`)
- **Ngày điều tra (chỉ đọc)**: `2026-12-20`
- **Người thực hiện**: Antigravity AI Coding Assistant, executed under Project Owner Ngô Đình Dũng (24810080) authorization on 2026-12-20
- **Workflow duy nhất**: `.github/workflows/ci.yml` (`MovSug CI (Linux & PostgreSQL Verification)` — `CI_ONLY_WORKFLOW`, 6 jobs song song)
- **Nguồn dữ liệu chính**:
  - Baseline đóng băng `HS07`: [`docs/finalization/HS07/HS07_CI_RUN_HISTORY.csv`](../HS07/HS07_CI_RUN_HISTORY.csv) (`39` runs: `2026-12-04` → `2026-12-18`)
  - Bản chụp GitHub Actions REST API (`runs_p1.json` và `run_jobs/<run_id>.json` của `39` runs)
  - Kiểm tra **chỉ đọc** trực tiếp GitHub public API ngày `2026-12-20` (`40` runs: phát sinh thêm **Run `#40`** ngày `2026-12-19` sau thời điểm đóng băng `HS07`)
  - Lịch sử Git nội bộ cho các commit lỗi và commit khắc phục (`951a8c3d`, `47c4ebe5`, `87a4b33e`, `83007192`, `bb69d3cc`, `1adb825f`, `53608899`, `c6a2d33e`, `b3efe09e`, `a35d5705`)

> [!IMPORTANT]
> **Bảo toàn baseline**: Không có workflow nào được chạy lại (`0` reruns), không sửa `.github/workflows/ci.yml`, và **không mở lại hồ sơ `HS07`**. Tài liệu này giải trình minh bạch `11` lần chạy không thành công mà Project-FIT đã ghi nhận (`28/39 = 71.79%`).

---

## 1. Đối Chiếu Số Liệu Tổng Quan & Phân Loại Conclusion

| Chỉ số | Baseline Project-FIT / `HS07` (đóng băng `18/12`) | Kiểm tra API chỉ đọc (`20/12`) | Ghi chú |
|---|---:|---:|---|
| Tổng số workflow runs | **`39`** | **`40`** | Thêm Run `#40` (`50478495747`, PR nhánh `docs/thesis-mau4-mau5-guidelines-20261219`) |
| `conclusion = success` | **`28`** | **`29`** | Run `#40` đạt `6/6` jobs `success` |
| `conclusion = failure` | **`11`** | **`11`** | **`0`** thất bại mới sau `2026-12-15` |
| `cancelled` / `timed_out` / `skipped` / `neutral` | **`0`** | **`0`** | Mọi `11/11` đều là `conclusion = failure` thật sự |
| Tỷ lệ thành công (run-level) | **`28 / 39 = 71.79%`** | **`29 / 40 = 72.50%`** | Báo cáo song song cả hai mốc, không sửa `HS07` |
| Tỷ lệ thành công (job-level) | **`212 / 229 = 92.58%`** | **`218 / 235 = 92.77%`** | `17` jobs lỗi trên tổng số jobs đã thực thi |
| Nhánh `main` (post-merge CI) | **`4 / 4 = 100.00%`** | **`4 / 4 = 100.00%`** | Runs `#33`, `#35`, `#37` (Production), `#39` |
| Chuỗi xanh liên tiếp gần nhất | **`13`** (`#27..#39`) | **`14`** (`#27..#40`) | Từ `2026-12-15 11:06 ICT` tới nay |

**Kết luận về `cancelled` / non-success khác**: Toàn bộ `11/11` lần chạy không thành công đều mang `status = completed` và `conclusion = failure`. **Không** có lần chạy nào bị `cancelled`, `timed_out`, `action_required`, `skipped` hay `neutral`.

---

## 2. Phân Tích Khuếch Đại Do Trigger (`11` Runs = `6` Commits = `5` Cụm Nguyên Nhân)

Mặc dù lịch sử ghi nhận **`11` workflow runs** có `conclusion = failure`, phân tích theo `head_sha` và `trigger_event` cho thấy:

- Số commit khác nhau gây ra `11` runs lỗi: **`6` commits** (`951a8c3d`, `87a4b33e`, `83007192`, `bb69d3cc`, `53608899`, `b3efe09e`).
- Số runs **bị khuếch đại do kích hoạt trùng lặp `pull_request`** (PR #4 và/hoặc PR #5 chạy đồng thời cùng `push` trên cùng `head_sha` trong vòng 2–5 giây): **`6 / 11` runs (`54.55%`)** gồm `#9`, `#22`, `#23`, `#25`, `#26` (và `#8` là docs-only push trước khi có quyết định PyJWT).
  - Cụ thể: `5` runs là primary trigger cho các commit code/config lỗi (`#1`, `#6`, `#7`, `#21`, `#24`), `1` run là push commit tài liệu trước quyết định Owner (`#8`), và **`5` runs là trigger `pull_request` trùng SHA** (`#9` trùng `#8`; `#22` & `#23` trùng `#21`; `#25` & `#26` trùng `#24`).
- Số cụm nguyên nhân gốc độc lập (**root-cause clusters**): **`5` cụm (`C1..C5`)**, trong đó **tất cả `5/5` cụm (`11/11` runs) đều đã `RESOLVED_VERIFIED`** trước ngày `2026-12-15`.

---

## 3. Điều Tra Chi Tiết Theo 5 Cụm Nguyên Nhân (`C1..C5`)

### Cụm `C1` — Run `#1` (`47273033191`) | Lỗi cấu hình biến môi trường & cô lập test trên Linux/PG16 đầu tiên
- **Run**: [`#1` (`47273033191`)](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47273033191) — `2026-12-04T05:19:37Z` (`12:19:37 ICT`), `push`, nhánh `ci/fin-06a-linux-postgres-gates`, SHA `951a8c3dde059993fac181708356dc16949b70e7`.
- **Phân loại**: `GENUINE_CI_ENV_AND_TEST_ISOLATION_DEFECT` (lần chạy CI baseline đầu tiên, **`4/5` jobs fail**).
- **Jobs & Steps lỗi**:
  - `PostgreSQL Integration (PG 16)` → `Run mandatory PostgreSQL migration, FK and auth concurrency tests`
  - `TEC Safe Verification & Self-Tests` → `Run TEC doctor and all-safe suite`
  - `Backend Linux (3.14)` → `Run full backend pytest suite with coverage`
  - `Backend Linux (3.12)` → `Run full backend pytest suite with coverage`
- **Nguyên nhân gốc**: Thiếu biến môi trường giả `R2_*` trong `test_movie_source_status.py` (ảnh hưởng BE 3.12, BE 3.14 và TEC) và lỗi cross-loop `asyncio.Queue` trong bài kiểm thử đồng thời trên PostgreSQL 16.
- **Biện pháp khắc phục**: Commit `47c4ebe5f383adc76dca20a2f6266cb32fb02ae5` (`2026-12-05 11:06 ICT` — *fix: harden auth concurrency, test isolation, migration validation, and CI gates*).
- **Xác minh sau khắc phục**: Run [`#2` (`47476838078`)](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47476838078) đạt `5/5` xanh và [`#3` (`47477365249`)](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47477365249) đạt `5/5` xanh.
- **Trạng thái hiện tại**: **`RESOLVED_VERIFIED`**.

### Cụm `C2` — Run `#6` (`47763887772`) | Lỗi cú pháp CLI `gitleaks dir` trong job mới `FIN-06B`
- **Run**: [`#6` (`47763887772`)](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47763887772) — `2026-12-07T06:27:26Z` (`13:27:26 ICT`), `push`, nhánh `quality/fin-06b-quality-security-gates`, SHA `87a4b33e8affca12cfae75da0561bed410724342`.
- **Phân loại**: `GENUINE_WORKFLOW_CLI_BUG` (`1/6` job fail).
- **Job & Step lỗi**: `Quality & Security Gates (FIN-06B)` → Step 11 `[Blocking] Git history & working-tree secret scan (gitleaks)`.
- **Nguyên nhân gốc**: Truyền nhiều thư mục trong cùng một lệnh `gitleaks dir` không tương thích cú pháp CLI của phiên bản `gitleaks` trên runner Linux.
- **Biện pháp khắc phục**: Commit `8300719241f304509e8150fabd3599be4537080d` (`2026-12-07 13:30 ICT` — *ci: scan each source directory separately in gitleaks dir gate*).
- **Xác minh sau khắc phục**: Step 11 `gitleaks` đạt `success` ngay từ Run `#7` (`47764289938`); toàn bộ `6/6` jobs xanh ở Run [`#10` (`48022331843`)](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/48022331843).
- **Trạng thái hiện tại**: **`RESOLVED_VERIFIED`**.

### Cụm `C3` — Runs `#7`, `#8`, `#9` | Cổng bảo mật `pip-audit` chặn trung thực chờ quyết định `PyJWT`
- **Runs**:
  - [`#7` (`47764289938`)](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47764289938) — `2026-12-07T06:30:27Z`, `push`, SHA `8300719241f304509e8150fabd3599be4537080d` (primary).
  - [`#8` (`47764984833`)](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47764984833) — `2026-12-07T06:35:35Z`, `push`, SHA `bb69d3cc6ce34bcc36463eade9466d2133fa1e12` (docs commit đẩy khi đang chờ phê duyệt Owner).
  - [`#9` (`47764993985`)](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47764993985) — `2026-12-07T06:35:39Z`, `pull_request` (PR #4), SHA `bb69d3cc6ce34bcc36463eade9466d2133fa1e12` (**trùng SHA với `#8`**).
- **Phân loại**: `INTENTIONAL_BLOCKING_SECURITY_GATE` (`1/6` job fail; `5/6` jobs khác xanh).
- **Job & Step lỗi**: `Quality & Security Gates (FIN-06B)` → Step 12 `[Blocking Pending Owner Decision] Python dependency audit (pip-audit)`.
- **Nguyên nhân gốc**: Sau khi gỡ bỏ allowlist chưa được phê duyệt để đảm bảo trung thực bảo mật, `pip-audit` chặn đúng `3` lỗ hổng bảo mật trên `2` gói phụ thuộc `python-jose==3.5.0` / `ecdsa` trong khi chờ quyết định chính thức của Owner (`AUTH-FIN06BR2-JWT-20261207`).
- **Biện pháp khắc phục**: Commit `1adb825f42822a86373255b074ab204f06f5f4d3` (`2026-12-08 15:43 ICT` — *fix(security): migrate JWT handling to PyJWT and remove vulnerable dependencies*).
- **Xác minh sau khắc phục**: Run [`#10` (`48022331843`)](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/48022331843) (`push`) và [`#11` (`48022339149`)](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/48022339149) (`pull_request`) đều đạt **`6/6` xanh** với `0` lỗ hổng `pip-audit`.
- **Trạng thái hiện tại**: **`RESOLVED_VERIFIED`**.

### Cụm `C4` — Runs `#21`, `#22`, `#23` | Hồi quy PG16 (phụ đề/bootstrap head) + dương tính giả `gitleaks` trên mã Alembic (khuếch đại 3×)
- **Runs** (cùng commit `53608899312f1008c89d5312dd44d7a2e8e717a1` — *feat: add subtitles and age rating support*):
  - [`#21` (`49453287992`)](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/49453287992) — `2026-12-15T03:13:51Z`, `push` (primary).
  - [`#22` (`49453295085`)](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/49453295085) — `2026-12-15T03:13:54Z`, `pull_request` (PR #5, **trùng SHA với `#21`**).
  - [`#23` (`49453298423`)](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/49453298423) — `2026-12-15T03:13:56Z`, `pull_request` (PR #4, **trùng SHA với `#21`**).
- **Phân loại**: `DUAL_GENUINE_PG16_REGRESSION_AND_GITLEAKS_FP` (`2/6` jobs fail; `4/6` jobs khác xanh).
- **Jobs & Steps lỗi**:
  - `PostgreSQL Integration (PG 16)` → Step 9 `Run mandatory PostgreSQL migration, FK and auth concurrency tests`
  - `Quality & Security Gates (FIN-06B)` → Step 11 `[Blocking] Git history & working-tree secret scan (gitleaks)`
- **Nguyên nhân gốc**: (a) Thay đổi tính năng phụ đề & phân loại độ tuổi gây lỗi đối chiếu Alembic bootstrap head / tính đồng thời của subtitle track trên PG16; (b) `gitleaks` nhận diện nhầm `2` mã hex Alembic revision ID mới là khóa bí mật.
- **Biện pháp khắc phục**:
  - PG16: `c6a2d33e9969021a8a6e0607988f31cf8722436b` & `b3efe09ed8f1adfea98ea7468ec65f5016e55797` (`2026-12-15 10:38 ICT`).
  - `gitleaks` FP: `a35d57056728134178bde8399fd3a2dce1fe20d0` (`2026-12-15 11:06 ICT`).
- **Xác minh sau khắc phục**: PG16 xanh ngay ở `#24..#26`; toàn bộ `6/6` xanh ở `#27` (`49460377080`), `#28` (`49460383115`), `#29` (`49460386600`).
- **Trạng thái hiện tại**: **`RESOLVED_VERIFIED`**.

### Cụm `C5` — Runs `#24`, `#25`, `#26` | Dương tính giả `gitleaks` tồn dư (khuếch đại 3×)
- **Runs** (cùng commit `b3efe09ed8f1adfea98ea7468ec65f5016e55797` — *test(db): reconcile bootstrap head and add subtitle concurrency regression*):
  - [`#24` (`49456589181`)](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/49456589181) — `2026-12-15T03:38:16Z`, `push` (primary).
  - [`#25` (`49456594152`)](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/49456594152) — `2026-12-15T03:38:18Z`, `pull_request` (PR #5, **trùng SHA với `#24`**).
  - [`#26` (`49456596619`)](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/49456596619) — `2026-12-15T03:38:19Z`, `pull_request` (PR #4, **trùng SHA với `#24`**).
- **Phân loại**: `RESIDUAL_SCANNER_FALSE_POSITIVE` (`1/6` job fail; **`PG 16` đã chuyển xanh**, `5/6` jobs xanh).
- **Job & Step lỗi**: `Quality & Security Gates (FIN-06B)` → Step 11 `[Blocking] Git history & working-tree secret scan (gitleaks)`.
- **Nguyên nhân gốc**: `2` mã hex Alembic revision ID đã xác minh là không phải secret nhưng vẫn kích hoạt cảnh báo `gitleaks` do chưa thêm ngoại lệ hẹp.
- **Biện pháp khắc phục**: Commit `a35d57056728134178bde8399fd3a2dce1fe20d0` (`2026-12-15 11:06 ICT` — *fix(ci): allow two verified historical Alembic revision false positives*).
- **Xác minh sau khắc phục**: Runs [`#27` (`49460377080`)](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/49460377080), [`#28` (`49460383115`)](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/49460383115), [`#29` (`49460386600`)](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/49460386600) đạt `6/6` xanh; sau đó toàn bộ các runs `#30..#40` đều `6/6` xanh.
- **Trạng thái hiện tại**: **`RESOLVED_VERIFIED`**.

---

## 4. Ý Nghĩa Học Thuật & Tuân Thủ Ràng Buộc

1. **Tỷ lệ `71.79%` phản ánh trung thực kỷ luật CI thực tế**, không phải lỗi bỏ sót hay thất bại sản phẩm mở:
   - `3/11` runs (`#7–#9`) là **cổng bảo mật chặn có chủ đích** nhằm buộc xử lý lỗ hổng `python-jose`/`ecdsa` trước khi merge.
   - `5/11` runs (`#9, #22, #23, #25, #26`) là **trigger `pull_request` trùng lặp** trên cùng SHA lỗi.
   - `3/11` runs (`#24–#26`) là **dương tính giả scanner** (`gitleaks` trên mã Alembic) sau khi PG16 đã được sửa.
   - Tất cả `11/11` runs đều được giải quyết triệt để và xác minh bằng chuỗi xanh liên tiếp `#27..#39` (`13` runs trong baseline `HS07`) và `#27..#40` (`14` runs khi tính thêm Run `#40` ngày `2026-12-19`).
2. **Không rerun workflow để "làm đẹp" lịch sử**: Lịch sử GitHub Actions được giữ nguyên bản 100%.
3. **Không mở lại `HS07`**: Hồ sơ `MovSug_HS07_CICD_DEPLOYMENT_EVIDENCE_FINAL.zip` được bảo toàn nguyên từng byte.
4. **Danh mục máy đọc được đi kèm**: [`CI_FAILED_RUNS_REGISTER.csv`](./CI_FAILED_RUNS_REGISTER.csv) và [`CI_FINAL_BASELINE_SUMMARY.md`](./CI_FINAL_BASELINE_SUMMARY.md).
