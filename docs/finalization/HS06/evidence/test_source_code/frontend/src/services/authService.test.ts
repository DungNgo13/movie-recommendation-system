import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import {
  AUTH_SESSION_INVALIDATED_EVENT,
  AuthApiError,
  confirmPasswordChange,
  fetchCurrentUser,
  getToken,
  loginUser,
  refreshToken,
  removeToken,
  setToken,
} from './authService';

describe('authService security compatibility', () => {
  beforeEach(() => {
    localStorage.clear();
    vi.restoreAllMocks();
  });

  afterEach(() => {
    localStorage.clear();
  });

  it('captures status, code, and Retry-After on 429 rate-limited login responses', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(
        new Response(
          JSON.stringify({
            detail: 'Too many authentication requests.',
            code: 'auth_rate_limited',
          }),
          {
            status: 429,
            headers: {
              'Content-Type': 'application/json',
              'Retry-After': '42',
            },
          },
        ),
      ),
    );

    await expect(
      loginUser({ email: 'user@example.com', password: 'Password1!' }),
    ).rejects.toMatchObject({
      name: 'AuthApiError',
      status: 429,
      code: 'auth_rate_limited',
      retryAfterSeconds: 42,
    });
  });

  it('clears stored token and dispatches invalidation event when refresh gets 401 or 403', async () => {
    setToken('stale.jwt.token');
    const listener = vi.fn();
    window.addEventListener(AUTH_SESSION_INVALIDATED_EVENT, listener);

    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(
        new Response(
          JSON.stringify({ detail: 'Account temporarily locked', code: 'auth_account_suspect' }),
          { status: 403, headers: { 'Content-Type': 'application/json' } },
        ),
      ),
    );

    const next = await refreshToken();
    expect(next).toBeNull();
    expect(getToken()).toBeNull();
    expect(listener).toHaveBeenCalledTimes(1);

    window.removeEventListener(AUTH_SESSION_INVALIDATED_EVENT, listener);
  });

  it('clears token cleanly when /auth/me rejects a revoked or suspect session', async () => {
    setToken('revoked.jwt.token');
    const listener = vi.fn();
    window.addEventListener(AUTH_SESSION_INVALIDATED_EVENT, listener);

    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(
        new Response(
          JSON.stringify({ detail: 'Session has been revoked.', code: 'auth_session_revoked' }),
          { status: 401, headers: { 'Content-Type': 'application/json' } },
        ),
      ),
    );

    await expect(fetchCurrentUser()).rejects.toBeInstanceOf(AuthApiError);
    expect(getToken()).toBeNull();
    expect(listener).toHaveBeenCalledTimes(1);

    window.removeEventListener(AUTH_SESSION_INVALIDATED_EVENT, listener);
    removeToken();
  });

  it('surfaces structured error codes for replay or invalid confirmation links', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(
        new Response(
          JSON.stringify({
            detail: 'Invalid, expired, or already used confirmation token.',
            code: 'auth_invalid_confirmation_token',
          }),
          { status: 400, headers: { 'Content-Type': 'application/json' } },
        ),
      ),
    );

    await expect(confirmPasswordChange('used-token')).rejects.toMatchObject({
      status: 400,
      code: 'auth_invalid_confirmation_token',
    });
  });
});
