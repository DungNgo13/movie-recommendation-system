# Chỉ Mục Bằng Chứng Tuần 6 (`WEEK06_EVIDENCE_INDEX.md`)

- **Kỳ báo cáo**: Tuần 6 (`W06` / `2026-W46`): `2026-11-09` → `2026-11-15`
- **Ngày lập chỉ mục**: `2026-12-20`
- **Người thực hiện**: Antigravity AI Coding Assistant (thực thi theo ủy quyền của Project Owner Ngô Đình Dũng — 24810080, ngày 2026-12-20)
- **Trạng thái tệp gốc cổng Project-FIT**: `W05` (`SRC-08`) và `W06` (`SRC-09`) = **`MISSING_FROM_WORKSPACE`** *(chưa có trong workspace cục bộ)*

---

## 1. Danh Mục Đầy Đủ `8` Git Commits Trong Tuần 6

| # | Full Commit SHA | Thời gian (`+07:00`) | Tác giả | Thông điệp commit |
|---:|---|---|---|---|
| `1` | `f84b5ed47da275936f69c66b0e6a615f87013969` | `2026-11-10 09:43` | `DungNgo13` | chore: add phase 8d pilot reports and execution checkpoints |
| `2` | `ae681cb38c7f145cd1e748997e109072300d505d` | `2026-11-10 09:55` | `DungNgo13` | docs(phase8d): record 74/74 live execution artifacts and TEC reports |
| `3` | `6183fb52f8e6329637203757b4546413de37d435` | `2026-11-10 10:33` | `DungNgo13` | feat: add TLS circuit breaker, transport failure classification, and retry hardening |
| `4` | `419a261d589678565f94629ac3a19f51258e6f91` | `2026-11-10 10:40` | `DungNgo13` | docs(phase8d.1): add TLS root cause analysis, network diagnostics, retry hardening, recovery plan, and TEC failure analysis |
| `5` | `e9b143adf16c5246eb090f974f6939c2ad5cf1bd` | `2026-11-10 14:40` | `DungNgo13` | docs(phase8d.2): add TLS connectivity diagnosis, network comparison plan, safe probe commands, and recovery readiness assessment |
| `6` | `6fbcbfeffe81a2e35b8ab9cf7de2aebfbf9488a6` | `2026-11-10 14:43` | `DungNgo13` | docs(phase8d.2): finalize TLS connectivity diagnosis and recovery preparation docs |
| `7` | `645337473d687df0df0d731a64f37fe5e7be7cc3` | `2026-11-11 09:05` | `DungNgo13` | docs(phase8d.3): record authorized TLS probe results (Case D) |
| `8` | `7f027f8d4002a0a8d60c7e2087ab27bfd86166bc` | `2026-11-11 09:11` | `DungNgo13` | docs(phase8d.3): update authorized TLS probe verification report with pinned IP 3.169.173.60 telemetry |

---

## 2. Danh Mục Đầy Đủ `6` Bản Ghi AI (`HS04`) Trong Tuần 6

| Mã `HS04` | Thời gian (`+07:00`) | Thành viên | Full Session ID | Trạng thái | Mục đích prompt |
|---|---|---|---|---|---|
| `HS04-029` | `2026-11-10 09:43:17 +07:00` | `Ngô Đình Dũng (24810080)` | `1b3605ba-23e2-4173-9825-f3ed8bbdffef` | `ORIGINAL` | MovSug — Phase 8D: Resume the Approved Live TMDB Pilot After Credential Setup |
| `HS04-030` | `2026-11-10 10:24:12 +07:00` | `Ngô Đình Dũng (24810080)` | `1b3605ba-23e2-4173-9825-f3ed8bbdffef` | `ORIGINAL` | MovSug — Phase 8D.1: TMDB TLS Network Diagnostics, Failure Recovery, and Retry Hardening |
| `HS04-031` | `2026-11-10 14:33:51 +07:00` | `Ngô Đình Dũng (24810080)` | `1b3605ba-23e2-4173-9825-f3ed8bbdffef` | `ORIGINAL` | MovSug — Phase 8D.2: TLS Connectivity Diagnosis and Safe Pilot Recovery Preparation |
| `HS04-032` | `2026-11-11 08:25:03 +07:00` | `Ngô Đình Dũng (24810080)` | `1b3605ba-23e2-4173-9825-f3ed8bbdffef` | `ORIGINAL` | MovSug — Phase 8D.2: TLS Connectivity Diagnosis and Safe Pilot Recovery Preparation |
| `HS04-033` | `2026-11-11 08:58:27 +07:00` | `Ngô Đình Dũng (24810080)` | `1b3605ba-23e2-4173-9825-f3ed8bbdffef` | `ORIGINAL` | MovSug — Phase 8D.3: AUTHORIZED TLS Connectivity Verification |
| `HS04-034` | `2026-11-11 09:08:20 +07:00` | `Ngô Đình Dũng (24810080)` | `6572a016-c4f1-491d-ba41-0384b97635d8` | `ORIGINAL` | MovSug — Phase 8D.3: AUTHORIZED TLS Connectivity Verification |

---

## 3. Danh Mục `30` Tệp Đã Tạo / Sửa Đổi Xác Minh Qua Git Trong Tuần 6

- `backend/app/core/api_errors.py`
- `backend/app/recommendation_evaluation/phase8d_live_pilot.py`
- `backend/app/services/tmdb_client.py`
- `backend/reports/phase8d_pilot/checkpoint/checkpoint.json`
- `backend/reports/phase8d_pilot/phase8d_data_quality.json`
- `backend/reports/phase8d_pilot/phase8d_failure_report.json`
- `backend/reports/phase8d_pilot/phase8d_field_completeness.json`
- `backend/reports/phase8d_pilot/phase8d_full_catalog_estimate.json`
- `backend/reports/phase8d_pilot/phase8d_identity_matching_report.json`
- `backend/reports/phase8d_pilot/phase8d_per_movie_quality.csv`
- `backend/reports/phase8d_pilot/phase8d_pilot_manifest.json`
- `backend/reports/phase8d_pilot/phase8d_preflight_report.json`
- `backend/reports/phase8d_pilot/phase8d_request_statistics.json`
- `backend/reports/phase8d_pilot/snapshots/phase8d_pilot_snapshot.json`
- `backend/reports/phase8d_pilot/snapshots/phase8d_snapshot_manifest.json`
- `backend/tests/test_tmdb_client.py`
- `docs/audit/PHASE8D2_NETWORK_COMPARISON_PLAN.md`
- `docs/audit/PHASE8D2_RECOVERY_READINESS.md`
- `docs/audit/PHASE8D2_SAFE_PROBE_COMMANDS.md`
- `docs/audit/PHASE8D2_TLS_CONNECTIVITY_DIAGNOSIS.md`
- `docs/audit/PHASE8D3_TLS_PROBE_RESULTS.md`
- `docs/audit/PHASE8D_LIVE_PILOT_RESULTS.md`
- `docs/audit/PHASE8D_NETWORK_DIAGNOSTICS.md`
- `docs/audit/PHASE8D_RECOVERY_PLAN.md`
- `docs/audit/PHASE8D_RETRY_HARDENING_REPORT.md`
- `docs/audit/PHASE8D_TEC_FAILURE_ANALYSIS.md`
- `docs/audit/PHASE8D_TLS_ROOT_CAUSE_ANALYSIS.md`
- `test_center/cli.py`
- `test_center/reporting/html_report.py`
- `test_center/reporting/markdown_report.py`

---

## 4. Kết Quả Kiểm Thử Ghi Nhận Đồng Thời Trong Commit Message (`6183fb52`)

- **TMDB tests**: `28` bài kiểm thử mới (`44` bài TMDB tổng cộng, `100%` pass tại thời điểm commit `2026-11-10`).
- **Hồi quy toàn dự án tại thời điểm W06**: `548` Backend + `51` TEC + `418` Frontend tests pass (nguồn: commit message `6183fb52f8e6329637203757b4546413de37d435`).
- **Kết quả Live Pilot `run_001`**: `0/40` phim thành công, `74/74` HTTP attempts exhausted do lỗi `WinError 10054` TLS handshake reset (nguồn: `docs/audit/PHASE8D_LIVE_PILOT_RESULTS.md`, `backend/reports/phase8d_pilot/`).

---

## 5. Tài Liệu Thiếu Cần Owner Xuất Từ Cổng Project-FIT (`MISSING_FROM_WORKSPACE`)

- `SRC-08`: Báo cáo tuần 5 gốc đã nộp trên Project-FIT.
- `SRC-09`: Báo cáo tuần 6 gốc đã nộp trên Project-FIT.
- Biên nhận/ảnh chụp lịch sử nộp bài và nhận xét của Project-FIT AI lúc `17:53` ngày `2026-12-20`.
