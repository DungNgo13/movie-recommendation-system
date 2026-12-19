import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import LoginPage from './LoginPage';
import RegisterPage from './RegisterPage';

const navigateMock = vi.fn();
const refreshUserMock = vi.fn();
const loginUserMock = vi.fn();
const registerUserMock = vi.fn();
const removeTokenMock = vi.fn();

vi.mock('react-router-dom', async () => {
  const actual = await vi.importActual<typeof import('react-router-dom')>('react-router-dom');
  return {
    ...actual,
    useNavigate: () => navigateMock,
  };
});

vi.mock('../hooks/useAuthHook', () => ({
  useAuth: () => ({ refreshUser: refreshUserMock }),
}));

vi.mock('../services/authService', async () => {
  const actual = await vi.importActual<typeof import('../services/authService')>('../services/authService');
  return {
    ...actual,
    loginUser: (...a: unknown[]) => loginUserMock(...a),
    registerUser: (...a: unknown[]) => registerUserMock(...a),
    removeToken: () => removeTokenMock(),
  };
});

vi.mock('../services/continueWatchingService', () => ({
  getGuestWatchHistory: () => [{ movie_id: 'm1', playback_position_seconds: 12, duration_seconds: 100, progress_percent: 12 }],
  clearGuestWatchHistory: vi.fn(),
}));

vi.mock('../services/favoriteService', () => ({
  getGuestFavoriteIds: () => ['m1'],
  mergeGuestFavorites: vi.fn().mockResolvedValue(1),
  clearGuestFavorites: vi.fn(),
}));

describe('LoginPage and RegisterPage', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('LoginPage validates empty inputs and merges guest data before navigating home', async () => {
    loginUserMock.mockResolvedValueOnce({ access_token: 'tok' });
    refreshUserMock.mockResolvedValueOnce(undefined);

    render(<MemoryRouter><LoginPage /></MemoryRouter>);

    fireEvent.click(screen.getByRole('button', { name: 'Sign In' }));
    expect(screen.getByText('Email is required.')).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText('Email'), { target: { value: 'user@example.com' } });
    fireEvent.click(screen.getByRole('button', { name: 'Sign In' }));
    expect(screen.getByText('Password is required.')).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'StrongPass1!' } });
    fireEvent.click(screen.getByRole('button', { name: 'Sign In' }));

    await waitFor(() => expect(navigateMock).toHaveBeenCalledWith('/'));
    expect(screen.getByRole('button', { name: 'Sign In' })).toHaveClass('btn--primary', 'auth-submit');
    expect(screen.getByRole('link', { name: 'Sign up' })).toHaveClass('btn', 'btn--outline', 'auth-register-cta');
    expect(screen.getByRole('link', { name: 'Forgot password?' })).toHaveClass('auth-forgot-password__link');
    expect(loginUserMock).toHaveBeenCalledWith(expect.objectContaining({
      email: 'user@example.com',
      guest_history: [expect.objectContaining({ movie_id: 'm1', current_time_seconds: 12 })],
    }));
  });

  it('RegisterPage validates inputs and navigates to /login upon successful registration', async () => {
    registerUserMock.mockResolvedValueOnce({ id: 'u1', email: 'new@example.com' });

    render(<MemoryRouter><RegisterPage /></MemoryRouter>);

    fireEvent.click(screen.getByRole('button', { name: 'Register' }));
    expect(screen.getByText('Email is required.')).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText('Email'), { target: { value: 'new@example.com' } });
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'StrongPass1!' } });
    fireEvent.change(screen.getByLabelText('Confirm Password'), { target: { value: 'Different1!' } });
    fireEvent.click(screen.getByRole('button', { name: 'Register' }));
    expect(screen.getByText('Passwords do not match.')).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText('Confirm Password'), { target: { value: 'StrongPass1!' } });
    fireEvent.click(screen.getByRole('button', { name: 'Register' }));

    await waitFor(() => expect(navigateMock).toHaveBeenCalledWith('/login', expect.anything()));
    expect(removeTokenMock).toHaveBeenCalled();
  });
});
