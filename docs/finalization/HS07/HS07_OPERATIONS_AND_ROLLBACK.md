# HS07 — Vận Hành, Sao Lưu, Khôi Phục, Rollback & Bảo Mật

Tài liệu này tổng hợp bằng chứng vận hành thực tế đã được xác minh cho Production `https://tltn.laetus.io.vn` (đồng thời tách bạch rõ các cơ chế đã có, đã diễn tập và chưa có).

---

## 1. Quy Trình Cutover Thủ Công Có Kiểm Soát (`2026-12-16` → `2026-12-17`)

Từ [`evidence/logs/deployment-steps.sanitized.log`](./evidence/logs/deployment-steps.sanitized.log) (bản sao đã ẩn OS username & IP probe) và runbook `.local/fin-product-release-readiness/PRODUCTION_RELEASE_RUNBOOK.md`:

| Cơ chế kiểm soát | Bằng chứng thực thi | Trạng thái |
|---|---|---|
| **Khóa triển khai dùng chung liên tục (`flock`)** | `SHARED_LOCK_HELD` / `LOCK_ACQUIRED_BEFORE_SNAPSHOT` (`2026-12-16T21:20:32+07:00`); `DEPLOYMENT_LOCK=RELEASED` (`2026-12-17T15:09:56+07:00`) | **VERIFIED** |
| **Chặn truy cập trực tiếp origin (`nftables`)** | `ORIGIN_PROBE_BEFORE code=200` → `ORIGIN_PROBE_AFTER TIMEOUT drop=0->3 proxy=0->3` → `FIREWALL_PERSISTENT` (`21:24:25 → 21:25:39`) | **VERIFIED** |
| **Chế độ bảo trì `503` (Nginx geo bypass)** | `MAINTENANCE on` (`21:25:40`), xác nhận trước backup/migrate, `MAINTENANCE off` sau khi switch (`21:33:43`) | **VERIFIED** |
| **Write Quiescence trước backup & migration** | `WRITE_QUIESCENCE_VERIFIED phase6` và `WRITE_QUIESCENCE_VERIFIED before-backup` (`21:28:54`) | **VERIFIED** |
| **Sao lưu DB trước migration** | `BACKUP_VERIFIED movie_recommendation_20261216_212016.dump` (`21:31:32`) | **VERIFIED** *(tệp `.dump` giữ riêng trên VPS, không đưa vào Git/ZIP)* |
| **Nâng cấp lược đồ Alembic** | `MIGRATION_START` (`21:32:23`) → `MIGRATION_DONE e4b8c3f1a907` (`21:32:29`, `6` giây) | **VERIFIED** |
| **Chuyển đổi bản phát hành & Hotfix** | `BACKEND_SWITCHED 9e752da...` + `FRONTEND_PUBLISHED` (`21:33:38`), `HOTFIX_DEPLOYED 035a23b...` (`2026-12-17 09:24:49`), `HOTFIX_2_DEPLOYED ef5a493...` (`12:55:38`) | **VERIFIED** |
| **Đóng Cutover** | `FINAL_ACCEPTANCE ef5a493...` & `CUTOVER_CLOSED` (`2026-12-17T15:09:56+07:00`) | **VERIFIED** |

---

## 2. Sao Lưu & Diễn Tập Khôi Phục Cơ Sở Dữ Liệu (`FIN-06C3-B`, `2026-12-15`)

Thực hiện bởi Project Owner trên cụm PostgreSQL `16.16` **cô lập** (`TCP disabled`, socket-only), chi tiết tại `.local/fin-06c3-b/BACKUP_VERIFICATION_REPORT.md`, `ISOLATED_RESTORE_REPORT.md`, `FORWARD_MIGRATION_REHEARSAL_REPORT.md`:

1. **Tạo và xác minh `pg_dump`**:
   - Thời điểm: `2026-12-15 15:56:12 +07:00`
   - Dung lượng / quyền: `113,126 bytes` / `0600` (lưu riêng trên VPS)
   - SHA-256: `04e5d56dd00fc7718f943c47e204ffa412c615fcc332d01fda35cd206bdfd350`
   - TOC: `113` dòng, `14` bảng dữ liệu, cảnh báo `pg_dump`: `0 bytes` → **`PASS`**.
2. **Diễn tập khôi phục cô lập (`movsug_restore_test`)**:
   - Thời điểm: `2026-12-15 15:58:15 → 15:58:16 +07:00` (`~1` giây)
   - Kết quả: **`PASS`**, phục hồi đúng revision `c9f1d4e8a723`, `13` bảng nghiệp vụ, `306` bản ghi.
3. **Diễn tập nâng cấp forward migration**:
   - Thời điểm: `2026-12-15 19:45:03 → 19:45:05 +07:00` (`~2` giây)
   - Chuỗi: `c9f1d4e8a723 → d7e2a4b9c106 → e4b8c3f1a907` (**`PASS`**), `14` bảng nghiệp vụ, bảo toàn **`306/306`** bản ghi (`13/13` fingerprints khớp).

---

## 3. Kế Hoạch Rollback & Kiểm Chứng Tương Thích (`Step 14A/14B`)

- **Kịch bản & tài liệu**:
  - `.local/fin-product-release-readiness/rollback-movsug.sh` (`17,630 B`, SHA-256 `d8c2edce77cfb5535cde53527594e6c997aea22ec32193785affebdb0302682f`)
  - `.local/fin-product-release-readiness/PRODUCTION_RELEASE_RUNBOOK.md` (`Step 14A` runtime rollback, `Step 14B` DB restore bắt buộc xác nhận mất dữ liệu phát sinh sau backup)
- **Bằng chứng tương thích PG16 rollback (`2026-12-16`)**:
  - Nguồn: `.local/fin-product-release-readiness/DEPLOYMENT_AND_ROLLBACK_READINESS.md`
  - Trên cụm PG `16.16` cô lập (`movsug_rollback_compat`), `13` ca (`LC-01..LC-13`) đạt **`12 PASS`, `1 PASS_WITH_LIMITATIONS` (`LC-11`), `0 FAIL`**, SHA-256 tệp kết quả `e9526136064c283fc9c9006829b8a6d93b372710883b9dc140e99f5c432bc288`.
  - Kết luận: **`LEGACY_RUNTIME_ROLLBACK = CONDITIONALLY_SUPPORTED_E4B8_ONLY`** (chỉ áp dụng cho `b71b8bec` đối với DB `e4b8c3f1a907`; không hỗ trợ rollback/downgrade DB tự động; cần vô hiệu hóa token reset mật khẩu tồn đọng nếu quay về legacy).
- **Trạng thái kích hoạt trên Production**: Rollback thực tế trên Production **chưa từng phải chạy** do cả 3 lần triển khai (`9e752da`, `035a23b`, `ef5a493`) đều thành công. **Chưa có drill tính giờ full-stack rollback trực tiếp trên VPS Production** (vì giữ Feature Freeze và tránh rủi ro cho Production).

### Các Giới Hạn Khôi Phục Đã Ghi Nhận (Từ `RECOVERY_LIMITATIONS_AND_CUTOVER_GATES.md`)

1. Dump logic `pg_dump` không khôi phục cluster roles (`CREATE ROLE`, `pg_hba.conf`, grants).
2. Không chứng minh tái tạo tablespace hay mount point vật lý.
3. Không phải diễn tập Disaster Recovery toàn máy chủ (OS/bare-metal).
4. **Không sao lưu tệp media/video HLS/subtitle vật lý** (chỉ sao lưu metadata trong DB).
5. **Không có off-host backup** được xác minh (bản `.dump` nằm trên cùng VPS).
6. Hỗ trợ rollback runtime có điều kiện chỉ cho cặp `(b71b8bec, e4b8c3f1a907)`.
7. Các giao dịch ghi sau thời điểm tạo dump không nằm trong bản backup cũ (bắt buộc tạo dump mới trước mỗi migration).

---

## 4. Quản Trị Bí Mật, Ghi Log, Health Check, Monitoring & Alerting

| Hạng mục | Thực trạng xác minh | Phân loại |
|---|---|---|
| **Secret management** | `.env` nằm trong `.gitignore`; `.env.example` chỉ chứa tên biến (không giá trị thật); `ci.yml` dùng khóa ephemeral; `gitleaks` quét full git history + `7` thư mục nguồn (`non_fp=0, dir_hits=0`); `F-01` basic VPS check `PASS` (đã xác nhận tồn tại, `>= 32 bytes`, không placeholder). *(Không dùng Vault/Secrets Manager, không xoay khóa tự động, chưa chứng minh entropy mật mã.)* | **VERIFIED (PARTIAL vs L5)** |
| **Dependency & SAST security** | `pip-audit` `0` CVEs (sau khi chuyển `python-jose` → `PyJWT==2.15.1`), `npm audit` `0` High/Critical, `Bandit` `0 HIGH`, `F-02` (băm SHA-256 reset token), `F-03` (loại bỏ password oracle) đã khắc phục trên Production | **VERIFIED** |
| **Logging cục bộ** | Python `logging.getLogger(...)` trong `20+` module backend, `systemd journald` cho `laetus-backend.service`, Nginx access/error log | **PARTIAL (Local only)** |
| **Centralized logging** | **Không có** (chưa triển khai Loki/ELK/CloudWatch/Datadog) | **MISSING** |
| **Health check endpoint** | **`GET /api/v1/health` không tồn tại** (live HTTP `404` ngày `2026-12-19T07:53:02Z`; kiểm tra `backend/app/main.py` chỉ có `GET /` trả message tĩnh không kiểm DB). Thay bằng smoke check thủ công `GET /api/v1/movies?limit=1` → `200` | **MISSING (`/api/v1/health`)** |
| **Monitoring & Alerting** | **Không có** Prometheus, Grafana, Uptime-Kuma, Alertmanager, Sentry hay cảnh báo tự động email/Slack/Telegram khi `5xx`/disk full/service down | **MISSING** |
| **Giới hạn 1 worker rate limiter** | `SlidingWindowRateLimiter` lưu in-memory trong process (`P0-07`), nên Production cấu hình Uvicorn `--workers 1` để giữ đếm đồng nhất; mở rộng đa worker sẽ đòi hỏi Redis | **DOCUMENTED_CONSTRAINT** |
