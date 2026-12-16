# HLS Browser Verification (Automated Unit vs Real Chrome E2E & ABR) — FIN-04D1

| Field | Value |
|---|---|
| **Verification Date** | `2026-12-05` (`+07:00`) |
| **Real Browser Binary** | Google Chrome `158.0.8127.108` (`Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/158.0.0.0 Safari/537.36`) |
| **Automation Tooling** | Isolated scratch `playwright-core@1.65.2` (external to `frontend/package.json`) |
| **Application URLs Tested** | Frontend `http://127.0.0.1:5173` (`/login`, `/movie/:id`) with Vite proxy to backend `http://127.0.0.1:8000` |

> [!NOTE]
> **Strict Distinction Between Unit Mocks and Live Browser Proof**: Mocked jsdom tests in `HlsPlayer.test.tsx` validate React lifecycle wiring, event cleanup, and error-recovery state transitions only; they **do not** prove MSE decoding or ABR bitrate adaptation. Real video playback, seeking, manual switching, ABR downshift, and resume accuracy are proved strictly by Section 2–4 below in real Chrome `158.0.8127.108`.

---

## 1. Automated Component Unit Tests ([HlsPlayer.test.tsx](../../../../frontend/src/components/HlsPlayer.test.tsx))

- Command: `npm run test:run` (within `frontend/`)
- Result: **`12/12` passed** in `HlsPlayer.test.tsx` (contributing to **`447/447`** total Vitest tests across `29` files).
- Behaviors covered (with mocked `hls.js` & `Plyr`):
  1. `<video>` element + `Hls` instantiation (`{ maxBufferLength: 30, enableWorker: true }`).
  2. Cache-busted `.m3u8` URL (`?v=...` and `&v=...` preservation).
  3. Native HLS (`application/vnd.apple.mpegurl`) fallback & `loadedmetadata` resume seek.
  4. `MANIFEST_PARSED` sorted/deduplicated quality ladder (`[0, 1080, 720, 480, 360]`) and `storage: { enabled: false }` configuration.
  5. Manual quality selection (`currentLevel` index, `data-hls-auto="false"`, `data-hls-height`) & return to `Auto` (`currentLevel=-1`).
  6. `LEVEL_SWITCHED` Plyr badge sync guarded against recursive `onChange` feedback loops.
  7. `initialTime` seek both on initial manifest parse and subsequent prop update without destroying instances.
  8. Recoverable `fragLoadError` network retries (`startLoad` capped at `2`) -> user-facing `role="alert"` overlay + Retry button reload.
  9. Immediate error alert on unrecoverable `manifestLoadError` without futile `startLoad()`.
  10. Bounded fatal `MEDIA_ERROR` recovery (`recoverMediaError()` once, alert UI on repeat).
  11. Unmount teardown + zombie `MANIFEST_PARSED` guard + `timeupdate`/`pause`/`ended`/`playing`/`window.mousemove` listener removal.
  12. `src` prop switch teardown & watch-progress callbacks (`onTimeUpdate`, `onPause`, `onEnded`, `video-play-activity`).

---

## 2. Real Chrome E2E Playback, Manual Quality & Resume Matrix

Signed in as `fin04d1_user@movsug.example.com` via `http://127.0.0.1:5173/login`:

| Check | Sample 1 (`1080p`, 4 variants) | Sample 2 (`480p`, 2 variants) |
|---|---|---|
| **Watch URL** | `http://127.0.0.1:5173/movie/6b79a51a-0142-47d2-bfa4-e41b9d77088d` | `http://127.0.0.1:5173/movie/b800bf01-4851-4853-aa9b-a614d6053b03` |
| **Rendered Title & Duration** | `"FIN-04D1 Kiểm thử 1080p"` (`40s`) | `"FIN-04D1 Hiệu chuẩn 480p"` (`36s`) |
| **Network Media Serving** | `30` proxied responses (`master.m3u8` `200`, `v0/v3` `.m3u8` `200`, `.ts` `200` `video/mp2t`) | `28` proxied responses (`master.m3u8` `200`, `v0/v1` `.m3u8` `200`, `.ts` `200` `video/mp2t`) |
| **Playback Progression** | `0.717s -> 3.727s` (`paused=false`, MSE active) | `0.846s -> 3.863s` (`paused=false`, MSE active) |
| **Pause & Resume Play** | `paused=true` -> `paused=false`, `4.747s` | `paused=true` -> `paused=false`, `4.888s` |
| **Plyr Quality Menu Values** | `["0", "1080", "720", "480", "360"]` | `["0", "480", "360"]` (strictly no upscaled levels) |
| **Manual Switch (`onChange`)** | `360` (`auto="false"`, `v0_segment_*.ts`) -> `1080` (`v3_segment_*.ts`) -> `0` (`auto="true"`) | `360` (`auto="false"`, `v0_segment_*.ts`) -> `480` (`v1_segment_*.ts`) -> `0` (`auto="true"`) |
| **Seek + Save Watch Progress** | Seek `18.0s` -> play `20.377s` -> pause `20.38s` (`POST /api/v1/watch-progress` `200 OK`) | Seek `15.0s` -> play `17.377s` -> pause `17.379s` (`POST /api/v1/watch-progress` `200 OK`) |
| **Reload Resume Prompt & Delta** | Banner `"Continue from 00:20?..."` -> clicked `Resume` -> `video.currentTime = 20.0s` (**`\|Δ\| = 0.380s <= 5.0s`**) | Banner `"Continue from 00:17?..."` -> clicked `Resume` -> `video.currentTime = 17.0s` (**`\|Δ\| = 0.379s <= 5.0s`**) |

---

## 3. Controlled ABR Verification (Sample 1 — `Auto` Quality Under Bandwidth Shaping)

Tested in fresh HTTP-cache-disabled (`Network.setCacheDisabled: true`) Chrome contexts on Sample 1 (`/movie/6b79a51a-0142-47d2-bfa4-e41b9d77088d`) in `Auto` mode (`data-hls-auto="true"`):

| Scenario | Throttle Condition (`/media/*.ts`) | Observed `hlsAuto` | Selected Resolution Ladder & Loaded Segments |
|---|---|---|---|
| **Phase A — High Bandwidth** | Unthrottled (`0 kbps` cap) | `"true"` | Started on `v0_segment_000.ts`, measured localhost throughput and **upshifted to `1080p`** (`v3_segment_000.ts`..`v3_segment_003.ts`, `data-hls-height="1080"`). |
| **Phase B — Step-Down Bandwidth Starvation** | Started at `2200 kbps` cap -> dropped mid-stream to `550 kbps` cap (`< 998 kbps` `360p` bitrate) | `"true"` | Started on `v0_segment_000.ts`, **upshifted to `480p`** (`v1_segment_000.ts`, `v1_segment_001.ts`, `data-hls-height="480"`); after `550 kbps` cap activated during `v1_segment_002.ts`, `hls.js` EWMA bandwidth estimator **automatically downshifted to `360p`** (`v0_segment_002.ts`, `v0_segment_003.ts`, `data-hls-height="360"`). |

---

## 4. Negative Browser Stream Error Verification (`Sample 4`)

- URL: `http://127.0.0.1:5173/movie/8d5071ed-97c5-41ce-92d5-42b08f6b67dd` (missing `master.m3u8`).
- Network: `GET /media/videos/hls/movie_missing_probe/master.m3u8` -> `404 Not Found`.
- Result: `HlsPlayer` detected `manifestLoadError`, destroyed the failed `Hls` instance cleanly, and rendered visible `[data-testid="hls-playback-error"]` (`role="alert"`) displaying `"Không thể phát luồng video này. Vui lòng thử lại."` with interactive `"Thử lại"` Retry button.
