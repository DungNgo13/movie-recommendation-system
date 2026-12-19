import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import enMovies from '../i18n/locales/en/movies.json';
import viMovies from '../i18n/locales/vi/movies.json';
import enAuth from '../i18n/locales/en/auth.json';
import viAuth from '../i18n/locales/vi/auth.json';

let mockLang: 'en' | 'vi' = 'en';

vi.mock('react-i18next', () => ({
  useTranslation: () => ({
    t: (
      key: string,
      defaultOrOpts?: string | Record<string, unknown>,
      maybeOpts?: Record<string, unknown>,
    ) => {
      const [ns, rawPath] = key.includes(':') ? key.split(':') : ['movies', key];
      const locales = {
        en: { movies: enMovies, auth: enAuth },
        vi: { movies: viMovies, auth: viAuth },
      };
      const nsObj = locales[mockLang][ns as 'movies' | 'auth'] as Record<string, unknown> | undefined;
      let cur: unknown = nsObj;
      for (const seg of rawPath.split('.')) {
        cur = cur && typeof cur === 'object' ? (cur as Record<string, unknown>)[seg] : undefined;
      }
      const opts = typeof defaultOrOpts === 'object' ? defaultOrOpts : maybeOpts;
      const fallback = typeof defaultOrOpts === 'string' ? defaultOrOpts : key;
      let text = typeof cur === 'string' ? cur : fallback;
      if (opts) {
        for (const [k, v] of Object.entries(opts)) {
          if (k !== 'defaultValue') {
            text = text.replace(`{{${k}}}`, String(v));
          }
        }
      }
      return text;
    },
    i18n: { language: mockLang },
  }),
}));

let mockUser: { id: string; email: string } | null = null;
vi.mock('../hooks/useAuthHook', () => ({
  useAuth: () => ({ user: mockUser }),
}));

let mockFavoriteIds: string[] = [];
const mockToggleFavorite = vi.fn();
vi.mock('../hooks/useFavorites', () => ({
  useFavorites: () => ({
    favoriteIds: mockFavoriteIds,
    isFavorite: (id: string) => mockFavoriteIds.includes(id),
    toggleFavorite: mockToggleFavorite,
  }),
}));

vi.mock('../services/authService', () => ({
  getToken: () => (mockUser ? 'jwt-test-token' : null),
}));

import FavoritesPage from './FavoritesPage';

describe('FavoritesPage EN/VI rendering (P0-03)', () => {
  beforeEach(() => {
    mockLang = 'en';
    mockUser = null;
    mockFavoriteIds = [];
    vi.restoreAllMocks();
  });

  it('renders guest empty state cleanly in EN and VI', () => {
    const { rerender } = render(
      <MemoryRouter>
        <FavoritesPage />
      </MemoryRouter>,
    );
    expect(screen.getByRole('heading', { name: enMovies.favorites.title })).toBeInTheDocument();
    expect(screen.getByText(enMovies.favorites.noFavorites)).toBeInTheDocument();
    expect(screen.getByText((c) => c.includes(enMovies.favorites.noFavoritesGuestDesc.trim()))).toBeInTheDocument();

    mockLang = 'vi';
    rerender(
      <MemoryRouter>
        <FavoritesPage />
      </MemoryRouter>,
    );
    expect(screen.getByRole('heading', { name: viMovies.favorites.title })).toBeInTheDocument();
    expect(screen.getByText(viMovies.favorites.noFavorites)).toBeInTheDocument();
  });

  it('renders guest singular and plural sync messages in EN and VI', () => {
    mockFavoriteIds = ['m-1'];
    const { rerender } = render(
      <MemoryRouter>
        <FavoritesPage />
      </MemoryRouter>,
    );
    expect(screen.getByText('You have 1 favorite saved locally')).toBeInTheDocument();
    expect(screen.getByText((c) => c.includes('to sync your favorites'))).toBeInTheDocument();

    mockFavoriteIds = ['m-1', 'm-2', 'm-3'];
    rerender(
      <MemoryRouter>
        <FavoritesPage />
      </MemoryRouter>,
    );
    expect(screen.getByText('You have 3 favorites saved locally')).toBeInTheDocument();

    mockLang = 'vi';
    rerender(
      <MemoryRouter>
        <FavoritesPage />
      </MemoryRouter>,
    );
    expect(screen.getByText('Bạn có 3 phim yêu thích đã lưu')).toBeInTheDocument();
  });

  it('renders authenticated empty state and authenticated favorites list with remove label in EN/VI', async () => {
    mockUser = { id: 'u-1', email: 'u@example.com' };
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(new Response(JSON.stringify([]), { status: 200 })),
    );

    const { unmount } = render(
      <MemoryRouter>
        <FavoritesPage />
      </MemoryRouter>,
    );
    await waitFor(() => {
      expect(screen.getByText(enMovies.favorites.noFavoritesDesc)).toBeInTheDocument();
    });
    unmount();

    mockLang = 'vi';
    mockFavoriteIds = ['movie-1'];
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(
        new Response(
          JSON.stringify([
            {
              id: 'movie-1',
              title: 'Inception',
              title_vi: 'Kẻ Đánh Cắp Giấc Mơ',
              poster_url: '/poster.jpg',
              release_year: 2010,
              genres: ['Sci-Fi'],
            },
          ]),
          { status: 200 },
        ),
      ),
    );

    render(
      <MemoryRouter>
        <FavoritesPage />
      </MemoryRouter>,
    );
    await waitFor(() => {
      expect(
        screen.getByRole('button', { name: 'Xóa Kẻ Đánh Cắp Giấc Mơ khỏi danh sách yêu thích' }),
      ).toBeInTheDocument();
    });
    expect(screen.getByRole('heading', { name: 'Inception' })).toBeInTheDocument();
  });
});
