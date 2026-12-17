import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import enAuth from '../i18n/locales/en/auth.json';
import viAuth from '../i18n/locales/vi/auth.json';
import { AuthApiError, setToken, getToken } from '../services/authService';

let mockLang: 'en' | 'vi' = 'en';

vi.mock('react-i18next', () => ({
  useTranslation: () => ({
    t: (key: string, defaultOrOpts?: string | Record<string, unknown>, maybeOpts?: Record<string, unknown>) => {
      const bareKey = key.includes(':') ? key.split(':')[1] : key;
      const source = (mockLang === 'vi' ? viAuth : enAuth) as Record<string, unknown>;
      let cur: unknown = source;
      for (const seg of bareKey.split('.')) {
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

const mockRefreshUser = vi.fn().mockResolvedValue(undefined);
const mockLogout = vi.fn();

vi.mock('../hooks/useAuthHook', () => ({
  useAuth: () => ({
    user: null,
    loading: false,
    refreshUser: mockRefreshUser,
    logout: mockLogout,
  }),
}));

const mockLoginUser = vi.fn();
const mockRegisterUser = vi.fn();
const mockForgotPassword = vi.fn();
const mockResetPassword = vi.fn();
const mockConfirmPasswordChange = vi.fn();

vi.mock('../services/authService', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../services/authService')>();
  return {
    ...actual,
    loginUser: (...args: unknown[]) => mockLoginUser(...args),
    registerUser: (...args: unknown[]) => mockRegisterUser(...args),
    forgotPassword: (...args: unknown[]) => mockForgotPassword(...args),
    resetPassword: (...args: unknown[]) => mockResetPassword(...args),
    confirmPasswordChange: (...args: unknown[]) => mockConfirmPasswordChange(...args),
  };
});

import LoginPage from './LoginPage';
import RegisterPage from './RegisterPage';
import ForgotPasswordPage from './ForgotPasswordPage';
import ResetPasswordPage from './ResetPasswordPage';
import ConfirmPasswordChangePage from './ConfirmPasswordChangePage';

describe('AuthSecurityFlows UI compatibility', () => {
  beforeEach(() => {
    mockLang = 'en';
    localStorage.clear();
    vi.clearAllMocks();
  });

  it('displays locked-account recovery CTA on suspect login failure in EN and VI', async () => {
    mockLoginUser.mockRejectedValue(
      new AuthApiError('Locked', 403, 'auth_account_suspect'),
    );

    const { rerender } = render(
      <MemoryRouter>
        <LoginPage />
      </MemoryRouter>,
    );

    fireEvent.change(screen.getByLabelText('Email'), { target: { value: 'a@b.com' } });
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'StrongPass1!' } });
    fireEvent.click(screen.getByRole('button', { name: 'Sign In' }));

    await waitFor(() => {
      expect(screen.getByText(enAuth.errors.accountSuspect)).toBeInTheDocument();
    });
    expect(screen.getByRole('link', { name: enAuth.login.recoverLockedAccount })).toHaveAttribute(
      'href',
      '/forgot-password',
    );

    mockLang = 'vi';
    rerender(
      <MemoryRouter>
        <LoginPage />
      </MemoryRouter>,
    );
    fireEvent.click(screen.getByRole('button', { name: viAuth.login.submit }));
    await waitFor(() => {
      expect(screen.getByText(viAuth.errors.accountSuspect)).toBeInTheDocument();
    });
  });

  it('shows localized rate-limit feedback with Retry-After seconds', async () => {
    mockLang = 'vi';
    mockLoginUser.mockRejectedValue(
      new AuthApiError('Too many requests', 429, 'auth_rate_limited', 45),
    );

    render(
      <MemoryRouter>
        <LoginPage />
      </MemoryRouter>,
    );

    fireEvent.change(screen.getByLabelText('Email'), { target: { value: 'a@b.com' } });
    fireEvent.change(screen.getByLabelText('Mật khẩu'), { target: { value: 'StrongPass1!' } });
    fireEvent.click(screen.getByRole('button', { name: viAuth.login.submit }));

    await waitFor(() => {
      expect(screen.getByText(/45 giây/i)).toBeInTheDocument();
    });
  });

  it('clears stale session token on password-change confirmation success and formats replay errors', async () => {
    setToken('old-pre-change-token');
    mockConfirmPasswordChange.mockResolvedValueOnce('Password changed successfully.');

    const { unmount } = render(
      <MemoryRouter initialEntries={['/confirm-password-change?token=valid-nonce-jwt']}>
        <ConfirmPasswordChangePage />
      </MemoryRouter>,
    );

    await waitFor(() => {
      expect(screen.getByText(/Password changed successfully\./)).toBeInTheDocument();
    });
    expect(getToken()).toBeNull();
    expect(mockLogout).toHaveBeenCalledTimes(1);
    unmount();

    mockConfirmPasswordChange.mockRejectedValueOnce(
      new AuthApiError('Replay', 400, 'auth_invalid_confirmation_token'),
    );
    render(
      <MemoryRouter initialEntries={['/confirm-password-change?token=replayed-jwt']}>
        <ConfirmPasswordChangePage />
      </MemoryRouter>,
    );
    await waitFor(() => {
      expect(screen.getByText(enAuth.errors.invalidConfirmationToken)).toBeInTheDocument();
    });
  });

  it('localizes Register -> Login CTA, password checklist, ForgotPassword, and ResetPassword in Vietnamese (UAT-07..UAT-09)', async () => {
    mockLang = 'vi';
    mockRegisterUser.mockResolvedValueOnce({ id: 'u-vi', email: 'vi@example.com' });

    render(
      <MemoryRouter initialEntries={['/register']}>
        <Routes>
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/login" element={<LoginPage />} />
        </Routes>
      </MemoryRouter>,
    );

    expect(screen.getByLabelText('Xác nhận mật khẩu')).toBeInTheDocument();
    expect(screen.getByPlaceholderText('Nhập lại mật khẩu')).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText('Email'), { target: { value: 'vi@example.com' } });
    fireEvent.change(screen.getByLabelText('Mật khẩu'), { target: { value: 'abc' } });

    const items = document.querySelectorAll('.password-req');
    expect(items.length).toBeGreaterThanOrEqual(5);
    items.forEach((li) => {
      const icon = li.querySelector('.password-req__icon');
      const srStatus = li.querySelector('.password-req__sr-status');
      const text = li.querySelector('.password-req__text');
      expect(icon).toHaveAttribute('aria-hidden', 'true');
      expect(['✓', '✕']).toContain(icon?.textContent);
      expect(srStatus?.textContent).toMatch(/^(Đạt|Chưa đạt): $/);
      expect(text?.textContent?.trim().length).toBeGreaterThan(0);
    });

    fireEvent.change(screen.getByLabelText('Mật khẩu'), { target: { value: 'StrongPass1!' } });
    fireEvent.change(screen.getByLabelText('Xác nhận mật khẩu'), { target: { value: 'StrongPass1!' } });
    fireEvent.click(screen.getByRole('button', { name: 'Tạo tài khoản' }));

    await waitFor(() => {
      expect(screen.getByText('Đăng ký thành công. Vui lòng đăng nhập.')).toBeInTheDocument();
    });

    const signInBtn = screen.getByRole('button', { name: 'Đăng nhập' });
    const registerCta = screen.getByRole('link', { name: 'Đăng ký' });
    const forgotLink = screen.getByRole('link', { name: 'Quên mật khẩu?' });
    expect(signInBtn).toHaveClass('btn', 'btn--primary', 'auth-submit');
    expect(registerCta).toHaveClass('btn', 'btn--outline', 'auth-register-cta');
    expect(forgotLink).toHaveClass('auth-forgot-password__link');

    const { unmount: unmountForgot } = render(
      <MemoryRouter initialEntries={['/forgot-password']}>
        <ForgotPasswordPage />
      </MemoryRouter>,
    );
    expect(screen.getByText(viAuth.forgotPassword.description)).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Quay lại Đăng nhập' })).toBeInTheDocument();
    unmountForgot();

    mockResetPassword.mockResolvedValueOnce('Password has been reset successfully.');
    render(
      <MemoryRouter initialEntries={['/reset-password?token=tok-vi']}>
        <ResetPasswordPage />
      </MemoryRouter>,
    );
    expect(screen.getByText(viAuth.resetPassword.description)).toBeInTheDocument();
    expect(screen.getByLabelText('Xác nhận mật khẩu')).toBeInTheDocument();
    expect(screen.getByPlaceholderText('Nhập lại mật khẩu')).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText('Mật khẩu mới'), { target: { value: 'StrongPass1!' } });
    fireEvent.change(screen.getByLabelText('Xác nhận mật khẩu'), { target: { value: 'StrongPass1!' } });
    fireEvent.click(screen.getByRole('button', { name: 'Cập nhật mật khẩu' }));

    await waitFor(() => {
      expect(screen.getByText('Đặt lại mật khẩu thành công.')).toBeInTheDocument();
    });
    expect(screen.getByRole('link', { name: 'Đăng nhập ngay' })).toBeInTheDocument();
  });
});
