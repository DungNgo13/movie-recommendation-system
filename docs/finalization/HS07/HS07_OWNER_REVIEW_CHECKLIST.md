# HS07 — Danh Sách Kiểm Tra & Phê Duyệt Của Project Owner

- **Trạng thái hiện tại**: **`HS07_STATUS = READY_FOR_OWNER_REVIEW`**
- **Quy tắc đóng**: Không chuyển sang `CLOSED` cho tới khi Project Owner (Ngô Đình Dũng) rà soát và ký/xác nhận hoàn tất danh sách dưới đây.

---

## 1. Kiểm Tra Bắt Buộc Trước Khi Phê Duyệt Đóng & Nộp Portal (`25/12/2026, 22:35`)

- [ ] **1. Xác nhận phạm vi & tính chính xác CI/CD**:
  - [ ] Đồng ý phân loại `.github/workflows/ci.yml` là **`CI_ONLY_WORKFLOW`** (`6` job song song, `0` bước CD).
  - [ ] Đồng ý số liệu lịch sử CI đối chiếu trực tiếp từ GitHub API: **`28/39 = 71.79%`** (`11` failures thật được giữ nguyên, không ẩn).
  - [ ] Đồng ý số lần triển khai: **`0` auto-deploy**, **`3` manual server deploys có log xác minh** (`9e752da`, `035a23b`, `ef5a493`), loại trừ hoàn toàn `45 + 53` kịch bản mock/dry-run.
- [ ] **2. Xác nhận danh tính môi trường Production**:
  - [ ] Xác nhận Production `https://tltn.laetus.io.vn` đang chạy SHA `ef5a4930712f03ccb2eec3d50a789d464e522554` (khớp `/assets/index-Dc2_WCm4.js`), khác với `origin/main` `21e56522` (PR #8 docs-only).
  - [ ] Xác nhận DB revision `e4b8c3f1a907` từ log Cutover (nếu GVHD yêu cầu truy vấn sống, Owner tự chạy read-only `alembic current` trên VPS và bổ sung ảnh chụp riêng).
- [ ] **3. Xác nhận mức đánh giá Rubric `TC2.6` trung thực**:
  - [ ] Chấp nhận không tuyên bố Level 4/5 khi thiếu CD tự động, Staging, `≥ 80%/90%` build success rate, `/api/v1/health`, monitoring/alert, centralized logging và Docker packaging.
- [ ] **4. Kiểm tra an toàn thông tin (Sanitization)**:
  - [ ] Đã rà soát toàn bộ ZIP `MovSug_HS07_CICD_DEPLOYMENT_EVIDENCE.zip`: không chứa mật khẩu, JWT secret, R2 key, SMTP password, token TMDB, IP nội bộ/proxy, cổng SSH, OS username hay file `.dump` dữ liệu thật.
- [ ] **5. Kiểm tra toàn vẹn gói nộp**:
  - [ ] Dung lượng `MovSug_HS07_CICD_DEPLOYMENT_EVIDENCE.zip` **< 5 MB** (`strictly below 5 MB`).
  - [ ] Xác thực `SHA256SUMS.txt` khớp `100%` và mở kiểm tra ZIP thành công.
  - [ ] Đảm bảo `M05_PRODUCTION_EVIDENCE_FINAL.zip` và mã nguồn ứng dụng không bị chỉnh sửa.

---

## 2. Hành Động Tùy Chọn Trước Ngày Nộp (Khuyến Nghị Nhưng Không Chặn)

- [ ] **Xin xác nhận GVHD `SUP-02` (`DEC-09`)**: Xin email/tin nhắn xác nhận từ `TS. PHAN THỊ THỂ` chấp nhận kiến trúc triển khai VPS thật (`Ubuntu + systemd + Nginx + PG16 + Cloudflare/R2`) không dùng Docker cho tiêu chí `TC2.6`.
- [ ] **Tự chụp 1–2 ảnh màn hình GitHub Actions thật**: Chụp giao diện Run [`49982582838`](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/49982582838) hiển thị `6/6` job xanh (và danh sách Actions runs nếu cần) để đính kèm bổ sung trực quan trên portal nếu giảng viên thích xem ảnh chụp. *(Không ảnh hưởng dung lượng `< 5 MB` nếu ảnh nén gọn.)*
- [ ] **Đối chiếu thêm tệp `SRC-01` gốc** (`Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`) ngoài workspace để chắc chắn không có yêu cầu phụ nào khác ngoài bảng đã kiểm toán.
- [ ] **Quyết định Git commit cho `docs/finalization/HS07/`**: Hiện các tệp mới trong `docs/finalization/HS07/` đang ở trạng thái **untracked** cục bộ để tuân thủ lệnh không commit/push khi chưa có phép riêng. Nếu Owner muốn lưu vào nhánh tài liệu trên GitHub thì thực hiện riêng sau khi duyệt.

---

## 3. Khối Phê Duyệt Của Project Owner

- **Người phê duyệt**: Ngô Đình Dũng (Project Owner)
- **Quyết định**: `[ ] APPROVED (chuyển HS07_STATUS = CLOSED)` | `[ ] REVISE (ghi chú sửa đổi bên dưới)`
- **Thời điểm (`UTC+7`)**: `____-__-__ __:__ +07:00`
- **Ghi chú / Hạn chế chấp nhận**: ________________________________________________
