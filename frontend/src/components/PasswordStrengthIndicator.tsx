import React from 'react';
import { validatePassword } from '../utils/passwordValidator';
import { useTranslation } from 'react-i18next';

interface PasswordStrengthIndicatorProps {
  password: string;
  email?: string;
}

const PasswordStrengthIndicator: React.FC<PasswordStrengthIndicatorProps> = ({
  password,
  email,
}) => {
  const { t } = useTranslation(['auth']);

  if (!password) return null;

  const requirements = validatePassword(password, email);
  const metCount = requirements.filter((r) => r.met).length;
  const totalCount = requirements.length;
  const strengthPercent = totalCount > 0 ? (metCount / totalCount) * 100 : 0;

  let strengthLabel = t("auth:profile.password.strength.weak", "Weak");
  let strengthLevel: 'weak' | 'medium' | 'strong' = 'weak';
  if (strengthPercent >= 100) {
    strengthLabel = t("auth:profile.password.strength.strong", "Strong");
    strengthLevel = 'strong';
  } else if (strengthPercent >= 60) {
    strengthLabel = t("auth:profile.password.strength.medium", "Medium");
    strengthLevel = 'medium';
  }

  return (
    <div className="password-strength" id="password-strength-indicator">
      {/* Strength bar */}
      <div className="password-strength-bar">
        <div
          className={`password-strength-bar__fill password-strength-bar__fill--${strengthLevel}`}
          style={{ width: `${strengthPercent}%` }}
        />
      </div>
      <span className={`password-strength-label password-strength-label--${strengthLevel}`}>
        {strengthLabel}
      </span>

      {/* Requirements checklist */}
      <ul className="password-requirements">
        {requirements.map((req) => {
          const statusLabel = req.met
            ? t("auth:profile.password.strength.pass", "Pass")
            : t("auth:profile.password.strength.fail", "Fail");
          const reqText = t(`auth:profile.password.requirements.${req.key}`, req.label);
          return (
            <li
              key={req.key}
              className={`password-req ${req.met ? 'password-req--met' : 'password-req--unmet'}`}
            >
              <span className="password-req__icon" aria-hidden="true">
                {req.met ? '✓' : '✕'}
              </span>
              <span className="password-req__sr-status">{statusLabel}: </span>
              <span className="password-req__text">{reqText}</span>
            </li>
          );
        })}
      </ul>
    </div>
  );
};

export default PasswordStrengthIndicator;
