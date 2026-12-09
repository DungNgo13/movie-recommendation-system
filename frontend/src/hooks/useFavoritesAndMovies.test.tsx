import { act, renderHook, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { useFavorites } from './useFavorites';
import { useMovies } from './useMovies';

const useAuthMock = vi.fn();
vi.mock('./useAuthHook', () => ({
  useAuth: () => useAuthMock(),
}));

const favSvc = {
  getFavoriteMovieIds: vi.fn(),
  addFavoriteMovie: vi.fn(),
  removeFavoriteMovie: vi.fn(),
  getGuestFavoriteIds: vi.fn(),
  addGuestFavorite: vi.fn(),
  removeGuestFavorite: vi.fn(),
};
vi.mock('../services/favoriteService', () => ({
  getFavoriteMovieIds: (...a: unknown[]) => favSvc.getFavoriteMovieIds(...a),
  addFavoriteMovie: (...a: unknown[]) => favSvc.addFavoriteMovie(...a),
  removeFavoriteMovie: (...a: unknown[]) => favSvc.removeFavoriteMovie(...a),
  getGuestFavoriteIds: (...a: unknown[]) => favSvc.getGuestFavoriteIds(...a),
  addGuestFavorite: (...a: unknown[]) => favSvc.addGuestFavorite(...a),
  removeGuestFavorite: (...a: unknown[]) => favSvc.removeGuestFavorite(...a),
}));

const getMoviesMock = vi.fn();
vi.mock('../services/movieService', () => ({
  getMovies: (...a: unknown[]) => getMoviesMock(...a),
}));

describe('useFavorites hook', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('manages guest favorites via localStorage', async () => {
    useAuthMock.mockReturnValue({ user: null });
    favSvc.getGuestFavoriteIds.mockReturnValue(['m1']);

    const { result } = renderHook(() => useFavorites());
    expect(result.current.favoriteIds).toEqual(['m1']);
    expect(result.current.isFavorite('m1')).toBe(true);

    await act(async () => {
      await result.current.toggleFavorite('m2');
    });
    expect(favSvc.addGuestFavorite).toHaveBeenCalledWith('m2');
    expect(result.current.favoriteIds).toEqual(['m1', 'm2']);

    await act(async () => {
      await result.current.toggleFavorite('m1');
    });
    expect(favSvc.removeGuestFavorite).toHaveBeenCalledWith('m1');
    expect(result.current.favoriteIds).toEqual(['m2']);
  });

  it('loads authenticated favorites and rolls back optimistic toggle on API failure', async () => {
    useAuthMock.mockReturnValue({ user: { id: 'u1', email: 'a@b.com', role: 'user' } });
    favSvc.getFavoriteMovieIds.mockResolvedValue(['m1']);
    favSvc.addFavoriteMovie.mockRejectedValueOnce(new Error('network fail'));
    favSvc.removeFavoriteMovie.mockRejectedValueOnce(new Error('network fail'));

    const { result } = renderHook(() => useFavorites());
    await waitFor(() => expect(result.current.favoriteIds).toEqual(['m1']));

    // Add failure rolls back m2
    await act(async () => {
      await result.current.toggleFavorite('m2');
    });
    expect(result.current.favoriteIds).toEqual(['m1']);

    // Remove failure rolls back m1
    await act(async () => {
      await result.current.toggleFavorite('m1');
    });
    expect(result.current.favoriteIds).toEqual(['m1']);
  });
});

describe('useMovies hook', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('fetches paginated movies with filters and exposes error state on rejection', async () => {
    getMoviesMock.mockResolvedValueOnce({ items: [{ id: 'm1', title: 'Movie 1' }], total: 1 });
    const { result, rerender } = renderHook(
      ({ page, search }: { page: number; search?: string }) => useMovies(page, 20, { search }),
      { initialProps: { page: 1, search: 'matrix' } },
    );

    await waitFor(() => expect(result.current.loading).toBe(false));
    expect(result.current.movies).toHaveLength(1);
    expect(result.current.total).toBe(1);
    expect(result.current.error).toBeNull();

    const errSpy = vi.spyOn(console, 'error').mockImplementation(() => {});
    getMoviesMock.mockRejectedValueOnce(new Error('boom'));
    rerender({ page: 2, search: 'dune' });
    await waitFor(() => expect(result.current.loading).toBe(false));
    expect(result.current.error).toBe('Failed to fetch movies');
    errSpy.mockRestore();
  });
});
