# BẢN CAM KẾT SẢN PHẨM CUỐI CÙNG VÀ CÁC CHỈ SỐ ĐÁNH GIÁ (DỰ THẢO CHUẨN HÓA FIN-03)

- **Mã tài liệu**: `FIN03-DOC-23` *(Bản nháp sẵn sàng chuyển vào biểu mẫu `.docx` chính thức khi tệp `SRC-03` được cung cấp tại `.local/graduation-inputs/`)*
- **Trạng thái nguồn gốc mẫu chính thức**: `BLOCKED_SOURCE_ACCESS` (Chờ đối chiếu trực tiếp mẫu `.docx`)
- **Trạng thái phê duyệt**: `PENDING` (`Chờ xác nhận của Chủ sở hữu, Giảng viên hướng dẫn & điều kiện G1 trước 2026-12-12`)

---

## CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM
**Độc lập – Tự do – Hạnh phúc**

### BẢN CAM KẾT MỤC TIÊU, PHẠM VI, SẢN PHẨM VÀ CHỈ SỐ ĐÁNH GIÁ KHÓA LUẬN TỐT NGHIỆP

**Kính gửi**: Khoa Công nghệ Thông tin – Trường Đại học Sư phạm Kỹ thuật TP.HCM (HCMUTE)  
**Giảng viên hướng dẫn**: TS. PHAN THỊ THỂ  

**Nhóm sinh viên thực hiện**:
1. **Ngô Đình Dũng** — MSSV: `24810080`
2. **Nguyễn Thanh Hoàng** — MSSV: `24810082`

**Tên đề tài**: Xây dựng website gợi ý phim  
**Tên sản phẩm**: MovSug – Movie Recommendation System  
**Kho lưu trữ mã nguồn**: `https://github.com/DungNgo13/movie-recommendation-system` *(mốc đối chiếu cơ sở: `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0`)*  
**Môi trường triển khai mục tiêu**: `https://tltn.laetus.io.vn` *(VPS Linux, Nginx, HTTPS, PostgreSQL, FastAPI, React, CI/CD tự động + phương án dự phòng cục bộ)*

---

## 1. Cam kết phạm vi sản phẩm đóng băng (`FIN-02 v1.1`)

Nhóm cam kết hoàn thiện, kiểm thử và bảo vệ đầy đủ **10 nhóm chức năng cốt lõi (`MUST`)** cùng hạ tầng vận hành sau đây:

1. **Xác thực, phân quyền & bảo mật tài khoản (`F01`)**: Đăng ký, đăng nhập, quên/đặt lại mật khẩu, phân quyền `Guest / User / Admin`, khóa và khôi phục tài khoản nghi vấn (`suspect`), tách bạch mục đích token (`JWT purpose`), xác nhận đổi mật khẩu dùng một lần nguyên tử (`atomic`), giới hạn tần suất truy cập (`rate limiting`).
2. **Khám phá, tìm kiếm & lọc phim song ngữ Anh–Việt (`F02`)**: Danh mục phim có phân trang, tìm kiếm, lọc theo thể loại/năm, trang chi tiết phim, kịch bản khởi tạo cơ sở dữ liệu sạch (`Option A` + `seed.py` đúng lược đồ).
3. **Quản trị phim & làm giàu dữ liệu có kiểm soát (`F03`, `SUP-ADMIN-EXPLAIN`)**: CRUD phim/người dùng cho Admin và xem trước làm giàu siêu dữ liệu từ TMDB theo cơ chế con người phê duyệt (**Human-in-the-Loop**). *(Không chạy thu thập hàng loạt TMDB mới trong giai đoạn hoàn thiện).*
4. **Đánh giá sao (`F04`), Danh sách yêu thích (`F05`) & Lịch sử xem / Xem tiếp (`F06`)**: Lưu trữ bền vững, kiểm tra tồn tại phim trả về HTTP `404` chuẩn xác, đồng bộ giao diện EN/VI đầy đủ (`không trùng khóa localization`).
5. **Gợi ý phim cá nhân hóa & Giải thích dựa trên bằng chứng (`F07`, `F08`)**: Sử dụng **`TF-IDF v1.1 + Cosine Similarity`** làm thuật toán mặc định (thang điểm số nguyên `1`–`5` sao theo quy tắc **`R2`**: đánh giá `1` hoặc `2` sao loại trừ trọng số tích cực cho cùng bộ phim), kết hợp giải thích **bắt buộc bám sát dữ liệu tương tác tích cực thực tế (`3–5` sao / yêu thích / đã xem)** bằng cả tiếng Anh và tiếng Việt.
6. **Xử lý video song song theo hai luồng bắt buộc (`F09A` & `F09B`)**:
   - **`F09A` (Tải lên cục bộ → FFmpeg → HLS)**: Xử lý tối thiểu `>= 2` video mẫu có bản quyền/CC0 hợp lệ, tạo danh sách phát đa độ phân giải không phóng đại vượt độ phân giải gốc.
   - **`F09B` (Tải lên trực tiếp Cloudflare R2 → `HeadObject` → Trình phân giải → FFmpeg HLS cục bộ → Dọn tệp tạm)**: Chứng minh vận hành thực tế (`live verification P0-12`) tối thiểu `>= 2` video hợp lệ cùng các kiểm thử âm tính và dọn sạch thư mục tạm `tmp_sources`.
7. **Trình phát HLS đa chất lượng (`F10`)**: Phát mượt trên trình duyệt máy tính và di động, hỗ trợ chọn độ phân giải thủ công, `Auto ABR`, khôi phục lỗi và phát tiếp tại mốc thời gian đã lưu (`F06`).
8. **Triển khai VPS & CI/CD tự động (`INFRA-CD`)**: Quy trình CI/CD tối thiểu `>= 6` bước triển khai lên `https://tltn.laetus.io.vn`, kèm endpoint `GET /api/v1/health`, quy trình khôi phục phiên bản (`rollback <= 15 phút`) và tài liệu vận hành dự phòng cục bộ. *(Lưu ý minh bạch theo `DEC-09`: Docker mang tính tùy chọn; nhóm xin xác nhận `SUP-02` của GVHD đối với tiêu chí `TC2.6 Mức 5`).*

---

## 2. Cam kết các chỉ số kiểm chứng (`M01`–`M14`)

Nhóm cam kết sử dụng bộ **14 chỉ số chuẩn hóa** (truy xuất đầy đủ trong [`METRIC_REGISTRY.md`](./METRIC_REGISTRY.md)), phân biệt rạch ròi ngưỡng chấp nhận tối thiểu (`FIN03_ACCEPTANCE`) và mục tiêu kỳ vọng (`TARGET`), tuyệt đối không ngụy tạo dữ liệu:

- **Chất lượng chức năng & lỗi tồn đọng (`M01`, `M09`)**: `100%` tiêu chí `MUST` (`20/20`) đạt chuẩn; **`0` lỗi `P0` mở (`P0-01`..`P0-12`)** trước mốc phản biện/nộp bài.
- **Đường ống video thực tế (`M06`)**: `>= 2/2` mẫu `F09A` + `>= 2/2` mẫu `F09B` (R2 thực) + `4/4` phát lại `F10` đạt chuẩn + `HlsPlayer.test.tsx`.
- **Kiểm thử & Bao phủ mã nguồn (`M07`)**: Duy trì tỷ lệ pass tự động **`100%`**, bao phủ lệnh Backend cốt lõi **`>= 80%`** (`>= 75%` từng module chính), Frontend **`>= 65%`**, tỷ lệ tự động hóa ca kiểm thử chính thức **`>= 70%`**.
- **Nghiên cứu thuật toán gợi ý (`M03`, `M04`, `M05`)**: Giữ nguyên đối chuẩn tái lập được trên MovieLens `ml-latest-small` (`TF-IDF v1.1 NDCG@10 = 0.007153`, `ILD@10 = 0.571865`), bổ sung đối chuẩn `Popularity`, 5 kịch bản kiểm soát và `100%` giải thích bám sát dữ liệu (`M05`).
- **Hiệu năng HTTP thực tế (`M10`)**: Đo tách biệt nóng/lạnh trên VPS (không đánh đồng với `39.66ms` ngoại tuyến): **Ngưỡng chấp nhận đề xuất**: Catalog API `p95 <= 2.000ms`, RecSys API `p95 <= 3.000ms`, tỷ lệ thành công `>= 99%`; **Mục tiêu đề xuất**: Catalog/RecSys `p95 <= 1.000ms`; **Vượt chuẩn (`stretch`, không bắt buộc chặn)**: `<= 300ms / 500ms`. Với mẫu khởi động lạnh nhỏ (`N=5`), báo cáo từng giá trị đo, trung vị và giá trị lớn nhất.
- **Bảo mật, chất lượng tĩnh & CI/CD (`M11`, `M12`)**: `0` lỗi ESLint/TypeScript/`ruff`, quét khóa bí mật (`0` rò rỉ), kiểm thử hồi quy bảo mật `100%`, `>= 3` lần triển khai hợp lệ qua CI/CD lên `tltn.laetus.io.vn`.
- **Thử nghiệm người dùng thực (`M08`)**: Thiết kế đo lặp lại (`repeated-measures`) trên cùng **`15` người dùng mục tiêu thực** (đạt mức chuẩn `TC2.7 Mức 5 >= 10` người dùng thực ngoài bạn cùng lớp), hoàn thành tác vụ **`>= 90%`**, điểm **`SUS >= 80.0`** (`TC2.7 Mức 5 & DEC-08`; Mức 4 `>= 68`, Mức 3 `>= 55`), kèm **`>= 1` vòng cải tiến** có phân tích ghép cặp trước/sau.
- **Đóng góp thành viên & Minh bạch AI (`M02`, `M13`, `M14`)**: Ghi nhận phân công đề xuất phần việc còn lại (**`PROPOSED_REMAINING_WORK_ALLOCATION`**: `WP-D01..12 = 55`, `WP-H01..10 = 45`), tỷ lệ đóng góp chính thức nộp ngày `2026-12-30` tính hoàn toàn từ khối lượng thực tế đã nghiệm thu (tách bạch lịch sử trước đó); nhật ký AI `>= 10` mục kèm `>= 5` lỗi tự phát hiện; nộp đúng 8 mốc từ `2026-12-12` đến `2027-01-21`.

---

## 3. Xác nhận cam kết *(Chờ ký xác nhận chính thức)*

| Vai trò | Họ và tên / MSSV | Trạng thái | Ngày ký | Chữ ký |
|---|---|---|---|---|
| **Sinh viên 1** | Ngô Đình Dũng (`24810080`) | `PENDING` | `____/__/__` | `[CHỜ KÝ]` |
| **Sinh viên 2** | Nguyễn Thanh Hoàng (`24810082`) | `PENDING` | `____/__/__` | `[CHỜ KÝ]` |
| **Giảng viên hướng dẫn** | TS. PHAN THỊ THỂ *(bao gồm xác nhận G1 & SUP-02)* | `PENDING` | `____/__/__` | `[CHỜ KÝ]` |
