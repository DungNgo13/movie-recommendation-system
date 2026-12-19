# HS07 — Danh Sách Kiểm Tra & Phê Duyệt Của Project Owner

- **Trạng thái hiện tại**: **`HS07_STATUS = READY_FOR_FINAL_OWNER_APPROVAL`**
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
- [ ] **3. Xác nhận mức đối chiếu Rubric `TC2.6` trung thực**:
  - [ ] Đồng ý báo cáo **`TC2_6_ALIGNMENT = PARTIAL_LEVEL_3_ALIGNMENT`** (không gán điểm số chính thức, không tuyên bố Level 4/5) và `G6 = NOT_TRIGGERED_AS_OF_2026-12-19`.
  - [ ] Chấp nhận trạng thái nguồn `RUBRIC_SOURCE_VERIFICATION = OWNER_REPORTED_SECONDARY_SOURCE` (tệp DOCX gốc chưa có trong workspace cục bộ).
- [ ] **4. Kiểm tra an toàn thông tin (Sanitization)**:
  - [ ] Đã rà soát toàn bộ ZIP `MovSug_HS07_CICD_DEPLOYMENT_EVIDENCE_FINAL.zip`: không chứa mật khẩu, JWT secret, R2 key, SMTP password, token TMDB, IP nội bộ/proxy, cổng SSH, OS username hay file `.dump` dữ liệu thật.
- [ ] **5. Kiểm tra toàn vẹn gói nộp**:
  - [ ] Dung lượng `MovSug_HS07_CICD_DEPLOYMENT_EVIDENCE_FINAL.zip` **`< 5,000,000` bytes**.
  - [ ] Xác thực `SHA256SUMS.txt` và tệp `.sha256` đi kèm khớp `100%` và mở kiểm tra ZIP thành công.
  - [ ] Đảm bảo `M05_PRODUCTION_EVIDENCE_FINAL.zip`, các bản ZIP HS07 trước đó và mã nguồn ứng dụng không bị chỉnh sửa.

---

## 2. Hành Động Tùy Chọn Trước Ngày Nộp (Khuyến Nghị Nhưng Không Chặn)

- [ ] **Xin xác nhận GVHD `SUP-02` (`DEC-09`)**: **`PENDING_SUPERVISOR_CONFIRMATION`** — xin email/tin nhắn xác nhận từ `TS. PHAN THỊ THỂ` chấp nhận kiến trúc triển khai VPS thật (`Ubuntu + systemd + Nginx + PG16 + Cloudflare/R2`) không dùng Docker cho tiêu chí `TC2.6`.
- [x] **Ảnh chụp màn hình GitHub Actions thật (do Owner cung cấp `2026-12-19`)**: Đã lưu nguyên bản và đưa vào gói (`HS07_01_GITHUB_ACTIONS_HISTORY_p01..p06.png` và `HS07_02_CI_RUN_SUCCESS.png` — Run `#37` `49982582838` `6/6` xanh).
- [ ] **Lưu bản cục bộ `SRC-01` gốc** (`Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`) vào `.local/graduation-inputs/` nếu muốn agent đối chiếu lại trực tiếp byte/text gốc.
- [ ] **Quyết định Git commit cho `docs/finalization/HS07/`**: Hiện các tệp mới trong `docs/finalization/HS07/` đang ở trạng thái **untracked** cục bộ để tuân thủ lệnh không commit/push khi chưa có phép riêng. Nếu Owner muốn lưu vào nhánh tài liệu trên GitHub thì thực hiện riêng sau khi duyệt.

---

## 3. Khối Phê Duyệt Của Project Owner

- **Người phê duyệt**: Ngô Đình Dũng (Project Owner)
- **Quyết định**: `[ ] APPROVED (chuyển HS07_STATUS = CLOSED)` | `[ ] REVISE (ghi chú sửa đổi bên dưới)`
- **Thời điểm (`UTC+7`)**: `____-__-__ __:__ +07:00`
- **Ghi chú / Hạn chế chấp nhận**: ________________________________________________
