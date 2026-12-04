import { API_BASE_URL } from '../config';

const TOKEN_KEY = 'auth_token';
export const AUTH_SESSION_INVALIDATED_EVENT = 'auth:session-invalidated';

export class AuthApiError extends Error {
  status: number;
  code?: string;
  retryAfterSeconds?: number;

  constructor(
    message: string,
    status: number,
    code?: string,
    retryAfterSeconds?: number,
  ) {
    super(message);
    this.name = 'AuthApiError';
    this.status = status;
    this.code = code;
    this.retryAfterSeconds = retryAfterSeconds;
  }
}

function notifySessionInvalidated(status: number, code?: string): void {
  if (typeof window !== 'undefined') {
    window.dispatchEvent(
      new CustomEvent(AUTH_SESSION_INVALIDATED_EVENT, {
        detail: { status, code },
      }),
    );
  }
}

async function parseApiError(response: Response, fallbackMessage: string): Promise<AuthApiError> {
  const err = await response.json().catch(() => null);
  const rawRetryAfter = response.headers.get('Retry-After');
  let retryAfterSeconds: number | undefined;
  if (rawRetryAfter) {
    const parsed = Number.parseInt(rawRetryAfter, 10);
    if (Number.isFinite(parsed) && parsed > 0) {
      retryAfterSeconds = parsed;
    }
  }
  const detail =
    err && typeof err.detail === 'string' && err.detail.trim()
      ? err.detail
      : fallbackMessage;
  const code = err && typeof err.code === 'string' ? err.code : undefined;
  return new AuthApiError(detail, response.status, code, retryAfterSeconds);
}

export interface AuthUser {
  id: string;
  email: string;
  role: 'admin' | 'user';
  status: string;
  created_at: string;
  last_login_at?: string | null;
  avatar_url?: string | null;
}

export interface GuestWatchEntryPayload {
  movie_id: string;
  current_time_seconds: number;
  duration_seconds: number;
  progress_percent: number;
}

export interface LoginData {
  email: string;
  password: string;
  guest_history?: GuestWatchEntryPayload[];
}

export interface RegisterData {
  email: string;
  password: string;
}

export const getToken = (): string | null => {
  return localStorage.getItem(TOKEN_KEY);
};

export const setToken = (token: string): void => {
  localStorage.setItem(TOKEN_KEY, token);
};

export const removeToken = (): void => {
  localStorage.removeItem(TOKEN_KEY);
};

export const registerUser = async (data: RegisterData): Promise<AuthUser> => {
  const response = await fetch(`${API_BASE_URL}/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!response.ok) {
    throw await parseApiError(response, 'Registration failed');
  }
  return response.json();
};

export const loginUser = async (data: LoginData): Promise<string> => {
  const response = await fetch(`${API_BASE_URL}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!response.ok) {
    throw await parseApiError(response, 'Login failed');
  }
  const result = await response.json();
  const token = result.access_token as string;
  setToken(token);
  return token;
};

export const fetchCurrentUser = async (): Promise<AuthUser> => {
  const token = getToken();
  if (!token) {
    throw new AuthApiError('No token', 401, 'auth_not_authenticated');
  }
  const response = await fetch(`${API_BASE_URL}/auth/me`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!response.ok) {
    const apiErr = await parseApiError(response, 'Not authenticated');
    if (response.status === 401 || response.status === 403) {
      removeToken();
      notifySessionInvalidated(response.status, apiErr.code);
    }
    throw apiErr;
  }
  return response.json();
};

export const logoutUser = (): void => {
  removeToken();
};

export const forgotPassword = async (email: string): Promise<string> => {
  const response = await fetch(`${API_BASE_URL}/auth/forgot-password`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email }),
  });
  if (!response.ok) {
    throw await parseApiError(response, 'Failed to send reset email');
  }
  const data = await response.json();
  return data.message;
};

export const resetPassword = async (token: string, newPassword: string): Promise<string> => {
  const response = await fetch(`${API_BASE_URL}/auth/reset-password`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ token, new_password: newPassword }),
  });
  if (!response.ok) {
    throw await parseApiError(response, 'Failed to reset password');
  }
  const data = await response.json();
  return data.message;
};

/**
 * Sliding Session — exchange the current valid JWT for a fresh one.
 * Clears the stored token and notifies auth state when the backend rejects the
 * session with 401 or 403 so expired, revoked, or locked sessions do not loop.
 */
export const refreshToken = async (): Promise<string | null> => {
  const currentToken = getToken();
  if (!currentToken) return null;

  try {
    const response = await fetch(`${API_BASE_URL}/auth/refresh`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${currentToken}` },
    });
    if (!response.ok) {
      if (response.status === 401 || response.status === 403) {
        const errBody = await response.json().catch(() => null);
        const code = errBody && typeof errBody.code === 'string' ? errBody.code : undefined;
        removeToken();
        notifySessionInvalidated(response.status, code);
      }
      return null;
    }
    const data = await response.json();
    const newToken = data.access_token as string;
    setToken(newToken);
    return newToken;
  } catch {
    return null; // network error — don't disrupt the user
  }
};


// ─── Avatar ─────────────────────────────────────────────────────────────────

export const uploadAvatar = async (file: File): Promise<AuthUser> => {
  const token = getToken();
  if (!token) throw new Error('Not authenticated');

  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE_URL}/users/me/avatar`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${token}` },
    body: formData,
  });
  if (!response.ok) {
    throw await parseApiError(response, 'Failed to upload avatar');
  }
  return response.json();
};


// ─── Password change ────────────────────────────────────────────────────────

export const requestPasswordChange = async (
  currentPassword: string,
  newPassword: string,
): Promise<string> => {
  const token = getToken();
  if (!token) throw new AuthApiError('Not authenticated', 401, 'auth_not_authenticated');

  const response = await fetch(`${API_BASE_URL}/auth/change-password-request`, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${token}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      current_password: currentPassword,
      new_password: newPassword,
    }),
  });
  if (!response.ok) {
    throw await parseApiError(response, 'Failed to request password change');
  }
  const data = await response.json();
  return data.message;
};

export const confirmPasswordChange = async (token: string): Promise<string> => {
  const response = await fetch(`${API_BASE_URL}/auth/change-password-confirm`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ token }),
  });
  if (!response.ok) {
    throw await parseApiError(response, 'Failed to confirm password change');
  }
  const data = await response.json();
  return data.message;
};
