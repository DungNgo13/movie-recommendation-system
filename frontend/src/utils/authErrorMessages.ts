import type { TFunction } from 'i18next';
import { AuthApiError } from '../services/authService';

const CODE_TO_I18N_KEY: Readonly<Record<string, string>> = {
  auth_account_suspect: 'auth:errors.accountSuspect',
  auth_account_inactive: 'auth:errors.accountInactive',
  auth_invalid_credentials: 'auth:errors.invalidCredentials',
  auth_invalid_confirmation_token: 'auth:errors.invalidConfirmationToken',
  auth_invalid_token_purpose: 'auth:errors.invalidTokenPurpose',
  auth_session_revoked: 'auth:errors.sessionRevoked',
  auth_invalid_token: 'auth:errors.invalidToken',
  auth_not_authenticated: 'auth:errors.notAuthenticated',
};

const DETAIL_TO_I18N_KEY: Readonly<Record<string, string>> = {
  'Email already registered': 'auth:errors.emailAlreadyRegistered',
  'Invalid or expired reset token.': 'auth:errors.invalidResetToken',
};

export function getAuthErrorMessage(
  err: unknown,
  t: TFunction,
  fallbackMessage: string,
): string {
  if (err instanceof AuthApiError) {
    if (err.code === 'auth_rate_limited') {
      if (err.retryAfterSeconds && err.retryAfterSeconds > 0) {
        return t('auth:errors.rateLimitedWithRetry', {
          seconds: err.retryAfterSeconds,
          defaultValue: 'Too many attempts. Please wait {{seconds}} seconds and try again.',
        });
      }
      return t(
        'auth:errors.rateLimited',
        'Too many attempts. Please wait a moment and try again.',
      );
    }

    if (err.code && CODE_TO_I18N_KEY[err.code]) {
      return t(CODE_TO_I18N_KEY[err.code], err.message);
    }

    if (err.message && DETAIL_TO_I18N_KEY[err.message]) {
      return t(DETAIL_TO_I18N_KEY[err.message], err.message);
    }

    return err.message || fallbackMessage;
  }

  if (err instanceof Error && err.message) {
    return err.message;
  }
  return fallbackMessage;
}
