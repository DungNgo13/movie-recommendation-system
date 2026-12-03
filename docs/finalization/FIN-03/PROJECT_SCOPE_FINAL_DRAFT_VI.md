# PHẠM VI ĐỀ TÀI KHÓA LUẬN TỐT NGHIỆP (DỰ THẢO CHUẨN HÓA FIN-03)

- **Mã tài liệu**: `FIN03-DOC-25` *(Sẵn sàng đối chiếu mẫu `.docx` `SRC-05` khi có tệp trong `.local/graduation-inputs/`)*
- **Tên đề tài**: Xây dựng website gợi ý phim (**MovSug – Movie Recommendation System**)
- **Nhóm thực hiện**: Ngô Đình Dũng (`24810080`) & Nguyễn Thanh Hoàng (`24810082`) — **GVHD**: TS. PHAN THỊ THỂ
- **Cơ sở đóng băng phạm vi**: [`PRODUCT_SCOPE_FREEZE.md`](../FIN-02/PRODUCT_SCOPE_FREEZE.md) (`FIN-02 v1.1 OWNER_APPROVED`)
- **Trạng thái phê duyệt**: `PENDING` (`[CHỜ KÝ]` trước mốc `2026-12-12`)

---

## 1. Phạm vi TRONG ĐỀ TÀI (`In-Scope — Đóng băng thực hiện`)

| Nhóm phạm vi | Mô tả chi tiết thành phần được cam kết | Mức độ ưu tiên | Ghi chú kiểm chứng |
|---|---|---|---|
| **Khối người dùng & danh mục (`F01`–`F06`)** | Đăng ký/đăng nhập/bảo mật `DEC-05`, duyệt & tìm kiếm/lọc phim EN–VI, chi tiết phim, đánh giá 1–5 sao, yêu thích, lịch sử xem & tiếp tục phát | **`MUST`** | `test_auth`, `test_ratings` (mới), `test_favorites`, `test_watch_progress` (0 warning), i18n parity |
| **Quản trị & TMDB HITL (`F03`, `SUP-ADMIN-EXPLAIN`)** | CRUD phim & người dùng cho Admin; công cụ xem trước làm giàu TMDB theo cơ chế con người phê duyệt (`Human-in-the-Loop`) | **`MUST` (CRUD) / `SHOULD` (HITL)** | Đã kiểm chứng kết nối TMDB cơ bản; **không** mở rộng thu thập hàng loạt TMDB mới |
| **Hệ gợi ý & Giải thích (`F07`, `F08`)** | Thuật toán mặc định **`TF-IDF v1.1 + Cosine Similarity`**, cold-start trung thực, giải thích bám sát giao điểm tương tác tích cực EN/VI (`P0-11`). Mở rộng `MMR` và `Semantic Embeddings` giữ ở mức tùy chọn nghiên cứu | **`MUST` (`TF-IDF` + Giải thích) / `COULD` (`MMR`/`Semantic`)** | Thực nghiệm ngoại tuyến `ml-latest-small` + Popularity baseline + 5 kịch bản kiểm soát |
| **Luồng xử lý video kép (`F09A`, `F09B`, `F10`)** | **`F09A`**: Tải lên cục bộ → FFmpeg → HLS (`>= 2` video); **`F09B`**: Tải lên trực tiếp Cloudflare R2 (`presigned PUT` → `HeadObject` → `tmp_sources` → FFmpeg HLS cục bộ → dọn tệp tạm, `>= 2` video `P0-12`); **`F10`**: Trình phát `hls.js` đa chất lượng & ABR | **`MUST` (Cả `F09A`, `F09B`, `F10`)** | Chỉ dùng video mẫu hợp pháp (CC0 / tự quay / Public Domain); không phóng đại độ phân giải gốc |
| **Triển khai & Vận hành (`INFRA-CD`)** | Máy chủ VPS `https://tltn.laetus.io.vn` (Linux, Nginx HTTPS, PostgreSQL, FastAPI/Uvicorn, React), đường ống CI/CD `>= 6` bước, `GET /api/v1/health`, rollback `<= 15 phút` + dự phòng cục bộ | **`MUST` (`CI/CD + VPS`) / `COULD` (`Docker DEC-09`)** | Ghi nhận lưu ý `TC2.6 Mức 5` về Docker và trình GVHD xác nhận (`SUP-02`) |
| **Đánh giá thực nghiệm & Học thuật** | Khảo sát `>= 3` bên liên quan, so sánh `>= 3` đối thủ, thử nghiệm đo lặp lại cùng **`15` người dùng mục tiêu thực** (`TC2.7 Mức 5 >= 10` ngoài bạn cùng lớp, `SUS >= 80` theo Mức 5 & `DEC-08`) + `>= 1` vòng cải tiến, nhật ký AI, khóa luận & các báo cáo mốc `12-12`→`01-21` | **`MUST`** | Tuyệt đối không sử dụng dữ liệu giả hoặc chỉ thử nghiệm nội bộ bạn cùng lớp |

---

## 2. Phạm vi NGOÀI ĐỀ TÀI (`Out-of-Scope — Không triển khai`)

Để đảm bảo tiến độ thực chất trước các mốc `2026-12-21`, `2026-12-31` và `2027-01-21`, các hạng mục sau đây **chính thức loại khỏi phạm vi sản phẩm**:

1. **Không xây dựng lại kiến trúc gợi ý mới**: Không huấn luyện Collaborative Filtering sâu/Hybrid mới làm sai lệch kết quả đối chuẩn hiện tại.
2. **Không thu thập toàn bộ MovieLens `9,742` phim từ TMDB API thực**: Tránh vi phạm giới hạn API và giữ nguyên kết quả Phase 8D.6 (`36/40`) & Phase 8E phục vụ phân tích định tính.
3. **Không phát triển hệ thống CDN R2 phát trực tiếp sản lượng thương mại, DRM Widevine/FairPlay, thanh toán/thuê bao (SVOD), ứng dụng di động native, bình luận/chat thời gian thực, hay cụm Kubernetes đa nút**.
4. **Không chỉnh sửa hay viết lại lịch sử commit Git quá khứ** để tạo cân bằng đóng góp giả tạo (`G4`, `G9`).

---

## 3. Cơ chế kiểm soát thay đổi phạm vi (`G9`)

Mọi yêu cầu thêm chức năng ngoài danh mục mục (1) sau ngày **`2026-12-12`** chỉ được xem xét nếu phục vụ trực tiếp sửa lỗi `P0` hoặc vòng cải tiến UX từ phản hồi người dùng thật (`FIN-05`), và phải được cập nhật bằng văn bản trước khi hợp nhất mã nguồn.
