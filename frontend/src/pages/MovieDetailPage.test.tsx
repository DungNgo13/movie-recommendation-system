import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';

/**
 * Tests for Movie Detail page DOM structure.
 *
 * Verifies that the movie banner, player, metadata, and ratings are
 * correctly positioned as siblings — not nested inside the banner.
 * This prevents the absolutely-positioned banner background from
 * expanding to the height of the full page content.
 */

// ── Mocks ─────────────────────────────────────────────────────────────

// Mock react-router-dom
let mockMovieId = 'movie-1';
const mockNavigate = vi.fn();
vi.mock('react-router-dom', async () => {
  const actual = await vi.importActual('react-router-dom');
  return {
    ...actual,
    useParams: () => ({ id: mockMovieId }),
    useNavigate: () => mockNavigate,
  };
});

// Mock useAuth — mutable so metadata tests can set an authenticated user
let mockUser: { email: string } | null = null;
vi.mock('../hooks/useAuthHook', () => ({
  useAuth: () => ({ user: mockUser, refreshUser: vi.fn() }),
}));

// Mock useFavorites
let mockFavoriteIds: string[] = [];
const mockToggleFavorite = vi.fn();
vi.mock('../hooks/useFavorites', () => ({
  useFavorites: () => ({
    favoriteIds: mockFavoriteIds,
    isFavorite: (id: string) => mockFavoriteIds.includes(id),
    toggleFavorite: mockToggleFavorite,
    loading: false,
  }),
}));

// Mock services
vi.mock('../services/movieService', () => ({
  getMovieById: vi.fn(),
  getMoviesByMetadata: vi.fn(),
}));

const mockGetPublicSubtitles = vi.fn().mockResolvedValue([]);
vi.mock('../services/subtitleService', () => ({
  getPublicSubtitles: (...args: unknown[]) => mockGetPublicSubtitles(...args),
}));

vi.mock('../services/ratingService', () => ({
  getMyRating: vi.fn().mockResolvedValue(null),
  rateMovie: vi.fn(),
}));

vi.mock('../services/recommendationService', () => ({
  getRecommendations: vi.fn().mockResolvedValue([]),
}));

vi.mock('../services/continueWatchingService', () => ({
  saveWatchProgress: vi.fn(),
  saveWatchProgressBeacon: vi.fn(),
  getWatchProgress: vi.fn().mockResolvedValue({ current_time_seconds: 0, is_completed: false }),
  saveGuestWatchProgress: vi.fn(),
  getGuestWatchProgressForMovie: vi.fn().mockReturnValue(null),
  isWatchCompleted: (p: number) => p >= 95,
  formatPlaybackTime: (s: number) => {
    const m = Math.floor(s / 60);
    const sec = Math.floor(s % 60);
    return `${String(m).padStart(2, '0')}:${String(sec).padStart(2, '0')}`;
  },
  COMPLETION_THRESHOLD: 95,
  GUEST_HISTORY_EVENT: 'guest-watch-history-updated',
}));

// Mock HlsPlayer — renders a simple div so we can verify props
vi.mock('../components/HlsPlayer', () => ({
  default: (props: { src: string; poster?: string; initialTime?: number; subtitles?: unknown[] }) => (
    <div
      data-testid="mock-hls-player"
      data-src={props.src}
      data-poster={props.poster}
      data-initial-time={props.initialTime ?? 0}
      data-subtitles-count={props.subtitles?.length ?? 0}
    />
  ),
}));

// Mock SourceAttribution
vi.mock('../components/SourceAttribution', () => ({
  default: () => <div data-testid="mock-source-attribution" />,
}));

// Mock LoadingSpinner
vi.mock('../components/LoadingSpinner', () => ({
  default: () => <div data-testid="mock-loading-spinner">Loading...</div>,
}));

// Mock ErrorMessage
vi.mock('../components/ErrorMessage', () => ({
  default: ({ message }: { message: string }) => <div data-testid="mock-error">{message}</div>,
}));

// Mock RecommendationCard
vi.mock('../components/RecommendationCard', () => ({
  default: ({ movie }: { movie: { title: string } }) => (
    <div data-testid="mock-recommendation-card">{movie.title}</div>
  ),
}));

// Mock MovieCard
vi.mock('../components/MovieCard', () => ({
  default: ({ movie }: { movie: { title: string } }) => (
    <div data-testid="mock-movie-card">{movie.title}</div>
  ),
}));

// Mock StarRating
vi.mock('../components/StarRating', () => ({
  default: () => <div data-testid="mock-star-rating" />,
}));

import MovieDetailPage from '../pages/MovieDetailPage';
import { getMovieById, getMoviesByMetadata } from '../services/movieService';

const mockGetMovieById = getMovieById as ReturnType<typeof vi.fn>;
const mockGetMoviesByMetadata = getMoviesByMetadata as ReturnType<typeof vi.fn>;

// ── Test data ─────────────────────────────────────────────────────────

const movieWithVideo = {
  id: 'movie-1',
  title: 'Test Movie',
  overview: 'A test movie overview.',
  release_date: '2024-01-15',
  genres: ['Action'],
  cast: ['Actor One'],
  keywords: ['test'],
  director: 'Director Name',
  poster_url: '/media/images/posters/test.jpg',
  backdrop_url: '/media/images/backdrops/test.jpg',
  video_status: 'ready',
  hls_playlist_url: '/media/videos/hls/movie-1/master.m3u8',
  video_progress: 0,
  video_step: null,
  processing_error: null,
  available_qualities: '720p,1080p',
};

const movieWithoutVideo = {
  ...movieWithVideo,
  video_status: 'no_video',
  hls_playlist_url: null,
};

const movieWithoutBackdrop = {
  ...movieWithoutVideo,
  backdrop_url: null,
};

// ── Helper ────────────────────────────────────────────────────────────

// Mock global fetch for the assets endpoint
const mockFetch = vi.fn();

function renderPage() {
  return render(
    <MemoryRouter initialEntries={['/movie/movie-1']}>
      <MovieDetailPage />
    </MemoryRouter>,
  );
}

// ── Tests ─────────────────────────────────────────────────────────────

describe('MovieDetailPage — DOM structure', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mockUser = null;  // default to anonymous for DOM structure tests
    // Mock global fetch for the assets endpoint and any other direct fetch calls
    globalThis.fetch = mockFetch;
    mockFetch.mockResolvedValue({
      ok: true,
      json: () => Promise.resolve({ items: [] }),
    });
  });

  it('renders .movie-banner when no video is ready', async () => {
    mockGetMovieById.mockResolvedValue(movieWithoutVideo);
    const { container } = renderPage();

    // Wait for async render
    await screen.findByText('Test Movie');

    const banner = container.querySelector('.movie-banner');
    expect(banner).not.toBeNull();
  });

  it('.movie-banner__bg is inside .movie-banner', async () => {
    mockGetMovieById.mockResolvedValue(movieWithoutVideo);
    const { container } = renderPage();
    await screen.findByText('Test Movie');

    const bg = container.querySelector('.movie-banner__bg');
    expect(bg).not.toBeNull();
    expect(bg?.parentElement?.classList.contains('movie-banner')).toBe(true);
  });

  it('.movie-banner__img is inside .movie-banner', async () => {
    mockGetMovieById.mockResolvedValue(movieWithoutVideo);
    const { container } = renderPage();
    await screen.findByText('Test Movie');

    const img = container.querySelector('.movie-banner__img');
    expect(img).not.toBeNull();
    expect(img?.closest('.movie-banner')).not.toBeNull();
  });

  it('.movie-player-container is NOT inside .movie-banner', async () => {
    mockGetMovieById.mockResolvedValue(movieWithVideo);
    const { container } = renderPage();
    await screen.findByText('Test Movie');

    const player = container.querySelector('.movie-player-container');
    expect(player).not.toBeNull();
    // Player must be a sibling, not a descendant of .movie-banner
    expect(player?.closest('.movie-banner')).toBeNull();
  });

  it('rating section is NOT inside .movie-banner', async () => {
    mockGetMovieById.mockResolvedValue(movieWithoutVideo);
    const { container } = renderPage();
    await screen.findByText('Test Movie');

    const rating = container.querySelector('.rating-section');
    expect(rating).not.toBeNull();
    expect(rating?.closest('.movie-banner')).toBeNull();
  });

  it('metadata block is NOT inside .movie-banner', async () => {
    mockGetMovieById.mockResolvedValue(movieWithoutVideo);
    const { container } = renderPage();
    await screen.findByText('Test Movie');

    const meta = container.querySelector('.movie-meta-block');
    expect(meta).not.toBeNull();
    expect(meta?.closest('.movie-banner')).toBeNull();
  });

  it('movie-banner does NOT appear when video is ready', async () => {
    mockGetMovieById.mockResolvedValue(movieWithVideo);
    const { container } = renderPage();
    await screen.findByText('Test Movie');

    const banner = container.querySelector('.movie-banner');
    expect(banner).toBeNull();
  });

  it('.movie-player-container appears when video is ready', async () => {
    mockGetMovieById.mockResolvedValue(movieWithVideo);
    const { container } = renderPage();
    await screen.findByText('Test Movie');

    const player = container.querySelector('.movie-player-container');
    expect(player).not.toBeNull();
  });

  it('player container has --backdrop modifier when backdrop exists', async () => {
    mockGetMovieById.mockResolvedValue(movieWithVideo);
    const { container } = renderPage();
    await screen.findByText('Test Movie');

    const player = container.querySelector('.movie-player-container--backdrop');
    expect(player).not.toBeNull();
  });

  it('player container has --portrait-poster modifier when no backdrop', async () => {
    mockGetMovieById.mockResolvedValue({
      ...movieWithVideo,
      backdrop_url: null,
    });
    const { container } = renderPage();
    await screen.findByText('Test Movie');

    const player = container.querySelector('.movie-player-container--portrait-poster');
    expect(player).not.toBeNull();
  });

  it('banner renders safely when backdrop is missing', async () => {
    mockGetMovieById.mockResolvedValue(movieWithoutBackdrop);
    const { container } = renderPage();
    await screen.findByText('Test Movie');

    const banner = container.querySelector('.movie-banner');
    expect(banner).not.toBeNull();
    // Should still have bg and img elements
    expect(banner?.querySelector('.movie-banner__bg')).not.toBeNull();
    expect(banner?.querySelector('.movie-banner__img')).not.toBeNull();
  });

  it('HlsPlayer receives correct src and poster props', async () => {
    mockGetMovieById.mockResolvedValue(movieWithVideo);
    renderPage();
    await screen.findByText('Test Movie');

    const hlsPlayer = screen.getByTestId('mock-hls-player');
    expect(hlsPlayer.dataset.src).toBe('/media/videos/hls/movie-1/master.m3u8');
    // poster should be the resolved backdrop URL
    expect(hlsPlayer.dataset.poster).toBeTruthy();
  });
});

// ── Metadata Discovery tests ────────────────────────────────────────

import { getRecommendations } from '../services/recommendationService';
const mockGetRecommendations = getRecommendations as ReturnType<typeof vi.fn>;

const movieWithMetadata = {
  ...movieWithoutVideo,
  director: 'Pexels Creator',
  cast: ['Drone Camera', 'Forest Landscape'],
  keywords: ['drone', 'forest', 'green forest'],
};

const metadataResults = [
  { id: 'meta-1', title: 'Nature Walks', poster_url: null, release_year: 2023, genres: [] },
  { id: 'meta-2', title: 'City Lights', poster_url: null, release_year: 2022, genres: [] },
];

const personalizedResults = [
  { id: 'rec-1', title: 'Rec Movie 1', poster_url: null, release_year: 2020, score: 0.85, reason: 'Based on your ratings' },
  { id: 'rec-2', title: 'Rec Movie 2', poster_url: null, release_year: 2021, score: 0.72, reason: 'Similar genres' },
];

describe('MovieDetailPage — Metadata Discovery', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mockUser = { email: 'test@example.com' }; // authenticated by default
    globalThis.fetch = mockFetch;
    mockFetch.mockResolvedValue({
      ok: true,
      json: () => Promise.resolve({ items: [] }),
    });
    mockGetMoviesByMetadata.mockResolvedValue(metadataResults);
    mockGetRecommendations.mockResolvedValue(personalizedResults);
  });

  // ── Interactive controls ──

  it('Director renders as an interactive button', async () => {
    mockGetMovieById.mockResolvedValue(movieWithMetadata);
    renderPage();
    await screen.findByText('Test Movie');

    const directorBtn = screen.getByRole('button', { name: /show movies directed by pexels creator/i });
    expect(directorBtn).toBeTruthy();
    expect(directorBtn.textContent).toBe('Pexels Creator');
  });

  it('Cast entries render as interactive chips', async () => {
    mockGetMovieById.mockResolvedValue(movieWithMetadata);
    renderPage();
    await screen.findByText('Test Movie');

    const droneCameraBtn = screen.getByRole('button', { name: /show movies featuring drone camera/i });
    expect(droneCameraBtn).toBeTruthy();

    const forestBtn = screen.getByRole('button', { name: /show movies featuring forest landscape/i });
    expect(forestBtn).toBeTruthy();
  });

  it('Keywords render as interactive chips', async () => {
    mockGetMovieById.mockResolvedValue(movieWithMetadata);
    renderPage();
    await screen.findByText('Test Movie');

    const droneBtn = screen.getByRole('button', { name: /show movies tagged drone/i });
    expect(droneBtn).toBeTruthy();
    expect(droneBtn.textContent).toBe('#drone');

    const forestBtn = screen.getByRole('button', { name: /show movies tagged forest/i });
    expect(forestBtn).toBeTruthy();
  });

  // ── Clicking metadata triggers fetch ──

  it('clicking Director calls getMoviesByMetadata with director filter', async () => {
    mockGetMovieById.mockResolvedValue(movieWithMetadata);
    renderPage();
    await screen.findByText('Test Movie');

    const dirBtn = screen.getByRole('button', { name: /show movies directed by pexels creator/i });
    await userEvent.click(dirBtn);

    // Wait for metadata effect to fire (filter change triggers fetch)
    await vi.waitFor(() => {
      expect(mockGetMoviesByMetadata).toHaveBeenCalledWith(
        { type: 'director', value: 'Pexels Creator' },
        expect.objectContaining({ excludeMovieId: 'movie-1' }),
      );
    });
  });

  it('clicking keyword calls getMoviesByMetadata with keyword filter', async () => {
    mockGetMovieById.mockResolvedValue(movieWithMetadata);
    renderPage();
    await screen.findByText('Test Movie');

    const kwBtn = screen.getByRole('button', { name: /show movies tagged forest$/i });
    await userEvent.click(kwBtn);

    // Wait for metadata effect to fire (filter change triggers fetch)
    await vi.waitFor(() => {
      expect(mockGetMoviesByMetadata).toHaveBeenCalledWith(
        { type: 'keyword', value: 'forest' },
        expect.objectContaining({ excludeMovieId: 'movie-1' }),
      );
    });
  });

  // ── Section title changes ──

  it('metadata mode changes section title for director', async () => {
    mockGetMovieById.mockResolvedValue(movieWithMetadata);
    mockGetRecommendations.mockResolvedValue(personalizedResults);
    renderPage();
    await screen.findByText('Recommended for You');

    const dirBtn = screen.getByRole('button', { name: /show movies directed by pexels creator/i });
    await userEvent.click(dirBtn);

    await screen.findByText('More by Pexels Creator');
  });

  it('metadata mode changes section title for keyword', async () => {
    mockGetMovieById.mockResolvedValue(movieWithMetadata);
    mockGetRecommendations.mockResolvedValue(personalizedResults);
    renderPage();
    await screen.findByText('Recommended for You');

    const kwBtn = screen.getByRole('button', { name: /show movies tagged drone/i });
    await userEvent.click(kwBtn);

    await screen.findByText('Movies tagged #drone');
  });

  it('metadata mode changes section title for cast', async () => {
    mockGetMovieById.mockResolvedValue(movieWithMetadata);
    mockGetRecommendations.mockResolvedValue(personalizedResults);
    renderPage();
    await screen.findByText('Recommended for You');

    const castBtn = screen.getByRole('button', { name: /show movies featuring drone camera/i });
    await userEvent.click(castBtn);

    await screen.findByText('Movies featuring Drone Camera');
  });

  // ── Metadata results replace personalized cards ──

  it('metadata results display MovieCards, not RecommendationCards', async () => {
    mockGetMovieById.mockResolvedValue(movieWithMetadata);
    mockGetRecommendations.mockResolvedValue(personalizedResults);
    renderPage();
    await screen.findByText('Recommended for You');

    // Before click: recommendation cards visible
    expect(screen.getAllByTestId('mock-recommendation-card').length).toBe(2);

    const dirBtn = screen.getByRole('button', { name: /show movies directed by pexels creator/i });
    await userEvent.click(dirBtn);

    // After click: movie cards visible, no recommendation cards
    await screen.findByText('Nature Walks');
    expect(screen.getAllByTestId('mock-movie-card').length).toBe(2);
    expect(screen.queryAllByTestId('mock-recommendation-card').length).toBe(0);
  });

  // ── Clear filter restores personalized ──

  it('clear filter restores cached personalized cards', async () => {
    mockGetMovieById.mockResolvedValue(movieWithMetadata);
    mockGetRecommendations.mockResolvedValue(personalizedResults);
    renderPage();
    await screen.findByText('Recommended for You');

    // Activate metadata
    const dirBtn = screen.getByRole('button', { name: /show movies directed by pexels creator/i });
    await userEvent.click(dirBtn);
    await screen.findByText('More by Pexels Creator');

    // Clear
    const clearBtn = screen.getByRole('button', { name: /back to recommendations/i });
    await userEvent.click(clearBtn);

    // Personalized cards restored
    await screen.findByText('Recommended for You');
    expect(screen.getAllByTestId('mock-recommendation-card').length).toBe(2);
  });

  // ── Empty state ──

  it('empty metadata result shows correct empty state', async () => {
    mockGetMovieById.mockResolvedValue(movieWithMetadata);
    mockGetRecommendations.mockResolvedValue(personalizedResults);
    mockGetMoviesByMetadata.mockResolvedValue([]);
    renderPage();
    await screen.findByText('Recommended for You');

    const kwBtn = screen.getByRole('button', { name: /show movies tagged forest$/i });
    await userEvent.click(kwBtn);

    await screen.findByText(/no other movies found/i);
  });

  // ── Error state ──

  it('metadata API failure does not erase personalized results', async () => {
    mockGetMovieById.mockResolvedValue(movieWithMetadata);
    mockGetRecommendations.mockResolvedValue(personalizedResults);
    mockGetMoviesByMetadata.mockRejectedValue(new Error('Network error'));
    renderPage();
    await screen.findByText('Recommended for You');

    const dirBtn = screen.getByRole('button', { name: /show movies directed by pexels creator/i });
    await userEvent.click(dirBtn);

    // Error shown
    await screen.findByText(/unable to load movies for pexels creator/i);

    // Clear restores personalized — use first match (header has one, error body has another)
    const clearBtns = screen.getAllByRole('button', { name: /back to recommendations/i });
    await userEvent.click(clearBtns[0]);

    await screen.findByText('Recommended for You');
    expect(screen.getAllByTestId('mock-recommendation-card').length).toBe(2);
  });

  // ── Anonymous user ──

  it('anonymous users can use metadata discovery', async () => {
    mockUser = null; // anonymous
    mockGetMovieById.mockResolvedValue(movieWithMetadata);
    renderPage();
    await screen.findByText('Test Movie');

    const kwBtn = screen.getByRole('button', { name: /show movies tagged drone/i });
    await userEvent.click(kwBtn);

    await screen.findByText('Movies tagged #drone');
    expect(mockGetMoviesByMetadata).toHaveBeenCalled();
  });

  it('anonymous users do not call /recommendations/me', async () => {
    mockUser = null; // anonymous
    mockGetMovieById.mockResolvedValue(movieWithMetadata);
    renderPage();
    await screen.findByText('Test Movie');

    // When user is null, getRecommendations is NOT called at all
    // The component short-circuits: if (!user) { setPersonalizedRecs([]); return; }
    expect(mockGetRecommendations).not.toHaveBeenCalled();
  });
});

describe('MovieDetailPage — FIN-04F Playback UI, Resume, Rating & Deferrals', () => {
  beforeEach(() => {
    mockUser = null;
    mockMovieId = 'movie-1';
    vi.clearAllMocks();
    mockGetMoviesByMetadata.mockResolvedValue([]);
    mockGetRecommendations.mockResolvedValue([]);
    mockGetPublicSubtitles.mockResolvedValue([]);
  });

  it('renders localized release year, guest rating prompt, and omits fabricated PG-16/PG-18 UI (UI-T24, UI-T29, UI-T38)', async () => {
    mockGetMovieById.mockResolvedValue(movieWithMetadata);
    renderPage();

    await screen.findByText('Test Movie');
    expect(screen.getByText('Release Year')).toBeInTheDocument();
    expect(screen.getByText('Your Rating')).toBeInTheDocument();
    expect(screen.getByText('Login to rate this movie')).toBeInTheDocument();
    expect(screen.queryByText(/PG-16|PG-18|16\+|18\+/i)).not.toBeInTheDocument();
  });

  it('renders resume banner with dynamic time and handles Resume and Start over (UI-T14, UI-T15)', async () => {
    const { getGuestWatchProgressForMovie } = await import('../services/continueWatchingService');
    (getGuestWatchProgressForMovie as ReturnType<typeof vi.fn>).mockReturnValue({
      movie_id: 'movie-1',
      playback_position_seconds: 67,
      duration_seconds: 600,
      progress_percent: 11.17,
      is_completed: false,
      updated_at: '2026-12-14T15:00:00.000Z',
    });
    mockGetMovieById.mockResolvedValue(movieWithMetadata);

    const { unmount } = renderPage();
    await screen.findByText('Continue from 01:07?');

    await userEvent.click(screen.getByRole('button', { name: 'Resume' }));
    expect(screen.queryByText('Continue from 01:07?')).not.toBeInTheDocument();
    unmount();

    renderPage();
    await screen.findByText('Continue from 01:07?');
    await userEvent.click(screen.getByRole('button', { name: 'Start over' }));
    expect(screen.queryByText('Continue from 01:07?')).not.toBeInTheDocument();
  });
});

describe('MovieDetailPage — FIN-04G Content Classification & Subtitle Integration', () => {
  beforeEach(async () => {
    mockUser = null;
    mockMovieId = 'movie-1';
    vi.clearAllMocks();
    mockGetMoviesByMetadata.mockResolvedValue([]);
    mockGetRecommendations.mockResolvedValue([]);
    mockGetPublicSubtitles.mockResolvedValue([]);
    const { getGuestWatchProgressForMovie } = await import('../services/continueWatchingService');
    (getGuestWatchProgressForMovie as ReturnType<typeof vi.fn>).mockReturnValue(null);
  });

  it('blocks player and resume banner behind AgeWarningGate for PG-18 until acknowledged, passing subtitles after confirm (FG-E10, FG-E11, FG-F01)', async () => {
    const { getGuestWatchProgressForMovie } = await import('../services/continueWatchingService');
    (getGuestWatchProgressForMovie as ReturnType<typeof vi.fn>).mockReturnValue({
      movie_id: 'movie-1',
      playback_position_seconds: 67,
      duration_seconds: 600,
      progress_percent: 11.17,
      is_completed: false,
      updated_at: '2026-12-14T15:00:00.000Z',
    });
    mockGetPublicSubtitles.mockResolvedValue([
      { id: 's1', language_code: 'vi', label: 'Tiếng Việt', url: '/subs/vi.vtt', is_default: true },
    ]);
    mockGetMovieById.mockResolvedValue({
      ...movieWithVideo,
      age_rating: 'PG18',
      content_warning: 'Adult themes',
    });

    renderPage();

    await screen.findByTestId('age-warning-gate');
    expect(screen.queryByTestId('mock-hls-player')).not.toBeInTheDocument();
    expect(screen.queryByText('Continue from 01:07?')).not.toBeInTheDocument();
    expect(screen.getByTestId('age-warning-custom')).toHaveTextContent('Adult themes');

    await userEvent.click(screen.getByTestId('age-warning-confirm'));

    const player = await screen.findByTestId('mock-hls-player');
    expect(player).toHaveAttribute('data-subtitles-count', '1');
    expect(screen.getByText('Continue from 01:07?')).toBeInTheDocument();
  });

  it('navigates back on Cancel without mounting HlsPlayer (FG-E14)', async () => {
    mockGetMovieById.mockResolvedValue({
      ...movieWithVideo,
      age_rating: 'PG16',
    });

    renderPage();
    await screen.findByTestId('age-warning-gate');
    await userEvent.click(screen.getByTestId('age-warning-cancel'));

    expect(mockNavigate).toHaveBeenCalledTimes(1);
    expect(screen.queryByTestId('mock-hls-player')).not.toBeInTheDocument();
  });

  it('resets age warning acknowledgment when switching to another movie (FG-E13)', async () => {
    mockGetMovieById.mockResolvedValue({
      ...movieWithVideo,
      id: 'movie-1',
      title: 'Movie One',
      age_rating: 'PG16',
    });

    const { rerender } = render(
      <MemoryRouter>
        <MovieDetailPage />
      </MemoryRouter>,
    );

    await screen.findByTestId('age-warning-gate');
    await userEvent.click(screen.getByTestId('age-warning-confirm'));
    await screen.findByTestId('mock-hls-player');

    mockMovieId = 'movie-2';
    mockGetMovieById.mockResolvedValue({
      ...movieWithVideo,
      id: 'movie-2',
      title: 'Movie Two',
      age_rating: 'PG18',
    });

    rerender(
      <MemoryRouter>
        <MovieDetailPage />
      </MemoryRouter>,
    );

    const nextGate = await screen.findByTestId('age-warning-gate');
    expect(nextGate).toHaveAttribute('data-age-rating', 'PG18');
    expect(screen.queryByTestId('mock-hls-player')).not.toBeInTheDocument();
  });

  it('renders General badge and starts unclassified/General playback without warning gate (FG-E09)', async () => {
    mockGetMovieById.mockResolvedValue({
      ...movieWithVideo,
      age_rating: 'GENERAL',
    });

    renderPage();
    await screen.findByTestId('mock-hls-player');
    expect(screen.queryByTestId('age-warning-gate')).not.toBeInTheDocument();
    expect(screen.getByText('General')).toBeInTheDocument();
  });
});

describe('MovieDetailPage — M08 UX Improvements (IMP-01 & IMP-02)', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mockMovieId = 'movie-1';
    mockUser = { email: 'viewer@example.com' };
    mockFavoriteIds = [];
    globalThis.fetch = mockFetch;
    mockFetch.mockResolvedValue({
      ok: true,
      json: () => Promise.resolve({ items: [] }),
    });
    mockGetMovieById.mockResolvedValue(movieWithoutVideo);
  });

  it('renders labeled Favorite button and open-saved-list link outside banner and metadata block (IMP-02)', async () => {
    const { container } = renderPage();
    const favSection = await screen.findByTestId('detail-favorite-section');
    expect(container.querySelector('.movie-banner')?.contains(favSection)).toBe(false);
    expect(container.querySelector('.movie-meta-block')?.contains(favSection)).toBe(false);

    const favBtn = screen.getByRole('button', { name: /add to favorites/i });
    expect(favBtn).toHaveAttribute('aria-pressed', 'false');
    expect(favSection.querySelector('a[href="/favorites"]')).toBeInTheDocument();

    await userEvent.click(favBtn);
    expect(mockToggleFavorite).toHaveBeenCalledWith('movie-1');

    const toast = await screen.findByRole('status');
    expect(toast.querySelector('a[href="/favorites"]')).toBeInTheDocument();
  });

  it('shows Saved in Favorites label when movie is already favorited (IMP-02)', async () => {
    mockFavoriteIds = ['movie-1'];
    renderPage();
    const favBtn = await screen.findByRole('button', { name: /saved in favorites/i });
    expect(favBtn).toHaveAttribute('aria-pressed', 'true');
  });

  it('labels cold-start vs personalized recommendation section accurately (IMP-01)', async () => {
    mockGetRecommendations.mockResolvedValue([
      {
        id: 'cs-1',
        title: 'Newest Film',
        poster_url: null,
        release_year: 2026,
        score: 0,
        reason: 'Recently released movie — rate or favorite some movies for personalized picks!',
        explanation: { explanation_type: 'cold_start_recent', is_cold_start: true },
      },
    ]);

    const { container, unmount } = renderPage();
    await screen.findByTestId('mock-recommendation-card');
    expect(container.querySelector('.recommendations-section')).toHaveAttribute('data-rec-mode', 'cold-start');
    unmount();

    mockGetRecommendations.mockResolvedValue([
      {
        id: 'pr-1',
        title: 'Personalized Film',
        poster_url: null,
        release_year: 2025,
        score: 0.72,
        reason: 'Based on your ratings · Good match',
        explanation: { explanation_type: 'grounded_metadata_overlap', is_cold_start: false },
      },
    ]);
    const res2 = renderPage();
    await screen.findByTestId('mock-recommendation-card');
    expect(res2.container.querySelector('.recommendations-section')).toHaveAttribute('data-rec-mode', 'personalized');
  });
});
