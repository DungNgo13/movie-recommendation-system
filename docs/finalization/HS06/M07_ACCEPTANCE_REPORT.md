# Báo Cáo Nghiệm Thu Chỉ Số M07 (M07 Acceptance Report)

- **Trạng thái nghiệm thu đề xuất**: **`M07_STATUS = READY_FOR_OWNER_REVIEW`** *(chưa đánh dấu `CLOSED` — chờ chữ ký phê duyệt của Project Owner)*
- **Phiên bản đánh giá**: Production Runtime SHA `ef5a4930712f03ccb2eec3d50a789d464e522554` (`HEAD = 8fb000b466b0de1773b2bcdcb09aff6c4dd4be14` — mã nguồn/test đồng nhất `100%`)
- **Ngày đánh giá**: `2026-12-19` (`UTC+7`)
- **Phạm vi phân biệt**: Báo cáo này chốt **chỉ số `M07` (kiểm thử tự động kỹ thuật)**. Khảo sát người dùng thật (`M08`), tài liệu nộp học thuật (`HS06`) và phê duyệt cuối cùng của GVHD được theo dõi **tách biệt**.

---

## 1. Bảng Đối Chiếu 4 Ngưỡng Cam Kết Chính Thức M07

| STT | Tiểu tiêu chí cam kết M07 | Ngưỡng chính thức | Kết quả đo lường xác thực (`2026-12-19`) | Đánh giá |
|---:|---|---:|---|---|
| **1** | Số tầng kiểm thử tự động | `>= 1` tầng | **5 tầng** có bằng chứng: (1) Unit (`pytest`/`Vitest`), (2) Integration/API & PostgreSQL 16 CI, (3) System/E2E Browser (`FIN-04D1`, `FIN-04D2-R1`, `FIN-04G-R2B`), (4) Automated Acceptance (`M05` `5/5`), (5) Non-Functional (`M10`, Load `1500/1500`, Security/SAST/SCA gates) | **PASS** |
| **2** | Tỷ lệ tự động hóa test case | `>= 20%` | **Chuẩn chặt (`FULLY_AUTOMATED` / tổng TC chuẩn)**: **`20 / 40 = 50.00%`** *(xem thêm các góc nhìn độ nhạy bên dưới)* | **PASS** |
| **3** | Độ phủ mã nguồn (`Code Coverage`) | `>= 30%` | **Backend** (statements): `79.24%` whole / `87.81%` runtime non-eval / `86.65%` core (`68.48%` br whole). **Frontend**: `71.63%` lines / `76.12%` core lines (`68.47%` stmts, `56.90%` br, `65.16%` fn). *(Không cộng trung bình BE/FE)* | **PASS** |
| **4** | Tỷ lệ test pass | `>= 80%` | **Thực thi hiện hành (`2026-12-19`)**: **`1,264 / 1,264 = 100.00%`** bài chạy kích hoạt (`712` BE + `501` FE + `51` TEC; `0` fail, `0` error; `22` BE skip do thiếu PG local). **PG16 CI**: `27/27` (`0` skip, Run `#30` raw log; `#37`/`#39` `6/6` job xanh). | **PASS** |

---

## 2. Công Thức, Chính Sách Mẫu Số & Tính Nhất Quán Số Học

### 2.1. Tỷ lệ tự động hóa Test Case (`Automated Test Case Ratio`)
$$\text{Automated Ratio} = \frac{\text{Verified Automated Test Cases}}{\text{Total In-Scope Test Cases}} \times 100\%$$

| Cách tính (tách bạch rõ, không gộp lẫn) | Tử số / Mẫu số | Tỷ lệ | Chính sách |
|---|---|---:|---|
| **Chuẩn chặt (Chính thức cho `M07` trên phạm vi workspace xác minh)** | `20` `FULLY_AUTOMATED` / `40` canonical TCs | **`50.00%`** | **Chỉ số chính** (`>= 20%` M07, đạt ngưỡng L4 `>= 50%`) |
| Bao gồm thêm `1` case tự động hóa một phần (`TC-F03-01-AUTO`) | `21` / `40` | `52.50%` | Tham khảo riêng (`AdminMoviesPage.tsx` `0%` UI) |
| Loại trừ `TC-INFRA-01-AUTO` (`NOT_IMPLEMENTED`) | Không tính vào tử số | — | Đã loại đúng quy chuẩn |
| Độ phủ theo tiêu chí chấp nhận (`AC-*`) | `20` / `22` strict (`21` / `22` incl. partial) | `90.91%` / `95.45%` | Không đánh đồng với TC ratio |
| **Kịch bản độ nhạy có điều kiện** *(nếu cộng thêm `32` case thủ công ngoài workspace của Hoàng — `SRC-14`, giả định `0` trùng lặp và `0` map tự động)* | `20` / `(40 + 32) = 20 / 72` | **`27.78%`** | *CHỈ để kiểm tra độ nhạy; vẫn vượt `>= 20%`* |

> **Tuyệt đối KHÔNG** dùng `1,264` hoặc `1,286` (số lượng test functions/parameterized nodes) làm tử số cho tỷ lệ tự động hóa test case.

### 2.2. Tỷ lệ Pass Kiểm Thử (`Test Pass Rate`) & Xử Lý Skip/Blocked/Unexecuted
$$\text{Active Test Pass Rate} = \frac{\text{Passed Executions}}{\text{Executed Test Cases (Passed + Failed + Errors)}} \times 100\%$$

- **Kết quả thực thi tự động ngoại tuyến (`2026-12-19`)**:
  - `Passed`: **`1,264`** (`712` BE + `501` FE + `51` TEC)
  - `Failed`: **`0`** | `Errors`: **`0`** | `XFAIL/XPASS`: **`0`**
  - `Skipped`: **`22`** *(toàn bộ là bài test yêu cầu PostgreSQL server thật trên Windows local; **tách khỏi mẫu số active**, và kiểm chứng qua job CI PG 16 bắt buộc `0 skipped`)*
  - **Active Pass Rate**: `1,264 / 1,264 = 100.00%`
  - **Raw Pass Rate (nếu giữ `22` local PG skips trong mẫu số)**: `1,264 / 1,286 = 98.29%` *(vẫn vượt rất xa ngưỡng `>= 80%`)*
- **Trạng thái `40` Test Case chuẩn trong `HS06_TEST_CASES.csv`** *(báo cáo tách bạch, không che giấu case chưa chạy)*:
  - `PASS`: `21` (`18` automated + `3` historical E2E `F09A`/`F09B`)
  - `PASS_WITH_LOCAL_PG_SKIP`: `2` (`TC-F01-03-AUTO`, `TC-F02-01-AUTO` — pass local phần SQLite + pass PG16 trên CI)
  - `PASS_PARTIAL`: `3` (`TC-F03-01-AUTO`, `TC-F06-01-MAN`, `TC-F10-01-MAN`)
  - `BLOCKED`: `1` (`TC-INFRA-01-AUTO` — `/api/v1/health` chưa triển khai)
  - `NOT_VERIFIED`: `11` *(chưa có log từng case `SRC-14` / tiền điều kiện VPS gốc; có xác nhận tổng hợp `12/12` UAT của Owner)*
  - `NOT_RUN`: `2` (`TC-F07-01-MAN`, `TC-F08-01-MAN` — thuộc khảo sát người dùng thật `M08`)
- **Cảnh báo không nhầm lẫn với tỷ lệ CI workflow run**: Tỷ lệ thành công lịch sử của `39` lượt GitHub Actions workflow runs là **`28 / 39 = 71.79%`** (đo độ ổn định lịch sử của pipeline CI trong `HS07`/`TC2.6`). **KHÔNG** được thay thế con số `71.79%` này cho tỷ lệ pass của test case (`100.00%` active / `98.29%` incl. local PG skips).

---

## 3. Hạn Chế Đã Ghi Nhận & Kết Luận

- **Hạn chế không chặn `M07`**:
  1. `SRC-14` (bộ log manual QA từng case của Hoàng) chưa có trong workspace → giữ nguyên trạng thái `MANUAL_INVENTORY_PARTIAL` ở góc độ học thuật.
  2. `TC-INFRA-01-AUTO` (`/api/v1/health`) trả HTTP `404` (`NOT_IMPLEMENTED`).
  3. `AdminMoviesPage.tsx` có `0%` automated UI test (`TC-F03-01-AUTO` đánh dấu `PARTIALLY_AUTOMATED`).
  4. Không tải được raw log GitHub Actions Run `#37`/`#39` do thiếu `GITHUB_TOKEN` (bù bằng thực thi lại cục bộ trên mã giống hệt từng byte với `ef5a4930`).
- **Kết luận cuối**: Cả **4/4** ngưỡng cam kết chính thức của `M07` đều **ĐẠT** bằng bằng chứng xác thực và minh bạch. Đề xuất: **`M07_STATUS = READY_FOR_OWNER_REVIEW`** *(không tự ý chuyển `CLOSED` khi chưa có phê duyệt của Project Owner)*.
