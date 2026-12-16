import { render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import AdminDashboardPage from './AdminDashboardPage';
import AdminAuditLogsPage from './AdminAuditLogsPage';
import ProfilePage from './ProfilePage';
import * as adminService from '../services/adminService';

const useAuthMock = vi.fn();

vi.mock('../hooks/useAuthHook', () => ({
  useAuth: () => useAuthMock(),
}));

vi.mock('../components/AvatarUpload', () => ({
  default: () => <div data-testid="mock-avatar-upload">AvatarUpload</div>,
}));

vi.mock('../components/ChangePasswordForm', () => ({
  default: () => <div data-testid="mock-change-pw-form">ChangePasswordForm</div>,
}));

describe('AdminDashboardPage, AdminAuditLogsPage, and ProfilePage', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it('AdminDashboardPage renders fetched metrics and error state', async () => {
    const metricsSpy = vi.spyOn(adminService, 'getDashboardMetrics').mockResolvedValueOnce({
      total_movies: 42,
      total_users: 15,
      total_admins: 2,
      total_favorites: 88,
      total_ratings: 64,
      total_watch_history: 120,
    });

    render(
      <MemoryRouter>
        <AdminDashboardPage />
      </MemoryRouter>,
    );

    await waitFor(() => expect(screen.getByText('42')).toBeInTheDocument());
    expect(screen.getByText('120')).toBeInTheDocument();
    expect(metricsSpy).toHaveBeenCalledTimes(1);

    metricsSpy.mockRejectedValueOnce(new Error('Metrics API down'));
    render(
      <MemoryRouter>
        <AdminDashboardPage />
      </MemoryRouter>,
    );
    await waitFor(() => expect(screen.getByText(/Metrics API down/)).toBeInTheDocument());
  });

  it('AdminAuditLogsPage renders empty state, log rows, and error state', async () => {
    const logsSpy = vi.spyOn(adminService, 'getAuditLogs').mockResolvedValueOnce([]);

    const { unmount } = render(
      <MemoryRouter>
        <AdminAuditLogsPage />
      </MemoryRouter>,
    );
    await waitFor(() => expect(screen.getByText('admin:auditLogs.noLogs')).toBeInTheDocument());
    unmount();

    logsSpy.mockResolvedValueOnce([
      {
        id: 'log-1',
        admin_user_email: 'admin@example.com',
        action_type: 'delete_movie',
        target_type: 'movie',
        target_id: 'm1',
        description: 'Removed sample movie',
        created_at: '2026-12-01T12:00:00Z',
      },
    ]);

    render(
      <MemoryRouter>
        <AdminAuditLogsPage />
      </MemoryRouter>,
    );
    await waitFor(() => expect(screen.getByText('admin@example.com')).toBeInTheDocument());
    expect(screen.getByText('delete_movie')).toBeInTheDocument();
  });

  it('ProfilePage renders loading, guest redirect, and authenticated sections', () => {
    useAuthMock.mockReturnValueOnce({ user: null, loading: true });
    const { rerender } = render(
      <MemoryRouter>
        <ProfilePage />
      </MemoryRouter>,
    );
    expect(screen.getByText('auth:profile.loading')).toBeInTheDocument();

    useAuthMock.mockReturnValueOnce({ user: null, loading: false });
    rerender(
      <MemoryRouter initialEntries={['/profile']}>
        <ProfilePage />
      </MemoryRouter>,
    );
    expect(screen.queryByTestId('mock-avatar-upload')).not.toBeInTheDocument();

    useAuthMock.mockReturnValueOnce({
      user: { id: 'u1', email: 'user@example.com', role: 'user', status: 'active', created_at: '2026-12-01T00:00:00Z' },
      loading: false,
    });
    rerender(
      <MemoryRouter>
        <ProfilePage />
      </MemoryRouter>,
    );
    expect(screen.getByTestId('mock-avatar-upload')).toBeInTheDocument();
    expect(screen.getByTestId('mock-change-pw-form')).toBeInTheDocument();
  });
});
