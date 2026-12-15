import React, { useEffect, useRef, useState } from 'react';
import Hls from 'hls.js';
import Plyr from 'plyr';
import 'plyr/dist/plyr.css';
import { useTranslation } from 'react-i18next';
import type { TFunction } from 'i18next';
import type { SubtitleTrack } from '../models';
import { resolveMediaUrl } from '../config';

const MAX_NETWORK_RETRIES = 2;
const MAX_MEDIA_RETRIES = 1;

function buildPlyrI18n(t: TFunction) {
  return {
    play: t('movies:plyr.play', 'Play'),
    pause: t('movies:plyr.pause', 'Pause'),
    rewind: t('movies:plyr.rewind', 'Rewind {seektime}s'),
    fastForward: t('movies:plyr.fastForward', 'Forward {seektime}s'),
    seek: t('movies:plyr.seek', 'Seek'),
    seekLabel: t('movies:plyr.seekLabel', '{currentTime} of {duration}'),
    currentTime: t('movies:plyr.currentTime', 'Current time'),
    duration: t('movies:plyr.duration', 'Duration'),
    volume: t('movies:plyr.volume', 'Volume'),
    mute: t('movies:plyr.mute', 'Mute'),
    unmute: t('movies:plyr.unmute', 'Unmute'),
    settings: t('movies:plyr.settings', 'Settings'),
    menuBack: t('movies:plyr.menuBack', 'Go back to previous menu'),
    quality: t('movies:plyr.quality', 'Quality'),
    qualityLabel: { 0: t('movies:plyr.auto', 'Auto') },
    speed: t('movies:plyr.speed', 'Playback speed'),
    normal: t('movies:plyr.normal', 'Normal'),
    captions: t('movies:plyr.captions', 'Subtitles'),
    disabled: t('movies:plyr.disabled', 'Off'),
    enabled: t('movies:plyr.enabled', 'On'),
    enableCaptions: t('movies:plyr.enableCaptions', 'Enable subtitles'),
    disableCaptions: t('movies:plyr.disableCaptions', 'Disable subtitles'),
    enterFullscreen: t('movies:plyr.enterFullscreen', 'Fullscreen'),
    exitFullscreen: t('movies:plyr.exitFullscreen', 'Exit fullscreen'),
  };
}

function updateLivePlyrLabels(player: Plyr | null, t: TFunction, isAuto: boolean): void {
  const container = player?.elements?.container;
  if (!container) return;
  const labels = buildPlyrI18n(t);

  const setButtonLabel = (selector: string, text: string) => {
    container.querySelectorAll<HTMLElement>(selector).forEach((el) => {
      el.setAttribute('aria-label', text);
      const tip = el.querySelector<HTMLElement>('.plyr__tooltip, .plyr__sr-only');
      if (tip) tip.textContent = text;
    });
  };

  setButtonLabel('button[data-plyr="rewind"]', labels.rewind.replace('{seektime}', '10'));
  setButtonLabel('button[data-plyr="fast-forward"]', labels.fastForward.replace('{seektime}', '10'));
  setButtonLabel('button[data-plyr="settings"]', labels.settings);
  setButtonLabel('button.plyr__control--overlaid[data-plyr="play"]', labels.play);

  const playBtn = container.querySelector<HTMLElement>('.plyr__controls button[data-plyr="play"]');
  if (playBtn) {
    const pTip = playBtn.querySelector<HTMLElement>('.label--pressed');
    const uTip = playBtn.querySelector<HTMLElement>('.label--not-pressed');
    if (pTip) pTip.textContent = labels.pause;
    if (uTip) uTip.textContent = labels.play;
  }

  const muteBtn = container.querySelector<HTMLElement>('button[data-plyr="mute"]');
  if (muteBtn) {
    const pTip = muteBtn.querySelector<HTMLElement>('.label--pressed');
    const uTip = muteBtn.querySelector<HTMLElement>('.label--not-pressed');
    if (pTip) pTip.textContent = labels.unmute;
    if (uTip) uTip.textContent = labels.mute;
  }

  const fsBtn = container.querySelector<HTMLElement>('button[data-plyr="fullscreen"]');
  if (fsBtn) {
    const pTip = fsBtn.querySelector<HTMLElement>('.label--pressed');
    const uTip = fsBtn.querySelector<HTMLElement>('.label--not-pressed');
    if (pTip) pTip.textContent = labels.exitFullscreen;
    if (uTip) uTip.textContent = labels.enterFullscreen;
  }

  const captionsBtn = container.querySelector<HTMLElement>('button[data-plyr="captions"]');
  if (captionsBtn) {
    const pTip = captionsBtn.querySelector<HTMLElement>('.label--pressed');
    const uTip = captionsBtn.querySelector<HTMLElement>('.label--not-pressed');
    if (pTip) pTip.textContent = labels.disableCaptions;
    if (uTip) uTip.textContent = labels.enableCaptions;
  }

  // Update menu headings & option labels in place via Plyr's settings element refs
  const settingsEls = (
    player.elements as unknown as {
      settings?: {
        buttons?: Record<string, HTMLElement>;
        panels?: Record<string, HTMLElement>;
      };
    }
  )?.settings;

  const captionsBtnSpan = settingsEls?.buttons?.captions?.querySelector('span');
  if (captionsBtnSpan?.firstChild) {
    captionsBtnSpan.firstChild.textContent = labels.captions;
    const valSpan = captionsBtnSpan.querySelector('.plyr__menu__value');
    const captionsActive = (player as unknown as { captions?: { active?: boolean } }).captions?.active;
    if (valSpan && !captionsActive) {
      valSpan.textContent = labels.disabled;
    }
  }

  const qualityBtnSpan = settingsEls?.buttons?.quality?.querySelector('span');
  if (qualityBtnSpan?.firstChild) {
    qualityBtnSpan.firstChild.textContent = labels.quality;
    const valSpan = qualityBtnSpan.querySelector('.plyr__menu__value');
    if (valSpan && isAuto && (player as unknown as { quality?: number }).quality === 0) {
      valSpan.textContent = labels.qualityLabel[0];
    }
  }

  const speedBtnSpan = settingsEls?.buttons?.speed?.querySelector('span');
  if (speedBtnSpan?.firstChild) {
    speedBtnSpan.firstChild.textContent = labels.speed;
    const valSpan = speedBtnSpan.querySelector('.plyr__menu__value');
    if (valSpan && (player as unknown as { speed?: number }).speed === 1) {
      valSpan.textContent = labels.normal;
    }
  }

  const qualityPane = settingsEls?.panels?.quality ?? container.querySelector<HTMLElement>('[id$="-quality"]');
  if (qualityPane) {
    const backSpan = qualityPane.querySelector<HTMLElement>('.plyr__control--back span[aria-hidden="true"]');
    if (backSpan) backSpan.textContent = labels.quality;
    const backSr = qualityPane.querySelector<HTMLElement>('.plyr__control--back .plyr__sr-only');
    if (backSr) backSr.textContent = labels.menuBack;
    const autoOption = qualityPane.querySelector<HTMLElement>('button[role="menuitemradio"][value="0"] span');
    if (autoOption) autoOption.textContent = labels.qualityLabel[0];
  }

  const speedPane = settingsEls?.panels?.speed ?? container.querySelector<HTMLElement>('[id$="-speed"]');
  if (speedPane) {
    const backSpan = speedPane.querySelector<HTMLElement>('.plyr__control--back span[aria-hidden="true"]');
    if (backSpan) backSpan.textContent = labels.speed;
    const backSr = speedPane.querySelector<HTMLElement>('.plyr__control--back .plyr__sr-only');
    if (backSr) backSr.textContent = labels.menuBack;
    const normalOption = speedPane.querySelector<HTMLElement>('button[role="menuitemradio"][value="1"] span');
    if (normalOption) normalOption.textContent = labels.normal;
  }

  const captionsPane = settingsEls?.panels?.captions ?? container.querySelector<HTMLElement>('[id$="-captions"]');
  if (captionsPane) {
    const backSpan = captionsPane.querySelector<HTMLElement>('.plyr__control--back span[aria-hidden="true"]');
    if (backSpan) backSpan.textContent = labels.captions;
    const backSr = captionsPane.querySelector<HTMLElement>('.plyr__control--back .plyr__sr-only');
    if (backSr) backSr.textContent = labels.menuBack;
    const offOption = captionsPane.querySelector<HTMLElement>('button[role="menuitemradio"][value="-1"] span');
    if (offOption) offOption.textContent = labels.disabled;
  }
}

interface HlsPlayerProps {
  src: string;
  poster?: string;
  initialTime?: number;
  subtitles?: SubtitleTrack[];
  onTimeUpdate?: (currentTime: number, duration: number) => void;
  onPause?: (currentTime: number, duration: number) => void;
  onEnded?: (duration: number) => void;
}

const HlsPlayer: React.FC<HlsPlayerProps> = ({
  src,
  poster,
  initialTime = 0,
  subtitles = [],
  onTimeUpdate,
  onPause,
  onEnded,
}) => {
  const videoRef  = useRef<HTMLVideoElement>(null);
  const hlsRef    = useRef<Hls | null>(null);
  const playerRef = useRef<Plyr | null>(null);
  const { t, i18n } = useTranslation(['movies']);
  const [playbackError, setPlaybackError] = useState<string | null>(null);
  const [retryNonce, setRetryNonce] = useState(0);
  const [activeHeight, setActiveHeight] = useState<number>(0);
  const [isAutoMode, setIsAutoMode] = useState<boolean>(true);

  // Stable refs for callback props — lets Effect 1 read the latest callback
  // without listing them as dependencies (which would destroy and re-create
  // the entire HLS + Plyr stack on every parent render).
  const onTimeUpdateRef = useRef(onTimeUpdate);
  const onPauseRef = useRef(onPause);
  const onEndedRef = useRef(onEnded);
  const initialTimeRef = useRef(initialTime);
  const tRef = useRef(t);
  const subtitlesRef = useRef(subtitles);
  const subtitlesKey = subtitles
    .map((s) => `${s.id}|${s.url}|${s.language_code}|${s.label}|${s.is_default}`)
    .join(';');

  // Sync refs in a layout-safe effect (runs after every render).
  useEffect(() => {
    onTimeUpdateRef.current = onTimeUpdate;
    onPauseRef.current = onPause;
    onEndedRef.current = onEnded;
    initialTimeRef.current = initialTime;
    tRef.current = t;
    subtitlesRef.current = subtitles;
  });

  // ─────────────────────────────────────────────────────────────────────────
  // Effect 1 — init HLS + Plyr whenever the stream URL or subtitle tracks change
  // ─────────────────────────────────────────────────────────────────────────
  useEffect(() => {
    const video = videoRef.current;
    if (!video) return;

    const activeSubtitles = subtitlesRef.current;
    const hasSubtitles = activeSubtitles.length > 0;
    const defaultSub = activeSubtitles.find((s) => s.is_default) ?? null;

    // Attach external WebVTT tracks cleanly prior to Plyr initialization
    Array.from(video.querySelectorAll('track')).forEach((tr) => tr.remove());
    let needsCrossOrigin = false;
    for (const sub of activeSubtitles) {
      const resolvedSubUrl = resolveMediaUrl(sub.url) || sub.url;
      if (typeof window !== 'undefined') {
        try {
          const parsedUrl = new URL(resolvedSubUrl, window.location.origin);
          if (parsedUrl.origin !== window.location.origin) {
            needsCrossOrigin = true;
          }
        } catch {
          // Safe fallback for malformed relative paths
        }
      }
      const trackEl = document.createElement('track');
      trackEl.kind = 'subtitles';
      trackEl.src = resolvedSubUrl;
      trackEl.srclang = sub.language_code;
      trackEl.label = sub.label;
      if (sub.is_default) {
        trackEl.default = true;
      }
      video.appendChild(trackEl);
    }
    if (needsCrossOrigin) {
      video.crossOrigin = 'anonymous';
    } else {
      video.removeAttribute('crossorigin');
    }

    const baseControls = [
      'play-large', 'play', 'rewind', 'fast-forward',
      'progress', 'current-time', 'duration',
      'mute', 'volume',
      ...(hasSubtitles ? ['captions'] : []),
      'settings', 'fullscreen',
    ];
    const captionsConfig = hasSubtitles
      ? {
          active: Boolean(defaultSub),
          update: true,
          language: defaultSub?.language_code ?? 'auto',
        }
      : { active: false, update: false };

    // ── STEP 1: Mounted flag ─────────────────────────────────────────────
    // Declared at the very top of the effect so the async MANIFEST_PARSED
    // callback can check whether this effect is still alive before touching
    // any DOM nodes or creating a Plyr instance.
    let isMounted = true;

    // Guard flag: prevents LEVEL_SWITCHED → player.quality setter from
    // triggering onChange, which would set currentLevel again in a loop.
    let levelSwitchInProgress = false;
    let networkRetries = 0;
    let mediaRetries = 0;
    let nativeErrorHandler: (() => void) | null = null;

    setPlaybackError(null);
    setActiveHeight(0);
    setIsAutoMode(true);

    // Tear down any surviving instances from a previous src
    playerRef.current?.destroy();
    playerRef.current = null;
    hlsRef.current?.destroy();
    hlsRef.current = null;

    // ── STEP 2: HLS path ─────────────────────────────────────────────────
    if (Hls.isSupported()) {
      const hls = new Hls({ maxBufferLength: 30, enableWorker: true });
      hlsRef.current = hls;

      // Cache-bust the master playlist URL so the browser never serves a
      // stale old .m3u8 (e.g. one that predates 4K support).
      const cacheBustedSrc = `${src}${src.includes('?') ? '&' : '?'}v=${Date.now()}`;
      hls.loadSource(cacheBustedSrc);
      hls.attachMedia(video);

      // ── STEP 3: Async callback with isMounted guard ───────────────────
      hls.on(Hls.Events.MANIFEST_PARSED, (_event, data) => {
        // CRITICAL: If cleanup already ran, bail out immediately.
        // This prevents the zombie-Plyr race condition entirely.
        if (!isMounted) return;

        networkRetries = 0;
        setPlaybackError(null);

        // ── STEP 4: Build quality list, then init Plyr ───────────────────
        // De-duplicate heights and sort descending (e.g. [2160, 1440, 1080, 720, 480, 360])
        const heights = Array.from(
          new Set(
            data.levels
              .map((lvl) => lvl.height)
              .filter((h): h is number => Boolean(h))
          )
        ).sort((a, b) => b - a);

        if (import.meta.env.DEV) {
          console.debug('[HLS] Manifest parsed — levels:', data.levels.map(l => `${l.width}x${l.height}`));
          console.debug('[HLS] Quality menu will show:', [0, ...heights]);
        }

        const qualityOptions = [0, ...heights]; // 0 = Auto

        const player = new Plyr(video, {
          controls: baseControls,
          settings: hasSubtitles ? ['captions', 'quality', 'speed'] : ['quality', 'speed'],
          captions: captionsConfig,
          hideControls: true,
          clickToPlay: true,
          storage: { enabled: false },
          keyboard: { focused: true, global: true },
          quality: {
            default: 0,              // start on Auto
            options: qualityOptions, // dynamic from manifest
            forced: true,
            // Called by Plyr when the user picks a resolution in the menu.
            //
            // CRITICAL: This is ALSO called when we set player.quality in
            // the LEVEL_SWITCHED handler below. The levelSwitchInProgress
            // guard prevents that from turning into an infinite loop.
            onChange: (selectedQuality: number) => {
              // If this call was triggered by our own LEVEL_SWITCHED handler
              // updating the Plyr badge, ignore it — the level is already set.
              if (levelSwitchInProgress) return;

              const hlsInstance = hlsRef.current;
              const vid = videoRef.current;
              if (!hlsInstance || !vid) return;

              // Capture play state BEFORE the switch
              const wasPlaying = !vid.paused && !vid.ended;

              if (selectedQuality === 0) {
                // Auto ABR
                hlsInstance.currentLevel = -1;
                if (isMounted) setIsAutoMode(true);
              } else {
                const idx = hlsInstance.levels.findIndex(
                  (lvl) => lvl.height === selectedQuality,
                );
                if (idx >= 0) {
                  hlsInstance.currentLevel = idx;
                  if (isMounted) {
                    setIsAutoMode(false);
                    setActiveHeight(selectedQuality);
                  }
                }
              }

              // DO NOT call hls.startLoad() here — hls.js already handles
              // segment loading internally when currentLevel changes.
              // Calling startLoad() interferes with the level-switch state
              // machine and can cause buffer stalls.

              // Resume playback if needed. requestAnimationFrame ensures the
              // browser has processed the level change before we nudge play.
              if (wasPlaying) {
                requestAnimationFrame(() => {
                  vid.play().catch(() => {
                    // Browser may reject play() without user gesture — safe to ignore
                  });
                });
              }
            },
          },
          // Robust fullscreen: fallback keeps controls alive when the browser
          // remounts the video element into the fullscreen stacking context
          fullscreen: {
            enabled:   true,
            fallback:  true,   // CSS pseudo-fullscreen if native API fails
            iosNative: true,   // use iOS native FS instead of pseudo-FS
          },
          i18n: buildPlyrI18n(tRef.current),
        });

        playerRef.current = player;

        // Keep the Plyr quality badge in sync with hls.js ABR decisions.
        //
        // When hls.js finishes switching to a new level (either from user
        // selection or ABR), update Plyr's displayed quality label.
        //
        // The levelSwitchInProgress flag prevents the circular loop:
        //   LEVEL_SWITCHED → set player.quality → Plyr calls onChange
        //   → onChange sets currentLevel → triggers another LEVEL_SWITCHED
        hls.on(Hls.Events.LEVEL_SWITCHED, (_ev, { level }) => {
          if (!playerRef.current || !hlsRef.current) return;
          const activeHeight = hlsRef.current.levels[level]?.height ?? 0;

          if (isMounted) {
            setActiveHeight(activeHeight);
            const autoEnabled =
              typeof hlsRef.current.autoLevelEnabled === 'boolean'
                ? hlsRef.current.autoLevelEnabled
                : hlsRef.current.currentLevel === -1;
            setIsAutoMode(autoEnabled);
          }

          if (import.meta.env.DEV) {
            console.debug('[HLS] Level switched to:', level, `(${activeHeight}p)`);
          }

          // Set flag BEFORE touching player.quality to block the onChange callback
          levelSwitchInProgress = true;
          try {
            (playerRef.current as unknown as { quality: number }).quality =
              activeHeight;
          } catch {
            // Plyr teardown may race this callback — safe to ignore
          }
          levelSwitchInProgress = false;
        });

        // Seek to resume position once the manifest is ready
        if (initialTimeRef.current > 0) {
          video.currentTime = initialTimeRef.current;
          if (import.meta.env.DEV) {
            console.debug('[watch-progress] resume applied', {
              appliedPosition: initialTimeRef.current,
            });
          }
        }
      });

      // Reset network retry counter once fragments load cleanly
      hls.on(Hls.Events.FRAG_LOADED, () => {
        networkRetries = 0;
      });

      // Bounded fatal HLS error recovery
      hls.on(Hls.Events.ERROR, (_event, data) => {
        if (import.meta.env.DEV) {
          console.debug('[HLS] Error:', data.type, data.details, 'fatal:', data.fatal);
        }
        if (!data.fatal) return;

        const vid = videoRef.current;

        if (data.type === Hls.ErrorTypes.MEDIA_ERROR && mediaRetries < MAX_MEDIA_RETRIES) {
          mediaRetries += 1;
          hls.recoverMediaError();
          // After recovery, resume playback if the video was playing
          if (vid && !vid.paused) {
            vid.play().catch(() => {});
          }
          return;
        }

        const isManifestFatal =
          data.details === Hls.ErrorDetails.MANIFEST_LOAD_ERROR ||
          data.details === Hls.ErrorDetails.MANIFEST_LOAD_TIMEOUT ||
          data.details === Hls.ErrorDetails.MANIFEST_PARSING_ERROR;

        if (
          data.type === Hls.ErrorTypes.NETWORK_ERROR &&
          !isManifestFatal &&
          networkRetries < MAX_NETWORK_RETRIES
        ) {
          networkRetries += 1;
          hls.startLoad(vid?.currentTime ?? 0);
          return;
        }

        // Unrecoverable or exhausted retries — destroy instance and surface error UI
        if (isMounted) {
          setPlaybackError(
            tRef.current(
              'movies:plyr.playbackError',
              'Unable to play this video stream. Please try again.',
            ),
          );
        }
        hls.destroy();
        if (hlsRef.current === hls) {
          hlsRef.current = null;
        }
      });

    } else if (video.canPlayType('application/vnd.apple.mpegurl')) {
      // iOS Safari — native HLS, Plyr without quality API
      video.src = src;
      const player = new Plyr(video, {
        controls: baseControls,
        settings: hasSubtitles ? ['captions', 'speed'] : ['speed'],
        captions: captionsConfig,
        fullscreen: { enabled: true, fallback: true, iosNative: true },
        i18n: buildPlyrI18n(tRef.current),
      });
      playerRef.current = player;
      video.addEventListener('loadedmetadata', () => {
        if (initialTimeRef.current > 0) video.currentTime = initialTimeRef.current;
      }, { once: true });
      nativeErrorHandler = () => {
        if (isMounted) {
          setPlaybackError(
            tRef.current(
              'movies:plyr.playbackError',
              'Unable to play this video stream. Please try again.',
            ),
          );
        }
      };
      video.addEventListener('error', nativeErrorHandler);
    } else {
      setPlaybackError(
        tRef.current(
          'movies:plyr.playbackError',
          'Unable to play this video stream. Please try again.',
        ),
      );
    }

    // Native video event listeners — attached to the <video> element directly
    // so they survive any internal Plyr DOM operations.
    let tuCount = 0;
    const handleTimeUpdate = () => {
      const ct = video.currentTime;
      const dur = video.duration || 0;
      // Log every ~60th timeupdate (~once per 15s at 4Hz) to avoid flooding
      if (import.meta.env.DEV && tuCount % 60 === 0) {
        console.debug('[watch-progress] video event', {
          event: 'timeupdate', movieSrc: src.split('/').pop(),
          currentTime: ct, duration: dur,
          paused: video.paused, readyState: video.readyState,
        });
      }
      tuCount++;
      onTimeUpdateRef.current?.(ct, dur);
    };
    const handlePause = () => {
      if (import.meta.env.DEV) {
        console.debug('[watch-progress] video event', {
          event: 'pause', currentTime: video.currentTime,
          duration: video.duration || 0,
        });
      }
      onPauseRef.current?.(video.currentTime, video.duration || 0);
    };
    const handleEnded = () => {
      if (import.meta.env.DEV) {
        console.debug('[watch-progress] video event', {
          event: 'ended', duration: video.duration || 0,
        });
      }
      onEndedRef.current?.(video.duration || 0);
    };

    // Sliding Session: signal user activity while video is playing.
    // The custom event is picked up by useAutoRefreshSession to prevent
    // the JWT from expiring during a long viewing session.
    const handlePlaying = () => {
      window.dispatchEvent(new Event('video-play-activity'));
    };

    video.addEventListener('timeupdate', handleTimeUpdate);
    video.addEventListener('pause',      handlePause);
    video.addEventListener('ended',      handleEnded);
    video.addEventListener('playing',    handlePlaying);

    // ── STEP 5: Cleanup ──────────────────────────────────────────────────
    // isMounted = false MUST be the very first line so the async
    // MANIFEST_PARSED callback sees it before anything else is torn down.
    return () => {
      isMounted = false;                        // ← kills the zombie callback
      video.removeEventListener('timeupdate', handleTimeUpdate);
      video.removeEventListener('pause',      handlePause);
      video.removeEventListener('ended',      handleEnded);
      video.removeEventListener('playing',    handlePlaying);
      if (nativeErrorHandler) {
        video.removeEventListener('error', nativeErrorHandler);
      }
      playerRef.current?.destroy();
      playerRef.current = null;
      hlsRef.current?.destroy();
      hlsRef.current = null;
      Array.from(video.querySelectorAll('track')).forEach((tr) => tr.remove());
      video.removeAttribute('crossorigin');
    };
  }, [src, retryNonce, subtitlesKey]); // re-init on stream URL, explicit retry, or subtitle track metadata change

  // ─────────────────────────────────────────────────────────────────────────
  // Effect 3 — Fullscreen bottom-edge event forwarding
  //
  // Problem: When the cursor hits the absolute bottom pixel of the monitor
  // in fullscreen, the browser stops firing mousemove on the .plyr container
  // (treats it as mouseleave).  Plyr's internal idle timer expires and it
  // hides the controls.
  //
  // Fix: Listen for mousemove on `window` (always receives events, even at
  // screen edges).  If we're in fullscreen AND the cursor is within the
  // bottom 30px, dispatch a synthetic mousemove directly onto the Plyr
  // container.  This resets Plyr's 3s auto-hide timer naturally, without
  // overriding any config or fighting its internal state machine.
  // ─────────────────────────────────────────────────────────────────────────
  useEffect(() => {
    const EDGE_THRESHOLD = 30;

    const handleWindowMouseMove = (e: MouseEvent) => {
      // Only act when in fullscreen
      if (!document.fullscreenElement) return;

      // Only act when cursor is at the bottom edge
      if (window.innerHeight - e.clientY > EDGE_THRESHOLD) return;

      // Forward the event to the Plyr container so its internal timer resets
      const plyrContainer = playerRef.current?.elements?.container;
      if (plyrContainer) {
        plyrContainer.dispatchEvent(new MouseEvent('mousemove', {
          bubbles: true,
          clientX: e.clientX,
          clientY: e.clientY,
        }));
      }
    };

    window.addEventListener('mousemove', handleWindowMouseMove);
    return () => window.removeEventListener('mousemove', handleWindowMouseMove);
  }, []);

  // ─────────────────────────────────────────────────────────────────────────
  // Effect 4 — update Plyr UI labels in place when language changes
  // without destroying Hls or Plyr or resetting playback position.
  // ─────────────────────────────────────────────────────────────────────────
  useEffect(() => {
    const player = playerRef.current;
    if (!player) return;
    updateLivePlyrLabels(player, t, isAutoMode);
  }, [i18n.language, isAutoMode, t]);

  // ─────────────────────────────────────────────────────────────────────────
  // Effect 2 — seek when parent updates initialTime (user clicks "Resume")
  // Runs independently so the player is never destroyed just because
  // the user chose a resume position.
  // ─────────────────────────────────────────────────────────────────────────
  useEffect(() => {
    const video = videoRef.current;
    if (!video || initialTime <= 0) return;
    // readyState >= HAVE_METADATA means the seek is safe
    if (video.readyState >= HTMLMediaElement.HAVE_METADATA) {
      video.currentTime = initialTime;
    }
    // If not ready yet, MANIFEST_PARSED handler in Effect 1 covers it
  }, [initialTime]);

  return (
    <div
      className="hls-player-inner"
      data-hls-height={activeHeight}
      data-hls-auto={String(isAutoMode)}
    >
      {/*
        This <video> element must NEVER be conditionally rendered or given a
        changing key — Plyr binds directly to this DOM node and re-mounting
        it would silently detach all event listeners.
      */}
      <video ref={videoRef} poster={poster} />
      {playbackError && (
        <div
          role="alert"
          data-testid="hls-playback-error"
          className="hls-player-error"
        >
          <p className="hls-player-error__message">{playbackError}</p>
          <button
            type="button"
            className="hls-player-error__retry"
            onClick={() => setRetryNonce((n) => n + 1)}
          >
            {t('movies:plyr.retry', 'Retry')}
          </button>
        </div>
      )}
    </div>
  );
};

export default HlsPlayer;
