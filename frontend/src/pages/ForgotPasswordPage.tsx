import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { forgotPassword } from '../services/authService';
import { getAuthErrorMessage } from '../utils/authErrorMessages';
import { useTranslation } from 'react-i18next';

const ForgotPasswordPage: React.FC = () => {
  const [email, setEmail] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const { t } = useTranslation(['auth', 'common']);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);

    if (!email.trim()) {
      setError(t("auth:validation.emailRequired", "Email is required."));
      return;
    }

    try {
      setSubmitting(true);
      const message = await forgotPassword(email.trim());
      setSuccess(
        message === 'If that email is registered, a reset link has been sent.'
          ? t("auth:forgotPassword.successMessage", message)
          : message,
      );
    } catch (err) {
      setError(getAuthErrorMessage(err, t, t("auth:forgotPassword.sendFailed", "Failed to send reset email")));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="auth-page">
      <form className="auth-form" onSubmit={handleSubmit}>
        <h1>{t("auth:forgotPassword.title", "Reset Password")}</h1>
        <p className="auth-description">
          {t("auth:forgotPassword.description", "Enter your email address and we'll send you a link to reset your password.")}
        </p>

        {success && <div className="auth-success-message">{success}</div>}
        {error && <p className="auth-error">{error}</p>}

        <div className="auth-field">
          <label htmlFor="forgot-email">{t("auth:forgotPassword.email", "Email Address")}</label>
          <input
            id="forgot-email"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="your@email.com"
          />
        </div>

        <button type="submit" className="btn btn--primary auth-submit" disabled={submitting}>
          {submitting ? t("auth:forgotPassword.sending", "Sending...") : t("auth:forgotPassword.submit", "Send Reset Link")}
        </button>

        <p className="auth-link">
          <Link to="/login">{t("auth:forgotPassword.backToLogin", "Back to Login")}</Link>
        </p>
      </form>
    </div>
  );
};

export default ForgotPasswordPage;
