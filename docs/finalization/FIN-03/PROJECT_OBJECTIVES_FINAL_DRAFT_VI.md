# MỤC TIÊU ĐỀ TÀI KHÓA LUẬN TỐT NGHIỆP (DỰ THẢO CHUẨN HÓA FIN-03)

- **Mã tài liệu**: `FIN03-DOC-24` *(Sẵn sàng đối chiếu mẫu `.docx` `SRC-04` khi có tệp trong `.local/graduation-inputs/`)*
- **Tên đề tài**: Xây dựng website gợi ý phim (**MovSug – Movie Recommendation System**)
- **Nhóm thực hiện**: Ngô Đình Dũng (`24810080`) & Nguyễn Thanh Hoàng (`24810082`) — **GVHD**: TS. PHAN THỊ THỂ

---

## 1. Mục tiêu tổng quát

Thiết kế, hiện thực, kiểm chứng định lượng và triển khai vận hành hệ thống web xem và gợi ý phim song ngữ (Anh – Việt) **MovSug**, kết hợp:
1. Thuật toán gợi ý dựa trên nội dung **minh bạch và có khả năng giải thích bằng chứng cụ thể (`TF-IDF v1.1 + Cosine Similarity` kèm giải thích bám sát lịch sử tích cực)**;
2. Đường ống nạp, chuyển mã và phát trực tuyến video thích ứng **HLS** hỗ trợ cả nguồn cục bộ (`F09A`) và vùng lưu trữ đám mây Cloudflare R2 (`F09B` → chuyển mã HLS cục bộ → dọn tệp tạm an toàn);
3. Quy trình kỹ nghệ phần mềm chuẩn hóa gồm bảo mật xác thực, kiểm thử tự động đa tầng, triển khai CI/CD lên VPS thực tế (`https://tltn.laetus.io.vn`) và đánh giá thực nghiệm trên dữ liệu chuẩn cũng như người dùng thật.

---

## 2. Các mục tiêu cụ thể

### 2.1 Mục tiêu phân tích bài toán & nghiệp vụ (`TC1`)
- Khảo sát tối thiểu `3` bên liên quan thực tế (`người xem phim song ngữ`, `quản trị nội dung`, `người đánh giá kỹ thuật`) và phân tích so sánh tối thiểu `3` nền tảng tham chiếu để xác định khoảng trống giải quyết.
- Thiết lập và theo dõi `7` chỉ số nghiệp vụ định lượng (`KPI-01`–`KPI-07`) gắn trực tiếp với hiệu quả khám phá phim, độ tin cậy của giải thích và trải nghiệm phát video.

### 2.2 Mục tiêu kỹ thuật, kiến trúc & an toàn hệ thống (`TC2.1`–`TC2.6`)
- Chuẩn hóa khởi tạo cơ sở dữ liệu PostgreSQL sạch (`Option A` bảo toàn chuỗi migration Alembic) và kịch bản nạp dữ liệu mẫu (`seed.py`) không lỗi.
- Khắc phục triệt để các lỗ hổng xác thực (`suspect` lockout, tách `JWT purpose`, xác nhận đổi mật khẩu nguyên tử, `rate limit`), kiểm tra `404` toàn vẹn khóa ngoại và đồng bộ bản địa hóa EN/VI (`P0-01`–`P0-11`).
- Hoàn tất kiểm chứng vận hành thực tế cho **cả hai luồng video `F09A` (cục bộ) và `F09B` (Cloudflare R2 trực tiếp `P0-12`)**, đạt phát lại HLS đa chất lượng (`F10`) cùng kiểm thử `HlsPlayer.test.tsx`.
- Thiết lập đường ống CI/CD `>= 6` bước tự động kiểm thử, quét bảo mật/lỗ hổng và triển khai liên tục lên `https://tltn.laetus.io.vn` kèm `/api/v1/health` và quy trình rollback `<= 15 phút`.

### 2.3 Mục tiêu khoa học gợi ý & đánh giá người dùng thực (`TC2.7`, `TC6`)
- Bảo toàn bộ dữ liệu thực nghiệm tái lập được trên MovieLens `ml-latest-small` (`9,742` phim, `587` người dùng kiểm thử), bổ sung đường cơ sở `Popularity`, 5 kịch bản kiểm soát và phân tích sai số trung thực.
- Tổ chức nghiên cứu thực nghiệm đo lặp lại (`repeated-measures`) trên cùng **`15` người dùng mục tiêu thực tế** (đạt chuẩn `TC2.7 Mức 5 >= 10` người dùng thực ngoài bạn cùng lớp), thực hiện tối thiểu `1` chu trình cải tiến dựa trên phản hồi người dùng, đo tỷ lệ hoàn thành tác vụ (`>= 90%`), điểm khả dụng `SUS` (`>= 80.0` theo `TC2.7 Mức 5 & DEC-08`; Mức 4 `>= 68`) và độ hài lòng giải thích.

### 2.4 Mục tiêu quản trị dự án, đóng góp & sở hữu trí tuệ (`TC2.3`, `TC3`–`TC5`)
- Minh bạch hóa phân công công việc theo năng lực và khối lượng WBS (`WP-D01`–`D12`, `WP-H01`–`H10`), tách bạch lịch sử Git trước `ee6b7f7` với đóng góp xác thực giai đoạn hoàn thiện (`2026-12-30`).
- Duy trì nhật ký sử dụng AI có kiểm chứng (`>= 5` lỗi tự phát hiện), báo cáo tiến độ tuần đúng hạn (`W10`, `W12`, `W14`), hoàn thành phản biện (`12-21`), luận văn (`12-31`) và bảo vệ chính thức (`2027-01-21`).
