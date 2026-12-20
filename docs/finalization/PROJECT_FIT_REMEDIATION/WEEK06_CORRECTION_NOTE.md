# Ghi Chú Đính Chính Báo Cáo Tuần 6 (`WEEK06_CORRECTION_NOTE.md`)

- **Dự án**: MovSug / Laetus (`DungNgo13/movie-recommendation-system`)
- **Ngày lập ghi chú đính chính**: **`2026-12-20`** *(tài liệu hồi cứu minh bạch, **không backdate**)*
- **Nguồn kích hoạt**: Đánh giá Project-FIT AI cập nhật lúc `17:53` ngày `2026-12-20`
- **Người thực hiện**: Antigravity AI Coding Assistant (thực thi theo ủy quyền của Project Owner Ngô Đình Dũng — 24810080, ngày 2026-12-20)
- **Tệp báo cáo đã đính chính**: [`MovSug_Week06_Corrected_Report.docx`](./MovSug_Week06_Corrected_Report.docx)
- **Chỉ mục bằng chứng Tuần 6**: [`WEEK06_EVIDENCE_INDEX.md`](./WEEK06_EVIDENCE_INDEX.md)

---

## 1. Giới Hạn Nguồn Dữ Liệu Gốc (Công Bố Minh Bạch)

Qua rà soát toàn bộ workspace, `.local/`, lịch sử Git (`291` commits), và các thư mục người dùng cục bộ (`Desktop`, `Documents`, `Downloads`, `OneDrive`):

- **KHÔNG tìm thấy** tệp gốc `báo cáo tuần 5.docx` (`SRC-08`) hay `báo cáo tuần 6.docx` (`SRC-09`) đã nộp trên cổng Project-FIT (`MISSING_ORIGINAL_PORTAL_TEXT` / `MISSING_FROM_WORKSPACE`).
- Vì vậy, ghi chú này **không** thực hiện phép so sánh chuỗi nguyên văn từng dòng (`literal string diff`) với bài nộp trên web portal, mà **tái dựng chính xác ranh giới lịch sử từ bằng chứng sơ cấp bất biến** (Git commit timestamps, `docs/audit/`, và `HS04` AI usage logs).
- Owner cần xuất văn bản gốc W05 & W06 từ cổng Project-FIT để hoàn tất bước kiểm tra chênh lệch câu chữ trước khi gửi GVHD.

---

## 2. Ranh Giới Lịch Sử Đã Xác Minh: Tuần 5 vs Tuần 6

| Tiêu chí | **Tuần 5 (`W05` / `2026-W45`: `2026-11-02..11-08`)** | **Tuần 6 (`W06` / `2026-W46`: `2026-11-09..11-15`)** |
|---|---|---|
| Số Git commits | **`26`** (`f681cf23..eecc22f9`) | **`8`** (`f84b5ed4..7f027f8d`) |
| Số bản ghi AI (`HS04`) | **`18`** (phiên `5d9a7bec`, `9e45283e`, `c18ebd81`) | **`6`** (`HS04-029..HS04-034`, phiên `1b3605ba`, `6572a016`) |
| Nội dung thuộc về tuần | TEC coverage/ESLint/TS build & tóm tắt VI; **Phase 8A** (TMDB enrichment & admin staging); **Phase 8B** (semantic embeddings & 2×2 ablation); **Phase 8C** (6-cell eval); **Phase 8D** chuẩn bị/dry-run/ngân sách HTTP 74 attempts | **Phase 8D** live pilot `run_001` (`0/40` phim, `74/74` HTTP `WinError 10054` TLS); **Phase 8D.1** TLS circuit breaker & retry hardening (`28` tests TMDB mới, `548 BE / 51 TEC / 418 FE` pass, 5 docs RCA); **Phase 8D.2** chẩn đoán kết nối TLS; **Phase 8D.3** probe TLS Case D (`3.169.173.60`) |
| Nội dung **loại khỏi** bản đính chính W06 | Không áp dụng | **Loại bỏ hoàn toàn** mọi mô tả triển khai Phase 8A, 8B, 8C, TEC coverage/lint/build và chuẩn bị dry-run Phase 8D (nếu từng bị sao chép trùng trong bản nộp gốc W06) |

---

## 3. Đính Chính Về Quy Chiếu Tác Giả

- Toàn bộ `8/8` commits (`f84b5ed4..7f027f8d`) và `6/6` bản ghi AI (`HS04-029..HS04-034`) trong Tuần 6 đều thuộc **Ngô Đình Dũng (`24810080`)**.
- **Không** có commit Git hay bản ghi AI cục bộ của **Nguyễn Thanh Hoàng (`24810082`)** trong Tuần 6. Bản đính chính **không** tự gán bất kỳ hạng mục kỹ thuật nào của Tuần 6 cho Hoàng; nếu Hoàng có hoạt động ngoài Git trong tuần 6 (họp, chuẩn bị tài liệu), Hoàng cần cung cấp minh chứng gốc và ký xác nhận riêng.

---

## 4. Hành Động Khắc Phục Đề Xuất Cho Owner Trên Cổng Project-FIT

1. Xuất/chụp lại văn bản gốc W05 và W06 hiện lưu trên Project-FIT để kiểm tra chính xác đoạn nội dung bị trùng lặp hoặc quy chiếu nhầm.
2. Tải lên [`MovSug_Week06_Corrected_Report.docx`](./MovSug_Week06_Corrected_Report.docx) kèm theo ghi chú đính chính này (không xóa dấu vết lịch sử, không lùi ngày nộp).
3. Thông báo minh bạch cho GVHD (**TS. Phan Thị Thể**) về lý do đính chính Tuần 6.
4. Giữ nguyên trạng thái trung thực: không tự sửa trạng thái phê duyệt trên portal.
