import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { API_BASE_URL } from '../config';
import * as movieService from './movieService';
import * as ratingService from './ratingService';
import * as recsysService from './recsysService';
import * as adminService from './adminService';
import * as favoriteService from './favoriteService';
import * as recService from './recommendationService';

vi.mock('./authService', () => ({
  getToken: vi.fn(() => 'jwt-test-token'),
}));

import { getToken } from './authService';

const getTokenMock = vi.mocked(getToken);

function jsonResp(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

describe('core frontend API services', () => {
  let fetchMock: ReturnType<typeof vi.fn>;

  beforeEach(() => {
    getTokenMock.mockReturnValue('jwt-test-token');
    fetchMock = vi.fn();
    vi.stubGlobal('fetch', fetchMock);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it('movieService fetches paginated list, filters, single movie, CRUD, process-hls, status, cancel, and metadata', async () => {
    fetchMock
      .mockResolvedValueOnce(jsonResp({ items: [{ id: 'm1', title: 'A' }], total: 1, page: 2, limit: 10 }))
      .mockResolvedValueOnce(jsonResp({ id: 'm1', title: 'A' }))
      .mockResolvedValueOnce(jsonResp({ id: 'm2', title: 'New' }, 201))
      .mockResolvedValueOnce(jsonResp({ id: 'm2', title: 'Upd' }))
      .mockResolvedValueOnce(new Response(null, { status: 204 }))
      .mockResolvedValueOnce(jsonResp({ message: 'queued' }, 202))
      .mockResolvedValueOnce(jsonResp({ video_status: 'ready', video_progress: 100, video_step: 'Ready', processing_error: null, hls_playlist_url: '/m.m3u8', available_qualities: '480p' }))
      .mockResolvedValueOnce(jsonResp({ id: 'm2', poster_url: '/p.jpg' }))
      .mockResolvedValueOnce(jsonResp({ cancelled: true, detail: 'cancelled' }))
      .mockResolvedValueOnce(jsonResp({ items: [{ id: 'm3' }], total: 1 }));

    const list = await movieService.getMovies(2, 10, { search: 'dune', genre: 'Sci-Fi', year: 2024 });
    expect(list.items).toHaveLength(1);
    expect(fetchMock.mock.calls[0][0]).toContain(`${API_BASE_URL}/movies?page=2&limit=10&search=dune&genre=Sci-Fi&year=2024`);

    expect((await movieService.getMovieById('m1')).id).toBe('m1');
    expect((await movieService.createMovie({ title: 'New' })).id).toBe('m2');
    expect((await movieService.updateMovie('m2', { title: 'Upd' })).title).toBe('Upd');
    await movieService.deleteMovie('m2');
    expect((await movieService.processMovieVideo('m2')).message).toBe('queued');
    expect((await movieService.getMovieProcessingStatus('m2')).video_status).toBe('ready');
    expect((await movieService.uploadMovieImage('m2', new File(['x'], 'p.jpg'), 'poster')).poster_url).toBe('/p.jpg');
    expect((await movieService.cancelEncodeMovie('m2')).cancelled).toBe(true);

    const byMeta = await movieService.getMoviesByMetadata(
      { type: 'keyword', value: '#cyberpunk' },
      { excludeMovieId: 'm1', limit: 5 },
    );
    expect(byMeta).toHaveLength(1);
    expect(fetchMock.mock.calls[9][0]).toContain('keyword=cyberpunk');
    expect(fetchMock.mock.calls[9][0]).toContain('exclude=m1');
  });

  it('movieService preserves structured HTTP status and code on processMovieVideo failure', async () => {
    fetchMock.mockResolvedValueOnce(jsonResp({ detail: 'R2 blocked', code: 'hls_r2_source_unsupported' }, 409));
    await expect(movieService.processMovieVideo('m1')).rejects.toMatchObject({
      message: 'R2 blocked',
      status: 409,
      code: 'hls_r2_source_unsupported',
    });

    fetchMock.mockResolvedValueOnce(jsonResp({}, 500));
    await expect(movieService.getMovies()).rejects.toThrow('Failed to fetch movies');
  });

  it('ratingService gets/posts ratings and skips cleanly when unauthenticated', async () => {
    getTokenMock.mockReturnValueOnce('');
    expect(await ratingService.getMyRating('m1')).toBeNull();
    expect(fetchMock).not.toHaveBeenCalled();

    fetchMock.mockResolvedValueOnce(jsonResp({ rating: 4 }));
    expect(await ratingService.getMyRating('m1')).toBe(4);

    fetchMock.mockResolvedValueOnce(jsonResp({}, 201));
    await expect(ratingService.rateMovie('m1', 5)).resolves.toBeUndefined();

    fetchMock.mockResolvedValueOnce(jsonResp({}, 500));
    await expect(ratingService.rateMovie('m1', 5)).rejects.toThrow('Failed to rate movie');
  });

  it('recommendationService and recsysService query personalized & admin explain endpoints', async () => {
    getTokenMock.mockReturnValueOnce('');
    expect(await recService.getRecommendations()).toEqual([]);

    fetchMock
      .mockResolvedValueOnce(jsonResp([{ id: 'm1', title: 'Movie', score: 0.9, reason: 'Match' }]))
      .mockResolvedValueOnce(jsonResp({ user_id: 'u1', top_recommendations: [] }))
      .mockResolvedValueOnce(jsonResp({ detail: 'Forbidden' }, 403));

    const recs = await recService.getRecommendations(4);
    expect(recs).toHaveLength(1);

    const explain = await recsysService.explainRecommendations('u1', 5);
    expect(explain.user_id).toBe('u1');
    await expect(recsysService.explainRecommendations('u1')).rejects.toThrow('Forbidden');
  });

  it('adminService manages dashboard, logs, users, roles, force-reset, and security audit', async () => {
    fetchMock
      .mockResolvedValueOnce(jsonResp({ total_movies: 5, total_users: 2, total_admins: 1, total_favorites: 0, total_ratings: 0, total_watch_history: 0 }))
      .mockResolvedValueOnce(jsonResp([{ id: 'l1', action_type: 'role_change' }]))
      .mockResolvedValueOnce(jsonResp([{ id: 'u1', role: 'user' }]))
      .mockResolvedValueOnce(jsonResp({ id: 'u1', role: 'admin' }))
      .mockResolvedValueOnce(jsonResp({ message: 'Password reset' }))
      .mockResolvedValueOnce(jsonResp([{ id: 'u1', failed_login_attempts: 0 }]))
      .mockResolvedValueOnce(jsonResp({ detail: 'Last admin' }, 400));

    expect((await adminService.getDashboardMetrics()).total_movies).toBe(5);
    expect(await adminService.getAuditLogs()).toHaveLength(1);
    expect(await adminService.getAdminUsers()).toHaveLength(1);
    expect((await adminService.updateAdminUserRole('u1', 'admin')).role).toBe('admin');
    expect(await adminService.forceResetUserPassword('u1', 'NewPass1!')).toBe('Password reset');
    expect(await adminService.getSecurityAudit()).toHaveLength(1);
    await expect(adminService.updateAdminUserRole('u1', 'user')).rejects.toThrow('Last admin');
  });

  it('favoriteService supports API favorite IDs, add/remove, and failure fallback', async () => {
    fetchMock
      .mockResolvedValueOnce(jsonResp(['m1', 'm2']))
      .mockResolvedValueOnce(jsonResp({}, 201))
      .mockResolvedValueOnce(new Response(null, { status: 204 }))
      .mockResolvedValueOnce(jsonResp({}, 500));

    expect(await favoriteService.getFavoriteMovieIds()).toEqual(['m1', 'm2']);
    await favoriteService.addFavoriteMovie('m3');
    await favoriteService.removeFavoriteMovie('m1');
    expect(await favoriteService.getFavoriteMovieIds()).toEqual([]);
  });
});
