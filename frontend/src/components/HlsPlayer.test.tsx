/**
 * HlsPlayer unit/component tests (jsdom with mocked hls.js & Plyr).
 *
 * NOTE: These mocked component tests verify React lifecycle, Plyr/hls.js
 * integration wiring, error-recovery state transitions, and DOM/callback
 * behavior in jsdom. They do NOT prove real browser media decoding or adaptive
 * bitrate switching — real playback is verified separately in Chrome E2E.
 */
import { act, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

type EventHandler = (event: string, data?: unknown) => void;

interface MockHlsInstance {
  config: Record<string, unknown>;
  levels: Array<{ width: number; height: number; bitrate?: number }>;
  currentLevel: number;
  autoLevelEnabled: boolean;
  loadSource: ReturnType<typeof vi.fn>;
  attachMedia: ReturnType<typeof vi.fn>;
  startLoad: ReturnType<typeof vi.fn>;
  recoverMediaError: ReturnType<typeof vi.fn>;
  destroy: ReturnType<typeof vi.fn>;
  emit: (event: string, data?: unknown) => void;
}

interface MockPlyrOptions {
  quality?: {
    default: number;
    options: number[];
    forced?: boolean;
    onChange?: (selectedQuality: number) => void;
  };
  storage?: {
    enabled: boolean;
  };
  [key: string]: unknown;
}

interface MockPlyrInstance {
  media: HTMLMediaElement;
  options: MockPlyrOptions;
  elements: { container: HTMLElement };
  destroy: ReturnType<typeof vi.fn>;
  quality: number;
}

const hlsMockState = vi.hoisted(() => ({
  isSupported: true,
  instances: [] as MockHlsInstance[],
}));

const plyrMockState = vi.hoisted(() => ({
  instances: [] as MockPlyrInstance[],
}));

vi.mock('hls.js', () => {
  class MockHls {
    static isSupported() {
      return hlsMockState.isSupported;
    }

    static Events = {
      MANIFEST_PARSED: 'hlsManifestParsed',
      LEVEL_SWITCHED: 'hlsLevelSwitched',
      FRAG_LOADED: 'hlsFragLoaded',
      ERROR: 'hlsError',
    };

    static ErrorTypes = {
      NETWORK_ERROR: 'networkError',
      MEDIA_ERROR: 'mediaError',
      OTHER_ERROR: 'otherError',
    };

    static ErrorDetails = {
      MANIFEST_LOAD_ERROR: 'manifestLoadError',
      MANIFEST_LOAD_TIMEOUT: 'manifestLoadTimeout',
      MANIFEST_PARSING_ERROR: 'manifestParsingError',
      FRAG_LOAD_ERROR: 'fragLoadError',
    };

    config: Record<string, unknown>;
    handlers: Record<string, EventHandler[]> = {};
    levels: Array<{ width: number; height: number; bitrate?: number }> = [];
    currentLevel = -1;
    autoLevelEnabled = true;
    loadSource = vi.fn();
    attachMedia = vi.fn();
    startLoad = vi.fn();
    recoverMediaError = vi.fn();
    destroy = vi.fn();

    constructor(config: Record<string, unknown> = {}) {
      this.config = config;
      hlsMockState.instances.push(this);
    }

    on(event: string, cb: EventHandler) {
      this.handlers[event] = this.handlers[event] || [];
      this.handlers[event].push(cb);
    }

    emit(event: string, data?: unknown) {
      for (const cb of this.handlers[event] || []) {
        cb(event, data);
      }
    }
  }

  return { default: MockHls };
});

vi.mock('plyr', () => {
  class MockPlyr {
    media: HTMLMediaElement;
    options: MockPlyrOptions;
    elements: { container: HTMLElement };
    destroy = vi.fn();
    private _quality = 0;

    constructor(media: HTMLMediaElement, options: MockPlyrOptions = {}) {
      this.media = media;
      this.options = options;
      const container = document.createElement('div');
      container.className = 'plyr';
      this.elements = { container };
      plyrMockState.instances.push(this);
    }

    get quality() {
      return this._quality;
    }

    set quality(val: number) {
      this._quality = val;
      if (this.options?.quality?.onChange) {
        this.options.quality.onChange(val);
      }
    }
  }

  return { default: MockPlyr };
});

vi.mock('plyr/dist/plyr.css', () => ({}));

import HlsPlayer from './HlsPlayer';

const SAMPLE_LEVELS = [
  { width: 640, height: 360, bitrate: 800_000 },
  { width: 854, height: 480, bitrate: 1_200_000 },
  { width: 1280, height: 720, bitrate: 2_800_000 },
  { width: 1920, height: 1080, bitrate: 5_000_000 },
  { width: 1920, height: 1080, bitrate: 5_000_000 }, // duplicate height checks dedup
];

describe('HlsPlayer component tests (mocked media APIs)', () => {
  beforeEach(() => {
    hlsMockState.isSupported = true;
    hlsMockState.instances = [];
    plyrMockState.instances = [];
    vi.restoreAllMocks();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('initializes video element and hls.js with expected configuration & cache-busted manifest', () => {
    const { container } = render(
      <HlsPlayer src="/media/videos/hls/movie_1/master.m3u8" poster="/poster.jpg" />,
    );

    const video = container.querySelector('video') as HTMLVideoElement;
    expect(video).toBeInTheDocument();
    expect(video.getAttribute('poster')).toBe('/poster.jpg');
    expect(hlsMockState.instances).toHaveLength(1);

    const hls = hlsMockState.instances[0];
    expect(hls.config).toEqual({ maxBufferLength: 30, enableWorker: true });
    expect(hls.loadSource).toHaveBeenCalledTimes(1);
    expect(hls.loadSource.mock.calls[0][0]).toMatch(
      /^\/media\/videos\/hls\/movie_1\/master\.m3u8\?v=\d+$/,
    );
    expect(hls.attachMedia).toHaveBeenCalledWith(video);
  });

  it('appends cache-buster cleanly when src already contains query parameters', () => {
    render(<HlsPlayer src="/media/videos/hls/movie_1/master.m3u8?token=abc" />);
    const hls = hlsMockState.instances[0];
    expect(hls.loadSource.mock.calls[0][0]).toMatch(
      /^\/media\/videos\/hls\/movie_1\/master\.m3u8\?token=abc&v=\d+$/,
    );
  });

  it('uses native HLS fallback when hls.js is unsupported and browser supports application/vnd.apple.mpegurl', () => {
    hlsMockState.isSupported = false;
    const canPlaySpy = vi
      .spyOn(HTMLMediaElement.prototype, 'canPlayType')
      .mockImplementation((mime: string) =>
        mime === 'application/vnd.apple.mpegurl' ? 'maybe' : '',
      );

    const { container } = render(
      <HlsPlayer src="/media/videos/hls/movie_native/master.m3u8" initialTime={19.5} />,
    );

    expect(canPlaySpy).toHaveBeenCalledWith('application/vnd.apple.mpegurl');
    expect(hlsMockState.instances).toHaveLength(0);
    expect(plyrMockState.instances).toHaveLength(1);

    const video = container.querySelector('video') as HTMLVideoElement;
    expect(video.src).toContain('/media/videos/hls/movie_native/master.m3u8');

    act(() => {
      video.dispatchEvent(new Event('loadedmetadata'));
    });
    expect(video.currentTime).toBe(19.5);
  });

  it('displays sorted deduplicated quality levels on MANIFEST_PARSED and handles manual vs Auto selection', () => {
    const { container } = render(<HlsPlayer src="/media/videos/hls/movie_1/master.m3u8" />);
    const hls = hlsMockState.instances[0];
    hls.levels = SAMPLE_LEVELS.slice(0, 4);

    act(() => {
      hls.emit('hlsManifestParsed', { levels: SAMPLE_LEVELS });
    });

    expect(plyrMockState.instances).toHaveLength(1);
    const plyr = plyrMockState.instances[0];
    const qualityCfg = plyr.options.quality!;
    expect(qualityCfg.options).toEqual([0, 1080, 720, 480, 360]);
    expect(qualityCfg.default).toBe(0);
    expect(plyr.options.storage).toEqual({ enabled: false });

    const wrapper = container.querySelector('.hls-player-inner') as HTMLElement;
    expect(wrapper.getAttribute('data-hls-auto')).toBe('true');

    // Manual quality change to 720p
    act(() => {
      qualityCfg.onChange?.(720);
    });
    expect(hls.currentLevel).toBe(2);
    expect(wrapper.getAttribute('data-hls-auto')).toBe('false');
    expect(wrapper.getAttribute('data-hls-height')).toBe('720');

    // Switch back to Auto (0)
    act(() => {
      qualityCfg.onChange?.(0);
    });
    expect(hls.currentLevel).toBe(-1);
    expect(wrapper.getAttribute('data-hls-auto')).toBe('true');
  });

  it('synchronizes LEVEL_SWITCHED badge without re-entering onChange loop', () => {
    const { container } = render(<HlsPlayer src="/media/videos/hls/movie_1/master.m3u8" />);
    const hls = hlsMockState.instances[0];
    hls.levels = SAMPLE_LEVELS.slice(0, 4);

    act(() => {
      hls.emit('hlsManifestParsed', { levels: hls.levels });
    });

    const plyr = plyrMockState.instances[0];
    hls.currentLevel = 99; // sentinel to verify onChange is guarded

    act(() => {
      hls.autoLevelEnabled = true;
      hls.emit('hlsLevelSwitched', { level: 1 }); // 480p
    });

    expect(plyr.quality).toBe(480);
    expect(hls.currentLevel).toBe(99);
    const wrapper = container.querySelector('.hls-player-inner') as HTMLElement;
    expect(wrapper.getAttribute('data-hls-height')).toBe('480');
    expect(wrapper.getAttribute('data-hls-auto')).toBe('true');
  });

  it('applies initialTime on manifest parse and when updated after metadata loads without destroying instances', () => {
    const { container, rerender } = render(
      <HlsPlayer src="/media/videos/hls/movie_1/master.m3u8" initialTime={12} />,
    );
    const video = container.querySelector('video') as HTMLVideoElement;
    const hls = hlsMockState.instances[0];
    hls.levels = SAMPLE_LEVELS.slice(0, 2);

    act(() => {
      hls.emit('hlsManifestParsed', { levels: hls.levels });
    });
    expect(video.currentTime).toBe(12);

    Object.defineProperty(video, 'readyState', {
      configurable: true,
      get: () => HTMLMediaElement.HAVE_FUTURE_DATA,
    });

    rerender(<HlsPlayer src="/media/videos/hls/movie_1/master.m3u8" initialTime={27.5} />);
    expect(video.currentTime).toBe(27.5);
    expect(hls.destroy).not.toHaveBeenCalled();
    expect(hlsMockState.instances).toHaveLength(1);
  });

  it('attempts bounded recovery on recoverable network errors and shows error UI with Retry after exhaustion', () => {
    render(<HlsPlayer src="/media/videos/hls/movie_1/master.m3u8" />);
    const hls = hlsMockState.instances[0];

    // Retry 1 & 2 succeed cleanly without error overlay
    act(() => {
      hls.emit('hlsError', { fatal: true, type: 'networkError', details: 'fragLoadError' });
      hls.emit('hlsError', { fatal: true, type: 'networkError', details: 'fragLoadError' });
    });
    expect(hls.startLoad).toHaveBeenCalledTimes(2);
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();

    // Retry 3 exceeds cap -> destroys Hls and displays user-facing error + Retry button
    act(() => {
      hls.emit('hlsError', { fatal: true, type: 'networkError', details: 'fragLoadError' });
    });
    expect(hls.destroy).toHaveBeenCalledTimes(1);
    const alert = screen.getByRole('alert');
    expect(alert).toHaveTextContent('Unable to play this video stream. Please try again.');

    const retryBtn = screen.getByRole('button', { name: 'Retry' });
    fireEvent.click(retryBtn);

    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    expect(hlsMockState.instances).toHaveLength(2);
  });

  it('surfaces error banner immediately on unrecoverable manifestLoadError without calling startLoad', () => {
    render(<HlsPlayer src="/media/videos/hls/movie_missing/master.m3u8" />);
    const hls = hlsMockState.instances[0];

    act(() => {
      hls.emit('hlsError', { fatal: true, type: 'networkError', details: 'manifestLoadError' });
    });

    expect(hls.startLoad).not.toHaveBeenCalled();
    expect(hls.destroy).toHaveBeenCalledTimes(1);
    expect(screen.getByRole('alert')).toHaveTextContent(
      'Unable to play this video stream. Please try again.',
    );
  });

  it('recovers once on fatal MEDIA_ERROR and displays user-facing error on second fatal MEDIA_ERROR', () => {
    render(<HlsPlayer src="/media/videos/hls/movie_1/master.m3u8" />);
    const hls = hlsMockState.instances[0];

    act(() => {
      hls.emit('hlsError', { fatal: true, type: 'mediaError', details: 'bufferAppendError' });
    });
    expect(hls.recoverMediaError).toHaveBeenCalledTimes(1);
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();

    act(() => {
      hls.emit('hlsError', { fatal: true, type: 'mediaError', details: 'bufferAppendError' });
    });
    expect(hls.destroy).toHaveBeenCalledTimes(1);
    expect(screen.getByRole('alert')).toBeInTheDocument();
  });

  it('cleans up Hls, Plyr, and event listeners on unmount and ignores late MANIFEST_PARSED callbacks', () => {
    const { container, unmount } = render(
      <HlsPlayer src="/media/videos/hls/movie_1/master.m3u8" />,
    );
    const video = container.querySelector('video') as HTMLVideoElement;
    const removeVideoListenerSpy = vi.spyOn(video, 'removeEventListener');
    const removeWindowListenerSpy = vi.spyOn(window, 'removeEventListener');

    const hls = hlsMockState.instances[0];
    hls.levels = SAMPLE_LEVELS.slice(0, 2);
    act(() => {
      hls.emit('hlsManifestParsed', { levels: hls.levels });
    });
    const plyr = plyrMockState.instances[0];

    unmount();

    expect(plyr.destroy).toHaveBeenCalledTimes(1);
    expect(hls.destroy).toHaveBeenCalledTimes(1);
    expect(removeVideoListenerSpy.mock.calls.map((c) => c[0])).toEqual(
      expect.arrayContaining(['timeupdate', 'pause', 'ended', 'playing']),
    );
    expect(removeWindowListenerSpy).toHaveBeenCalledWith('mousemove', expect.any(Function));

    // Late manifest event must not allocate a zombie Plyr after unmount
    act(() => {
      hls.emit('hlsManifestParsed', { levels: hls.levels });
    });
    expect(plyrMockState.instances).toHaveLength(1);
  });

  it('destroys previous Hls & Plyr instances and initializes new stream when src changes', () => {
    const { rerender } = render(<HlsPlayer src="/media/videos/hls/movie_1/master.m3u8" />);
    const firstHls = hlsMockState.instances[0];
    firstHls.levels = SAMPLE_LEVELS.slice(0, 2);

    act(() => {
      firstHls.emit('hlsManifestParsed', { levels: firstHls.levels });
    });
    const firstPlyr = plyrMockState.instances[0];

    rerender(<HlsPlayer src="/media/videos/hls/movie_2/master.m3u8" />);

    expect(firstPlyr.destroy).toHaveBeenCalledTimes(1);
    expect(firstHls.destroy).toHaveBeenCalledTimes(1);
    expect(hlsMockState.instances).toHaveLength(2);
    expect(hlsMockState.instances[1].loadSource.mock.calls[0][0]).toMatch(
      /^\/media\/videos\/hls\/movie_2\/master\.m3u8\?v=\d+$/,
    );
  });

  it('invokes watch progress callbacks (onTimeUpdate, onPause, onEnded) and sliding-session event', () => {
    const onTimeUpdate = vi.fn();
    const onPause = vi.fn();
    const onEnded = vi.fn();
    const activityListener = vi.fn();
    window.addEventListener('video-play-activity', activityListener);

    const { container } = render(
      <HlsPlayer
        src="/media/videos/hls/movie_1/master.m3u8"
        onTimeUpdate={onTimeUpdate}
        onPause={onPause}
        onEnded={onEnded}
      />,
    );
    const video = container.querySelector('video') as HTMLVideoElement;
    Object.defineProperty(video, 'duration', { configurable: true, get: () => 40 });
    video.currentTime = 16.25;

    act(() => {
      video.dispatchEvent(new Event('playing'));
      video.dispatchEvent(new Event('timeupdate'));
      video.dispatchEvent(new Event('pause'));
      video.dispatchEvent(new Event('ended'));
    });

    window.removeEventListener('video-play-activity', activityListener);

    expect(activityListener).toHaveBeenCalledTimes(1);
    expect(onTimeUpdate).toHaveBeenCalledWith(16.25, 40);
    expect(onPause).toHaveBeenCalledWith(16.25, 40);
    expect(onEnded).toHaveBeenCalledWith(40);
  });

  it('configures localized Plyr labels and omits captions control when subtitles are unsupported (UI-T26)', () => {
    render(<HlsPlayer src="/media/videos/hls/movie_1/master.m3u8" />);
    const hls = hlsMockState.instances[0];
    hls.levels = SAMPLE_LEVELS.slice(0, 2);

    act(() => {
      hls.emit('hlsManifestParsed', { levels: hls.levels });
    });

    const plyr = plyrMockState.instances[0];
    const controls = plyr.options.controls as string[];
    const settings = plyr.options.settings as string[];
    const i18nOpts = plyr.options.i18n as Record<string, unknown>;

    expect(controls).not.toContain('captions');
    expect(settings).not.toContain('captions');
    expect(i18nOpts).toMatchObject({
      quality: 'Quality',
      speed: 'Playback speed',
      normal: 'Normal',
      captions: 'Subtitles',
      disabled: 'Off',
      enterFullscreen: 'Fullscreen',
    });
  });

  it('does not destroy or re-init Hls or Plyr on re-render (UI-T12)', () => {
    const { rerender } = render(<HlsPlayer src="/media/videos/hls/movie_1/master.m3u8" />);
    const hls = hlsMockState.instances[0];
    hls.levels = SAMPLE_LEVELS.slice(0, 2);

    act(() => {
      hls.emit('hlsManifestParsed', { levels: hls.levels });
    });
    const plyr = plyrMockState.instances[0];

    rerender(<HlsPlayer src="/media/videos/hls/movie_1/master.m3u8" poster="/new-poster.jpg" />);

    expect(hls.destroy).not.toHaveBeenCalled();
    expect(plyr.destroy).not.toHaveBeenCalled();
    expect(hlsMockState.instances).toHaveLength(1);
    expect(plyrMockState.instances).toHaveLength(1);
  });

  it('attaches WebVTT <track> elements, enables Plyr captions when tracks exist, and cleans up on unmount (FG-D02..D13)', () => {
    const subs = [
      {
        id: 'sub-vi',
        language_code: 'vi',
        label: 'Tiếng Việt',
        url: '/api/v1/movies/m1/subtitles/sub-vi/file?v=1',
        is_default: true,
      },
      {
        id: 'sub-en',
        language_code: 'en',
        label: 'English',
        url: '/api/v1/movies/m1/subtitles/sub-en/file?v=2',
        is_default: false,
      },
    ];

    const { container, unmount } = render(
      <HlsPlayer src="/media/videos/hls/movie_1/master.m3u8" subtitles={subs} />,
    );
    const hls = hlsMockState.instances[0];
    hls.levels = SAMPLE_LEVELS.slice(0, 2);

    act(() => {
      hls.emit('hlsManifestParsed', { levels: hls.levels });
    });

    const tracks = container.querySelectorAll('video track');
    expect(tracks).toHaveLength(2);
    expect(tracks[0]).toHaveAttribute('kind', 'subtitles');
    expect(tracks[0]).toHaveAttribute('srclang', 'vi');
    expect(tracks[0]).toHaveAttribute('label', 'Tiếng Việt');
    expect((tracks[0] as HTMLTrackElement).default).toBe(true);
    expect(tracks[1]).toHaveAttribute('srclang', 'en');
    expect((tracks[1] as HTMLTrackElement).default).toBe(false);

    const plyr = plyrMockState.instances[0];
    expect(plyr.options.controls).toContain('captions');
    expect(plyr.options.settings).toContain('captions');
    expect(plyr.options.captions).toMatchObject({
      active: true,
      update: true,
      language: 'vi',
    });

    const video = container.querySelector('video') as HTMLVideoElement;
    expect(video.hasAttribute('crossorigin')).toBe(false);

    unmount();
    expect(video.querySelectorAll('track')).toHaveLength(0);
  });

  it('sets crossorigin="anonymous" when subtitle URL resolves cross-origin and keeps captions Off when none default', () => {
    const subs = [
      {
        id: 'sub-ext',
        language_code: 'en',
        label: 'English',
        url: 'https://cdn.example.com/subtitles/en.vtt',
        is_default: false,
      },
    ];

    const { container } = render(
      <HlsPlayer src="/media/videos/hls/movie_1/master.m3u8" subtitles={subs} />,
    );
    const hls = hlsMockState.instances[0];
    hls.levels = SAMPLE_LEVELS.slice(0, 1);

    act(() => {
      hls.emit('hlsManifestParsed', { levels: hls.levels });
    });

    const video = container.querySelector('video') as HTMLVideoElement;
    expect(video.getAttribute('crossorigin')).toBe('anonymous');
    expect(plyrMockState.instances[0].options.captions).toMatchObject({
      active: false,
      update: true,
      language: 'auto',
    });
  });
});
