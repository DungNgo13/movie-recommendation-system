# Chỉ Mục Minh Chứng HS06 (`HS06_EVIDENCE_INDEX.md`)

- **Gói nén nộp bài**: `MovSug_HS06_SOFTWARE_TESTING_EVIDENCE_FINAL.zip` (giới hạn `< 5,000,000` bytes; tệp băm kèm theo `MovSug_HS06_SOFTWARE_TESTING_EVIDENCE_FINAL.zip.sha256`)
- **Commit tham chiếu**: Production Runtime SHA `ef5a4930712f03ccb2eec3d50a789d464e522554` (`HEAD = 8fb000b466b0de1773b2bcdcb09aff6c4dd4be14`)
- **Xác minh toàn vẹn tệp**: Xem [`SHA256SUMS.txt`](./SHA256SUMS.txt)

---

## 1. Tài Liệu & Dữ Liệu Chính Trong `docs/finalization/HS06/`

| Tệp | Nội dung |
|---|---|
| [`HS06_SOFTWARE_TESTING_REPORT.md`](./HS06_SOFTWARE_TESTING_REPORT.md) | Báo cáo tổng hợp kiểm thử phần mềm tiếng Việt & checklist UAT còn thiếu |
| [`HS06_TEST_PLAN.md`](./HS06_TEST_PLAN.md) | Kế hoạch kiểm thử hợp nhất (13 mục chuẩn) |
| [`HS06_TEST_CASES.csv`](./HS06_TEST_CASES.csv) | `44` dòng (`40` TC chuẩn trong mẫu số `M07` + `4` dòng bổ sung `M05`/`FIN-04G`/`M10`/`Load`) |
| [`HS06_REQUIREMENT_TRACEABILITY.csv`](./HS06_REQUIREMENT_TRACEABILITY.csv) | Ma trận truy vết `22` `AC-*` (`F01–F10`, `INFRA-CD`) + `F11`/`F12` |
| [`HS06_AUTOMATED_TEST_INVENTORY.csv`](./HS06_AUTOMATED_TEST_INVENTORY.csv) | Kiểm kê `91` tệp test tự động (`46` BE, `39` FE, `6` TEC) |
| [`HS06_TEST_EXECUTION_RESULTS.csv`](./HS06_TEST_EXECUTION_RESULTS.csv) | `15` đợt thực thi tách biệt `CURRENT_EXECUTION` vs `HISTORICAL_EVIDENCE` |
| [`HS06_COVERAGE_REPORT.md`](./HS06_COVERAGE_REPORT.md) | Báo cáo độ phủ Backend, Frontend & từng nhóm Core Module |
| [`HS06_DEFECT_REGISTER.csv`](./HS06_DEFECT_REGISTER.csv) | Sổ lỗi chuẩn hóa `41` mục (`26` `DEFECT`, `8` `TECHNICAL_DEBT`, `3` `INFRA_LIMITATION`, `4` `ACADEMIC_GAP`) |
| [`HS06_REGRESSION_REPORT.md`](./HS06_REGRESSION_REPORT.md) | Báo cáo hồi quy & đối chiếu đường cơ sở `1,244` → `1,264` offline (`1,286` nodes) |
| [`M07_ACCEPTANCE_REPORT.md`](./M07_ACCEPTANCE_REPORT.md) | Nghiệm thu `4/4` ngưỡng chính thức `M07` |
| [`HS06_RUBRIC_TRACEABILITY.md`](./HS06_RUBRIC_TRACEABILITY.md) | Đánh giá Rubric `TC2.5` & cổng chặn `G5` (`LEVEL_4_DEFENSIBLE`) |
| [`HS06_SUBMISSION_CONTENT.md`](./HS06_SUBMISSION_CONTENT.md) | Nội dung tóm tắt tiếng Việt sẵn sàng dán vào cổng nộp |
| [`HS06_FINAL_OWNER_ACCEPTANCE.md`](./HS06_FINAL_OWNER_ACCEPTANCE.md) | Hồ sơ ký phê duyệt cuối của Project Owner (chưa ký) |
| [`SHA256SUMS.txt`](./SHA256SUMS.txt) | Danh sách mã băm SHA-256 cho mọi tệp trong gói `HS06` |

## 2. Minh Chứng Gốc Đính Kèm (`evidence/`)

- **`evidence/logs/`**:
  - `backend-pytest.log`, `backend-junit.xml` (`712` pass, `22` skip PG, `0` fail, `2026-12-19`)
  - `frontend-vitest.log`, `frontend-junit.xml` (`501/501` pass, `2026-12-19`)
  - `tec-selftests.log`, `tec-selftests-junit.xml` (`51/51` pass, `2026-12-19`)
  - `FINAL_RELEASE_ACCEPTANCE.sanitized.txt` (bản đã làm sạch từ HS07)
  - `M10_production_performance.json` (`p95 = 327.671 ms`)
  - `load_test_staged_REPORT.md` (`1500/1500`, `p95 = 18.235 ms`, loopback)
- **`evidence/coverage/`**:
  - `backend-coverage.xml`, `backend-coverage-term.txt`
  - `frontend-coverage-summary.json`, `frontend-coverage-term.txt`
  - `core-module-coverage.csv` (`71` tệp Core BE + FE)
- **`evidence/test_source_code/`**:
  - Toàn bộ **`93` tệp mã nguồn test** (`46` `backend/tests/test_*.py` + `conftest.py`, `39` `frontend/src/**/*.test.*`, `6` `test_center/tests/test_*.py` + `conftest.py`) đúng cấu trúc repository tại `ef5a4930`.
  - [`evidence/test_source_code/TEST_SOURCE_MANIFEST.csv`](./evidence/test_source_code/TEST_SOURCE_MANIFEST.csv) (đường dẫn gốc, commit SHA, dung lượng, SHA-256).
- **`evidence/screenshots/`**:
  - `HS07_02_CI_RUN_SUCCESS.png` (Run `#37` `49982582838`, `6/6` xanh)
  - `prod_cs_05_ui_vi_cold_start.png` (Production thật `ef5a493`, từ gói `M05` đã đóng)
  - `headed-native-fs-entered.png`, `headed-native-fs-en.png` (native fullscreen `FG-D11` Chrome `159` headed)
  - `06-player-pg16-warning-vi.png`, `16-movie-card-age-rating.png` (`F12` cảnh báo độ tuổi)
  - [`evidence/screenshots/SCREENSHOT_PROVENANCE.md`](./evidence/screenshots/SCREENSHOT_PROVENANCE.md)

## 3. Kho Minh Chứng Gốc Đầy Đủ Ngoài Gói ZIP (Bảo Toàn Nguyên Vẹn)

- **Bản đầy đủ JSON độ phủ & logs thô HS06**: `.local/final-evidence/hs06-full-evidence-archive/` (`coverage/backend-coverage.json`, `coverage/fe-coverage/coverage-final.json`, logs & JUnit gốc).
- **Gói `M05` đã nghiệm thu (`CLOSED`)**: `.local/final-evidence/M05_PRODUCTION_EVIDENCE_FINAL.zip` (`SHA-256: 7f4777ba5689a10dfb6573f096d557e1ffd7c27b6b165b2cc8dfc10d2c1eba5f`).
- **Gói `HS07` CI/CD**: `.local/final-evidence/MovSug_HS07_CICD_DEPLOYMENT_EVIDENCE_FINAL.zip` (`SHA-256: d573d770bac096100de42add1236f60c6ba84cb8d2eadfc5486b3f2a1eeeefaa`).
- **Dữ liệu load test gốc**: `.local/final-evidence/MovSug_KiemThu_Final_With_Raw_LoadTest.zip` (`requests.csv`, `resources.csv`, `report.json`).
