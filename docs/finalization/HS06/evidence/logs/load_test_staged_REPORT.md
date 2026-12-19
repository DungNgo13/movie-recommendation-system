# MovSug — Load test tăng tải có kiểm soát

- Thực hiện: 2026-12-19T13:06:32.897885+07:00 đến 2026-12-19T13:09:13.270866+07:00
- Release được pin: `ef5a4930712f03ccb2eec3d50a789d464e522554`
- Endpoint: `GET http://127.0.0.1:8010/api/v1/movies?limit=10` (loopback VPS, chỉ đọc)
- 3 mức tải 5/10/15 req/s, 45/60/45 giây, tối đa 10 kết nối đồng thời; không burst bù.
- Không phát sinh tải lên R2, upload video, FFmpeg hoặc Cloudflare CDN.
- Kết quả quan sát: **OBSERVED_PASS**.

## Kết quả từng giai đoạn

| Giai đoạn | RPS mục tiêu | Request hoàn tất / kế hoạch | Lỗi | RPS thực tế | p50 (ms) | p95 (ms) | p99 (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|
| S1_WARM_LOAD | 5 | 225/225 | 0 | 5.0 | 15.461 | 18.496 | 21.375 |
| S2_MODERATE_LOAD | 10 | 600/600 | 0 | 10.0 | 15.33 | 17.983 | 19.99 |
| S3_HIGHER_LOAD | 15 | 675/675 | 0 | 15.0 | 15.307 | 18.251 | 25.507 |

## Tổng hợp

- Tổng request thực thi: **1500/1500**; thành công **1500**, lỗi **0**.
- Mean: **15.563 ms**; p50: **15.36 ms**; p95: **18.235 ms**; p99: **22.556 ms**; max: **53.585 ms**.
- Dừng sớm: `không`.

## Diễn giải và giới hạn

- Đây là phép thử tải **bổ sung**, không thay thế M10 (20 GET tuần tự qua HTTPS công khai, p95=327,671 ms).
- Thông lượng là request thành công chia cho thời gian giai đoạn kế hoạch; không suy diễn số người xem video đồng thời.
- Mức tải 15 req/s là **giới hạn của phép thử**, không khẳng định là công suất tối đa của hệ thống.
- CPU thu thập cho host và tiến trình MainPID; không thay thế theo dõi toàn bộ worker/cgroup.
- Nếu thử dừng vì guardrail, cần giữ nguyên kết quả và báo cáo giới hạn, không chạy thêm ngay trên production.
- Giữ `report.json`, `requests.csv`, `resources.csv` làm minh chứng gốc; không chỉnh sửa số đo.
