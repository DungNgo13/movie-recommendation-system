import React from 'react';
import { useTranslation } from 'react-i18next';
import type { AgeRating } from '../models/types';

interface AgeRatingBadgeProps {
  ageRating?: AgeRating | string | null;
  /** When true, renders a neutral "Unclassified" pill for null/empty values (used on Detail page, omitted on cards). */
  showUnclassified?: boolean;
  className?: string;
}

export const AgeRatingBadge: React.FC<AgeRatingBadgeProps> = ({
  ageRating,
  showUnclassified = false,
  className = '',
}) => {
  const { t } = useTranslation('movies');

  if (!ageRating) {
    if (!showUnclassified) {
      return null;
    }
    const label = t('movies:ageRating.badgeUnclassified', 'Unclassified');
    const aria = t('movies:ageRating.ariaUnclassified', 'Unclassified movie');
    return (
      <span
        className={`age-rating-badge age-rating-badge--unclassified ${className}`.trim()}
        aria-label={aria}
        title={aria}
        data-age-rating="UNCLASSIFIED"
      >
        {label}
      </span>
    );
  }

  if (ageRating === 'PG18') {
    const label = t('movies:ageRating.badgePg18', '18+');
    const aria = t(
      'movies:ageRating.ariaPg18',
      'Rated 18+ — Content intended for viewers aged 18 and above'
    );
    return (
      <span
        className={`age-rating-badge age-rating-badge--pg18 ${className}`.trim()}
        aria-label={aria}
        title={aria}
        data-age-rating="PG18"
      >
        {label}
      </span>
    );
  }

  if (ageRating === 'PG16') {
    const label = t('movies:ageRating.badgePg16', '16+');
    const aria = t(
      'movies:ageRating.ariaPg16',
      'Rated 16+ — Content intended for viewers aged 16 and above'
    );
    return (
      <span
        className={`age-rating-badge age-rating-badge--pg16 ${className}`.trim()}
        aria-label={aria}
        title={aria}
        data-age-rating="PG16"
      >
        {label}
      </span>
    );
  }

  if (ageRating === 'GENERAL') {
    const label = t('movies:ageRating.badgeGeneral', 'General');
    const aria = t('movies:ageRating.ariaGeneral', 'General audiences');
    return (
      <span
        className={`age-rating-badge age-rating-badge--general ${className}`.trim()}
        aria-label={aria}
        title={aria}
        data-age-rating="GENERAL"
      >
        {label}
      </span>
    );
  }

  return null;
};
