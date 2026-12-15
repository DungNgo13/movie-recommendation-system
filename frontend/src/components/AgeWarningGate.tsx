import React, { useId } from 'react';
import { useTranslation } from 'react-i18next';
import { AgeRatingBadge } from './AgeRatingBadge';

interface AgeWarningGateProps {
  ageRating: 'PG16' | 'PG18';
  movieTitle: string;
  contentWarning?: string | null;
  onConfirm: () => void;
  onCancel: () => void;
}

export const AgeWarningGate: React.FC<AgeWarningGateProps> = ({
  ageRating,
  movieTitle,
  contentWarning,
  onConfirm,
  onCancel,
}) => {
  const { t } = useTranslation('movies');
  const titleId = useId();
  const descId = useId();

  const isPg18 = ageRating === 'PG18';
  const heading = isPg18
    ? t('movies:ageRating.warningTitlePg18', 'Age Advisory — 18+')
    : t('movies:ageRating.warningTitlePg16', 'Age Advisory — 16+');

  const body = isPg18
    ? t(
        'movies:ageRating.warningBodyPg18',
        'Content intended for viewers aged 18 and above.'
      )
    : t(
        'movies:ageRating.warningBodyPg16',
        'Content intended for viewers aged 16 and above.'
      );

  const confirmText = isPg18
    ? t('movies:ageRating.confirmPg18', 'I am 18 or older — Continue')
    : t('movies:ageRating.confirmPg16', 'I am 16 or older — Continue');

  const trimmedWarning = contentWarning?.trim() || null;

  const handleKeyDown = (e: React.KeyboardEvent<HTMLDivElement>) => {
    if (e.key === 'Escape') {
      e.preventDefault();
      onCancel();
    }
  };

  return (
    <div
      className={`age-warning-gate age-warning-gate--${isPg18 ? 'pg18' : 'pg16'}`}
      role="alertdialog"
      aria-modal="false"
      aria-labelledby={titleId}
      aria-describedby={descId}
      onKeyDown={handleKeyDown}
      data-testid="age-warning-gate"
      data-age-rating={ageRating}
    >
      <div className="age-warning-gate__card">
        <div className="age-warning-gate__header">
          <AgeRatingBadge ageRating={ageRating} />
          <h2 id={titleId} className="age-warning-gate__title">
            {heading}
          </h2>
        </div>

        <p className="age-warning-gate__movie-title">{movieTitle}</p>

        <p id={descId} className="age-warning-gate__body">
          {body}
        </p>

        {trimmedWarning && (
          <div className="age-warning-gate__custom" data-testid="age-warning-custom">
            <strong className="age-warning-gate__custom-label">
              {t('movies:ageRating.customWarningLabel', 'Content note:')}{' '}
            </strong>
            <span>{trimmedWarning}</span>
          </div>
        )}

        <p className="age-warning-gate__disclaimer">
          {t(
            'movies:ageRating.selfDeclarationNote',
            'Advisory notice only — continuing confirms self-declared viewer eligibility and does not verify legal age.'
          )}
        </p>

        <div className="age-warning-gate__actions">
          <button
            type="button"
            className="age-warning-gate__confirm-btn"
            onClick={onConfirm}
            data-testid="age-warning-confirm"
          >
            {confirmText}
          </button>
          <button
            type="button"
            className="age-warning-gate__cancel-btn"
            onClick={onCancel}
            data-testid="age-warning-cancel"
          >
            {t('movies:ageRating.goBack', 'Go back')}
          </button>
        </div>
      </div>
    </div>
  );
};
