# Báo Cáo Kiểm Thử Bổ Sung SRC-14 (`SRC14_RECOVERED_QA_REPORT.md`)

- **Thời điểm thực thi**: `2026-12-20T19:02:11+07:00`
- **Người thực thi thực tế**: **`AI Agent (Playwright Chromium — Isolated Local Takeover)`**
- **Môi trường**: Cục bộ hoàn toàn cô lập (`SQLite` tạm ngoài kho Git, FastAPI `:8198`, bản build `e2e_dist` relative-API `:5198`, `TMDB_ENABLE_LIVE_REQUESTS=false`, `R2_ENABLED=false`). **Không thực hiện bất kỳ thao tác ghi nào lên Production.**
- **Phiên bản ứng dụng đối soát**: `e710ed1c819074c4cb108852fbb148247ed3ed35` *(mã nguồn tương đương Production `ef5a4930`)*
- **Kết quả**: **`10 PASS` | `0 FAIL` | `2 BLOCKED`** *(Console errors ghi nhận: `7`)*

> **Phân tách bắt buộc (liêm chính học thuật)**: Kết quả dưới đây là **Agent-driven Playwright Browser QA** chạy trên môi trường cục bộ cô lập để tiếp quản tạm thời các kịch bản thiếu của `SRC-14`. Kết quả này **KHÔNG** được tuyên bố là *Human Manual QA* do Hoàng thực hiện và **KHÔNG** thay thế *nghiên cứu người dùng thật M08*.

## 1. Bảng kết quả thực thi chi tiết

| QA ID | Liên kết `HS06` | Viewport | Kết quả | Quan sát thực tế |
|---|---|---|---|---|
| `QA-01` | `TC-F02-02-MAN; TC-F02-03-MAN` | Desktop 1280x800 | **PASS** | Catalog=true; overflow=0px; search+empty=true; langToggle=true. |
| `QA-02` | `TC-F01-01-MAN; TC-F01-02-MAN` | Desktop 1280x800 | **PASS** | guestAdminBlocked=true (url=http://127.0.0.1:5198/login); invalidPasswordAlert=true. |
| `QA-03` | `TC-F01-01-MAN; TC-F01-04-MAN` | Desktop 1280x800 | **PASS** | loggedIn=true (url=http://127.0.0.1:5198/); userDeniedAdmin=true (url=http://127.0.0.1:5198/). |
| `QA-04` | `TC-F04-01-MAN; TC-F05-01-MAN; TC-F06-01-MAN` | Desktop 1280x800 | **PASS** | meta=true; sourceAttr=true; video={"present":true,"readyState":4,"paused":true,"src":"blob:http://127.0.0.1:5198/f2c69eae-687d-4659-a980-77e199fc2c61"}; ratingHTTP=201; favHTTP=201; favPageHasOrbit=true. |
| `QA-05` | `TC-F07-01-MAN; TC-F08-01-MAN; TC-F08-02-MAN` | Desktop 1280x800 | **PASS** | count=5; titles=[Stellar Drift, Signal Beyond Mars, Canvas of Rain, Silent Courtyard, Midnight Harbor Chase]; excludes1Star=true; excludesFav=true; sciFiTop=true. |
| `QA-06` | `TC-F10-01-MAN` | Desktop 1280x800 | **PASS** | pg16GateShown=true. |
| `QA-07` | `TC-F02-03-MAN` | Desktop 1280x800 | **PASS** | graceful404=true; textLen=365. |
| `QA-08` | `TC-F03-01-MAN; TC-F08-02-MAN` | Desktop 1280x800 | **PASS** | adminDashOk=true; recsysMonitorOk=true. |
| `QA-09` | `TC-F02-03-MAN` | Mobile 375x812 | **PASS** | overflow=0px. |
| `QA-10` | `TC-F02-03-MAN; TC-F10-01-MAN` | Mobile 375x812 | **PASS** | overflow=0px; videoPresent=true. |
| `QA-11` | `TC-F03-01-MAN` | N/A (Offline Isolated) | **BLOCKED** | BLOCKED — TMDB live disabled in isolated local run; tham chiếu bằng chứng Phase 8D & FIN-04. |
| `QA-12` | `TC-INFRA-01-MAN` | N/A (Production Frozen) | **BLOCKED** | BLOCKED — Production Cutover CLOSED & Feature Freeze ACTIVE; đối chiếu HS07. |

## 2. Danh sách kiểm tra thủ công ngắn nhất còn lại cho con người

1. Mở `https://tltn.laetus.io.vn` trên **điện thoại thật** (`Safari iOS` hoặc `Chrome Android`) kiểm tra cảm giác cuộn, chạm nút Yêu thích/Chấm sao và bật/tắt phụ đề WebVTT trong toàn màn hình thật (`~5 phút`).
2. Kiểm tra nhanh một tài khoản thử nghiệm được Owner cấp: luồng tìm kiếm → chi tiết phim → đánh giá `1–5` sao → kiểm tra gợi ý phim hiển thị tiếng Việt tự nhiên (`~5 phút`).
3. Đối chiếu và ký xác nhận lại các kịch bản đã thực thi nếu đưa vào phụ lục `SRC-14` chính thức.

## 3. Tệp đi kèm

- [`SRC14_TEST_RESULTS.csv`](./SRC14_TEST_RESULTS.csv)
- [`SRC14_EVIDENCE_INDEX.md`](./SRC14_EVIDENCE_INDEX.md)
- [`SRC14_DEFECT_REGISTER.csv`](./SRC14_DEFECT_REGISTER.csv)
- Thư mục ảnh chụp: [`screenshots/`](./screenshots/)
