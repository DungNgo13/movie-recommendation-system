# HS07 — Hồ Sơ Môi Trường Production (`https://tltn.laetus.io.vn`)

- **Ngày đối chiếu & thăm dò gần nhất**: `2026-12-19` (`UTC+7`)
- **Chế độ kiểm tra**: Chỉ đọc (`READ-ONLY`), không thực hiện đăng nhập quản trị hay thay đổi dữ liệu Production.

---

## 1. Danh Tính Bản Phát Hành & Cơ Sở Dữ Liệu

| Thuộc tính | Giá trị xác minh | Nguồn xác minh & Ghi chú |
|---|---|---|
| **Public Production URL** | `https://tltn.laetus.io.vn` | HTTP `200 OK` (Cloudflare HTTPS), xác minh `2026-12-19T07:53:02Z` |
| **Active Production Runtime SHA** | **`ef5a4930712f03ccb2eec3d50a789d464e522554`** | `FINAL_RELEASE_ACCEPTANCE.txt`, `deployment-steps.log` (`L23–L24`), `M10_production_performance.json`, và đối chiếu live bundle HTML |
| **Live Frontend Assets** | `/assets/index-Dc2_WCm4.js`, `/assets/index-BmechDy9.css` | Khớp 100% giữa `final-public-index.html` (`2026-12-17`) và phản hồi live `GET /` (`2026-12-19T07:53:02Z`) |
| **Origin `main` HEAD *(khác biệt quan trọng)*** | `21e56522b720e7bba0ded7620718e5b7520a3bf4` (PR #8, `2026-12-18`) | Chỉ sửa 1 tệp tài liệu (`docs/finalization/FIN-06/FIN-06B/TEST_AUTOMATION_TRACEABILITY.csv`); **chưa** deploy lại lên Production runtime — không ảnh hưởng ứng dụng |
| **CI Run tương ứng bản Production (`ef5a4930`)** | [`49982582838`](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/49982582838) | **`6/6` jobs `success`** (`179s`, `2026-12-17T05:18:22Z → 05:21:21Z`) |
| **Database Engine & Revision** | PostgreSQL `16.16`, Alembic revision **`e4b8c3f1a907`** | `11` migrations, `14` bảng nghiệp vụ. *(Tham chiếu từ `FINAL_RELEASE_ACCEPTANCE.txt` & `deployment-steps.log`; **không** truy vấn trực tiếp DB Production trong lần kiểm toán HS07 này.)* |
| **Trạng thái Cutover & Freeze** | `CUTOVER_STATUS=CLOSED`, `DEPLOYMENT_LOCK=RELEASED`, `Feature Freeze: ACTIVE` | Đóng lúc `2026-12-17T15:09:56+07:00` |
| **Môi trường Staging riêng biệt** | **Không tồn tại** | Mọi kiểm chứng trước Production diễn ra trên CI `ubuntu-latest`, mock sandbox, PG16 cô lập cục bộ hoặc localhost |

---

## 2. Kiến Trúc Hạ Tầng Vận Hành (Đã Ẩn Thông Tin Nhạy Cảm)

> *Lưu ý bảo mật*: Các địa chỉ IP nội bộ/proxy, tên user hệ điều hành máy chủ, cổng SSH quản trị, mật khẩu DB/SMTP/R2 và khóa bí mật được ẩn khỏi tài liệu học thuật này.

| Thành phần | Cấu hình vận hành đã ghi nhận | Nguồn / Ghi chú |
|---|---|---|
| **Edge / TLS / CDN** | Cloudflare proxy (`Server: cloudflare`, `cf-cache-status: DYNAMIC`), HTTPS redirect `301` tại edge | `live_readonly_probe_20261219.txt`; `DEPLOYMENT_AND_ROLLBACK_READINESS.md` |
| **Web Server / Reverse Proxy** | Nginx trên VPS Ubuntu, phục vụ static frontend build (`/var/www/laetus`), reverse proxy `/api/` về Uvicorn loopback, phục vụ `/media/` cục bộ, chặn static `/media/subtitles/` (`404`), hỗ trợ maintenance bypass (`503`) | `FIN-06C1-R2` & `DEPLOYMENT_AND_ROLLBACK_READINESS.md` *(lưu ý `docs/deployment.md` cũ bị drift — không dùng làm cấu hình live)* |
| **Firewall Origin** | `nftables` (`inet movsug_origin`, lưu bền vững qua `movsug-origin-firewall.service`), chặn truy cập trực tiếp trái phép tới origin port (probe trước/sau `200 → TIMEOUT`, counters `drop=0->3`, `proxy=0->3`) | `deployment-steps.sanitized.log` (`L7–L9`) |
| **Backend Runtime** | FastAPI + Uvicorn **1 worker** (`127.0.0.1:8010`, `--proxy-headers`, `--forwarded-allow-ips 127.0.0.1`), quản lý bởi **`systemd`** (`laetus-backend.service` + drop-in `zz-movsug-release.conf`), Python `3.12.x` (`PyJWT==2.15.1`) | `DEPLOYMENT_AND_ROLLBACK_READINESS.md`; `M10_production_performance.json` |
| **Database** | PostgreSQL `16.16` cục bộ (user ứng dụng non-superuser sở hữu `14` bảng public) | `FIN-06C3-B` & `DEPLOYMENT_AND_ROLLBACK_READINESS.md` |
| **Lưu trữ Video & HLS** | `R2_STORAGE=SOURCE_VIDEO` (Cloudflare R2 lưu video nguồn); `HLS_STORAGE=LOCAL_VPS` (file `.m3u8`/`.ts` sinh bởi FFmpeg và phục vụ từ VPS) | `FINAL_RELEASE_ACCEPTANCE.txt` |
| **Containerization (Docker)** | **Không sử dụng Docker** trong Production (`DEC-09` đánh dấu tùy chọn; chờ xác nhận **`SUP-02`** từ GVHD) | `FIN-03` & kiểm kê repo (`0` `Dockerfile`/`docker-compose.yml`) |

---

## 3. Kết Quả Thăm Dò & Hiệu Năng Công Khai

### 3.1. Read-Only Live Probe (`2026-12-19T07:53:02Z` / `14:53:02+07:00`)

Chi tiết nguyên văn lưu tại [`evidence/logs/live_readonly_probe_20261219.txt`](./evidence/logs/live_readonly_probe_20261219.txt):

| Endpoint | HTTP Method | Kết quả thực tế | Ý nghĩa |
|---|---|---:|---|
| `https://tltn.laetus.io.vn/` | `HEAD` / `GET` | **`200 OK`** (`cf-cache-status: DYNAMIC`) | Trang chủ hoạt động; HTML vẫn trỏ `/assets/index-Dc2_WCm4.js` & `/assets/index-BmechDy9.css` (khớp `ef5a4930`). |
| `https://tltn.laetus.io.vn/api/v1/health` | `GET` | **`404 Not Found`** (`{"detail":"Not Found"}`) | Xác nhận endpoint health chuyên dụng **chưa được triển khai** (khớp với `backend/app/main.py`). |
| `https://tltn.laetus.io.vn/api/v1/movies?limit=1` | `GET` | **`200 OK`** (`total: 29`) | API danh mục + DB hoạt động; phim mẫu *Forest Path Walker* `video_status="ready"`, `360p..2160p`, `master.m3u8`. |

> **Ghi chú biến động `catalog_total` (`27` → `29`)**: Lúc đóng cutover (`2026-12-17T15:09:56+07:00`) và đo `M10` (`13:49:39+07:00`), `total` là `27`. Đến tối cùng ngày khi chạy M05 (`2026-12-17T21:10:40+07:00`) và probe hôm nay (`2026-12-19`), `total` là `29`. Đây là sự thay đổi dữ liệu catalog có thể đến từ thao tác quản trị sau cutover (không phải thay đổi code/SHA; live bundle vẫn giữ nguyên `ef5a4930`).

### 3.2. Hiệu Năng Production (`M10` — `2026-12-17T13:49:39+07:00`)

Từ [`evidence/logs/M10_production_performance.json`](./evidence/logs/M10_production_performance.json) (`curl`, `5` warmup + `20` measured requests tới `GET https://tltn.laetus.io.vn/api/v1/movies`):

- Tỷ lệ HTTP `200`: **`20 / 20 (100%)`** (`cf-cache-status: DYNAMIC`)
- `min = 206.807 ms` | `median = 273.948 ms` | `mean = 279.378 ms` | **`p95 = 327.671 ms`** (`nearest-rank`) | `max = 459.832 ms` (ngưỡng cam kết `≤ 2,000 ms` → `PASS`).

### 3.3. Ảnh Chụp Màn Hình Xác Thực

Toàn bộ ảnh chụp (kèm SHA-256 và tên gốc) được ghi nhận tại [`evidence/screenshots/SCREENSHOT_PROVENANCE.md`](./evidence/screenshots/SCREENSHOT_PROVENANCE.md):

- **Giao diện Production trực tiếp (`https://tltn.laetus.io.vn`)**: [`prod_cs_05_ui_vi_cold_start.png`](./evidence/screenshots/prod_cs_05_ui_vi_cold_start.png) (bản sao nguyên gốc từ gói `M05_PRODUCTION_EVIDENCE_FINAL.zip` đã nghiệm thu, không chứa thông tin cá nhân hay bí mật).
- **Lịch sử GitHub Actions (`39 workflow runs`)**: `6` ảnh do Owner cung cấp ngày `2026-12-19`: [`p01`](./evidence/screenshots/HS07_01_GITHUB_ACTIONS_HISTORY_p01.png), [`p02`](./evidence/screenshots/HS07_01_GITHUB_ACTIONS_HISTORY_p02.png), [`p03`](./evidence/screenshots/HS07_01_GITHUB_ACTIONS_HISTORY_p03.png), [`p04`](./evidence/screenshots/HS07_01_GITHUB_ACTIONS_HISTORY_p04.png), [`p05`](./evidence/screenshots/HS07_01_GITHUB_ACTIONS_HISTORY_p05.png), [`p06`](./evidence/screenshots/HS07_01_GITHUB_ACTIONS_HISTORY_p06.png).
- **Chi tiết CI Run `#37` (`49982582838`, `ef5a493`, `6/6` xanh, `2m 59s`)**: [`HS07_02_CI_RUN_SUCCESS.png`](./evidence/screenshots/HS07_02_CI_RUN_SUCCESS.png) (do Owner cung cấp ngày `2026-12-19`).
- *(Không có ảnh chụp terminal nội bộ VPS trong gói nộp công khai; giữ log cutover đã làm sạch thay thế.)*
