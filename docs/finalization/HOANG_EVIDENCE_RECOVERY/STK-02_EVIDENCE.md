# Bằng Chứng Bên Liên Quan — STK-02 (`STK-02_EVIDENCE.md`)

- **Mã định danh chính thức**: **`STK-02`** *(theo `docs/finalization/FIN-03/BUSINESS_KPI_REGISTRY.md` — `FIN03-DOC-09`)*
- **Vai trò đối tượng**: Independent Content Curator / Media Club Admin (người quản lý thư viện video / câu lạc bộ phim quy mô nhỏ)
- **Trạng thái phỏng vấn thực tế**: **`MISSING_REAL_STAKEHOLDER_INTERVIEW`** *(KHÔNG bịa đặt cuộc phỏng vấn, trích dẫn hay chữ ký nào)*
- **Liên kết yêu cầu / KPI**: `F03 (TMDB HITL), F09A (Local upload), F09B (R2 direct upload), F11 (WebVTT), cleanup; KPI-06`

## 1. Bằng chứng tài liệu & yêu cầu đã khôi phục từ repository

Đã khôi phục yêu cầu nghiệp vụ & bằng chứng kỹ thuật thực tế: `FIN-04D1` (local upload + FFmpeg), `FIN-04D2-R1` (R2 presigned PUT + HeadObject + cleanup 0 orphan), `FIN-04G` (quản lý phụ đề WebVTT & PG16/PG18), `Phase 8D/8E` (TMDB HITL). **0 biên bản phỏng vấn curator độc lập được tìm thấy trong workspace.**

## 2. Hồ sơ còn thiếu chính xác

- **Biên bản tham vấn thực tế có ngày giờ từ một người quản trị nội dung/CLB phim độc lập về quy trình tải video, kiểm duyệt TMDB trước khi xuất bản và dọn dẹp video lỗi.**
- Tuyệt đối không dùng nhận xét của AI hoặc thành viên trong nhóm để thay thế bằng chứng tham vấn stakeholder thực tế.
- Nếu thực hiện phỏng vấn thật trước khi nộp khóa luận (`31/12/2026`), lưu biên bản ẩn danh + ngày giờ + danh sách yêu cầu rút ra tại thư mục này và cập nhật `STAKEHOLDER_REQUIREMENT_TRACEABILITY.csv`.
