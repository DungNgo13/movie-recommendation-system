# Tóm Tắt Đường Cơ Sở CI Cuối Cùng (`CI_FINAL_BASELINE_SUMMARY.md`)

- **Ngày đối chiếu (chỉ đọc)**: `2026-12-20`
- **Người thực hiện**: Antigravity AI Coding Assistant, executed under Project Owner Ngô Đình Dũng (24810080) authorization on 2026-12-20
- **Trạng thái `HS07`**: Bảo toàn nguyên trạng (không mở lại, không đóng gói lại)
- **Thao tác rerun workflow**: **`0`** (giữ nguyên toàn bộ lịch sử thực tế)

---

## 1. Bảng So Sánh Đường Cơ Sở `HS07` / Project-FIT vs Kiểm Tra API Chỉ Đọc (`2026-12-20`)

| Hạng mục | Baseline đóng băng (`HS07` / Project-FIT, `18/12/2026`) | Quan sát chỉ đọc trực tiếp (`20/12/2026`) | Trạng thái |
|---|---:|---:|---|
| Tổng số CI runs | **`39`** | **`40`** | Đã đối chiếu Run `#40` |
| Runs thành công (`success`) | **`28`** | **`29`** | `+1` (`#40` docs PR) |
| Runs thất bại (`failure`) | **`11`** | **`11`** | `0` thất bại mới |
| Runs hủy / timeout (`cancelled`/`timed_out`) | **`0`** | **`0`** | Xác nhận 100% genuine failure |
| Tỷ lệ thành công cấp Run | **`71.79%`** (`28/39`) | **`72.50%`** (`29/40`) | Không sửa lại số liệu `HS07` |
| Tỷ lệ thành công cấp Job | **`92.58%`** (`212/229`) | **`92.77%`** (`218/235`) | `17` jobs lỗi đều đã khắc phục |
| Nhánh `main` post-merge | **`4 / 4 = 100%`** | **`4 / 4 = 100%`** | Runs `#33, #35, #37, #39` |
| Chuỗi xanh liên tiếp hiện tại | `13` (`#27..#39`) | `14` (`#27..#40`) | Từ `2026-12-15` đến nay |
| Số lỗi CI lịch sử chưa khắc phục | **`0 / 11`** | **`0 / 11`** | `5/5` cụm = `RESOLVED_VERIFIED` |

---

## 2. Các Mốc Run Quan Trọng Được Xác Minh

| Run | Run ID | Nhánh / Sự kiện | Commit SHA | Kết quả | Ý nghĩa |
|---:|---:|---|---|---|---|
| `#33` | `49811146470` | `main` (`push`) | `9e752da28bc3` | `success` (`6/6`) | Merge PR #5 (release integration + PyJWT) |
| `#35` | `49957953238` | `main` (`push`) | `035a23ba8aaa` | `success` (`6/6`) | Merge PR #6 (UAT Hotfix #1) |
| **`#37`** | **`49982582838`** | **`main` (`push`)** | **`ef5a4930712f`** | **`success` (`6/6`)** | **SHA đang chạy trên Production (`https://tltn.laetus.io.vn`)** |
| `#39` | `50319081810` | `main` (`push`) | `21e56522b720` | `success` (`6/6`) | `origin/main` HEAD (PR #8 docs-only, chưa deploy lại) |
| `#40` | `50478495747` | `docs/thesis-mau4-mau5-guidelines-20261219` (`pull_request`) | `a290273a4dcd` | `success` (`6/6`) | Run phát sinh sau mốc đóng băng `HS07` (`2026-12-19 17:52 ICT`) |

---

## 3. Phân Bổ `11` Runs Thất Bại Theo Nguyên Nhân

- **`1` run (`#1`)**: Lỗi env/test isolation trong lần dựng CI Linux/PG16 đầu tiên (`47c4ebe5`).
- **`1` run (`#6`)**: Lỗi cú pháp CLI `gitleaks dir` trong job mới `FIN-06B` (`83007192`).
- **`3` runs (`#7, #8, #9`)**: Cổng `pip-audit` chặn có chủ đích chờ quyết định `PyJWT` (`1adb825f`; `#9` là duplicate PR #4 của `#8`).
- **`3` runs (`#21, #22, #23`)**: Hồi quy PG16 subtitle/bootstrap head + dương tính giả `gitleaks` Alembic revision (`c6a2d33e`/`b3efe09e`/`a35d5705`; `#22` & `#23` là duplicate PR #5/#4 của `#21`).
- **`3` runs (`#24, #25, #26`)**: Dương tính giả `gitleaks` Alembic revision còn lại sau khi PG16 đã xanh (`a35d5705`; `#25` & `#26` là duplicate PR #5/#4 của `#24`).

**Tổng cộng**: `1 + 1 + 3 + 3 + 3 = 11` runs (`100%` `RESOLVED_VERIFIED`, `0` lỗi mở).

---

## 4. Tệp Liên Quan

- Danh sách chi tiết 11 runs lỗi: [`CI_FAILED_RUNS_REGISTER.csv`](./CI_FAILED_RUNS_REGISTER.csv)
- Báo cáo phân tích pháp y đầy đủ: [`CI_HISTORICAL_FAILURE_ANALYSIS.md`](./CI_HISTORICAL_FAILURE_ANALYSIS.md)
- Hồ sơ gốc đã đóng băng (không chỉnh sửa): [`docs/finalization/HS07/HS07_CI_RUN_HISTORY.csv`](../HS07/HS07_CI_RUN_HISTORY.csv)
