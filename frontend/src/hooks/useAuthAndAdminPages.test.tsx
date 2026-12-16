import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { AuthProvider } from './useAuth';
import { useAuth } from './useAuthHook';
import { useAutoRefreshSession } from './useAutoRefreshSession';
import ForgotPasswordPage from '../pages/ForgotPasswordPage';
import ResetPasswordPage from '../pages/ResetPasswordPage';
import AdminUsersPage from '../pages/AdminUsersPage';
import * as authService from '../services/authService';
import * as adminService from '../services/adminService';

function encodeFakeJwt(payload: Record<string, unknown>): string {
  const b64 = (obj: Record<string, unknown>) =>
    btoa(JSON.stringify(obj)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  return `${b64({ alg: 'HS256', typ: 'JWT' })}.${b64(payload)}.sig`;
}

const AuthProbe = () => {
  const { user, loading, logout, refreshUser } = useAuth();
  return (
    <div>
      <span data-testid="auth-loading">{String(loading)}</span>
      <span data-testid="auth-email">{user?.email ?? 'none'}</span>
      <button onClick={() => void refreshUser()}>Refresh</button>
      <button onClick={logout}>Logout</button>
    </div>
  );
};

const RefreshProbe = () => {
  useAutoRefreshSession();
  return <div data-testid="refresh-probe" />;
};

describe('Auth hooks, password reset pages, and AdminUsersPage', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    localStorage.clear();
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it('AuthProvider loads user with token, handles invalidation event and logout', async () => {
    vi.spyOn(authService, 'getToken').mockReturnValue('tok-1');
    vi.spyOn(authService, 'fetchCurrentUser').mockResolvedValue({
      id: 'u1',
      email: 'alice@example.com',
      role: 'user',
      status: 'active',
      created_at: '2026-12-01T00:00:00Z',
    });
    const logoutSpy = vi.spyOn(authService, 'logoutUser').mockImplementation(() => undefined);

    render(
      <AuthProvider>
        <AuthProbe />
      </AuthProvider>,
    );

    await waitFor(() => expect(screen.getByTestId('auth-loading').textContent).toBe('false'));
    expect(screen.getByTestId('auth-email').textContent).toBe('alice@example.com');

    act(() => {
      window.dispatchEvent(new Event(authService.AUTH_SESSION_INVALIDATED_EVENT));
    });
    expect(screen.getByTestId('auth-email').textContent).toBe('none');

    fireEvent.click(screen.getByRole('button', { name: 'Refresh' }));
    await waitFor(() => expect(screen.getByTestId('auth-email').textContent).toBe('alice@example.com'));

    fireEvent.click(screen.getByRole('button', { name: 'Logout' }));
    expect(logoutSpy).toHaveBeenCalled();
    expect(screen.getByTestId('auth-email').textContent).toBe('none');
  });

  it('useAutoRefreshSession refreshes aged active access token and ignores non-access tokens', async () => {
    vi.useFakeTimers();
    const nowSec = Math.floor(Date.now() / 1000);
    const oldAccess = encodeFakeJwt({ iat: nowSec - 6000, exp: nowSec + 2000, purpose: 'access' });
    const resetJwt = encodeFakeJwt({ iat: nowSec - 6000, exp: nowSec + 2000, purpose: 'reset_password' });

    const getTokenSpy = vi.spyOn(authService, 'getToken').mockReturnValue(resetJwt);
    const refreshSpy = vi.spyOn(authService, 'refreshToken').mockResolvedValue('new-tok');

    render(<RefreshProbe />);

    await act(async () => {
      await vi.advanceTimersByTimeAsync(60_000);
    });
    expect(refreshSpy).not.toHaveBeenCalled();

    getTokenSpy.mockReturnValue(oldAccess);
    act(() => {
      window.dispatchEvent(new Event('keydown'));
    });

    await act(async () => {
      await vi.advanceTimersByTimeAsync(60_000);
    });
    expect(refreshSpy).toHaveBeenCalledTimes(1);
  });

  it('ForgotPasswordPage and ResetPasswordPage validate input and submit tokens cleanly', async () => {
    const forgotSpy = vi.spyOn(authService, 'forgotPassword').mockResolvedValue('Email sent.');
    const resetSpy = vi.spyOn(authService, 'resetPassword').mockResolvedValue('Password updated.');

    render(
      <MemoryRouter initialEntries={['/forgot-password']}>
        <ForgotPasswordPage />
      </MemoryRouter>,
    );

    fireEvent.click(screen.getByRole('button', { name: /Send Reset Link|Gửi/i }));
    expect(screen.getByText('Email is required.')).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText(/Email/i), { target: { value: 'user@example.com' } });
    fireEvent.click(screen.getByRole('button', { name: /Send Reset Link|Gửi/i }));
    await waitFor(() => expect(screen.getByText('Email sent.')).toBeInTheDocument());
    expect(forgotSpy).toHaveBeenCalledWith('user@example.com');

    render(
      <MemoryRouter initialEntries={['/reset-password?token=valid-reset-tok']}>
        <ResetPasswordPage />
      </MemoryRouter>,
    );

    fireEvent.change(screen.getByLabelText(/New Password/i), { target: { value: 'StrongPass1!' } });
    fireEvent.change(screen.getByLabelText(/Confirm Password/i), { target: { value: 'Different1!' } });
    fireEvent.click(screen.getByRole('button', { name: /Update Password/i }));
    expect(screen.getByText('Passwords do not match.')).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText(/Confirm Password/i), { target: { value: 'StrongPass1!' } });
    fireEvent.click(screen.getByRole('button', { name: /Update Password/i }));
    await waitFor(() => expect(screen.getByText(/Password updated\./)).toBeInTheDocument());
    expect(resetSpy).toHaveBeenCalledWith('valid-reset-tok', 'StrongPass1!');
  });

  it('AdminUsersPage renders users, toggles role on confirm, and handles force password reset modal', async () => {
    const initialUsers: authService.AuthUser[] = [
      { id: '11111111-1111-1111-1111-111111111111', email: 'member@example.com', role: 'user', status: 'active', created_at: '2026-12-01T00:00:00Z' },
    ];
    vi.spyOn(adminService, 'getAdminUsers').mockResolvedValue(initialUsers);
    const updateRoleSpy = vi.spyOn(adminService, 'updateAdminUserRole').mockResolvedValue({
      ...initialUsers[0],
      role: 'admin',
    });
    const forceResetSpy = vi.spyOn(adminService, 'forceResetUserPassword').mockResolvedValue('Password reset done.');
    vi.spyOn(window, 'confirm').mockReturnValue(true);

    render(
      <MemoryRouter>
        <AdminUsersPage />
      </MemoryRouter>,
    );

    await waitFor(() => expect(screen.getByText('member@example.com')).toBeInTheDocument());

    fireEvent.click(screen.getByRole('button', { name: 'admin:users.makeAdmin' }));
    await waitFor(() => expect(updateRoleSpy).toHaveBeenCalledWith(initialUsers[0].id, 'admin'));

    fireEvent.click(screen.getByRole('button', { name: /admin:users\.resetPw/ }));
    expect(screen.getByRole('heading', { name: /admin:users\.resetPassword/ })).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText('admin:users.newPassword'), { target: { value: 'abc' } });
    fireEvent.click(screen.getByRole('button', { name: 'admin:users.resetPassword' }));
    expect(screen.getByText('admin:users.errorPwLength')).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText('admin:users.newPassword'), { target: { value: 'NewStrong1!' } });
    fireEvent.change(screen.getByLabelText('admin:users.confirmPassword'), { target: { value: 'NewStrong1!' } });
    fireEvent.click(screen.getByRole('button', { name: 'admin:users.resetPassword' }));
    await waitFor(() => expect(screen.getByText('Password reset done.')).toBeInTheDocument());
    expect(forceResetSpy).toHaveBeenCalledWith(initialUsers[0].id, 'NewStrong1!');
  });
});
