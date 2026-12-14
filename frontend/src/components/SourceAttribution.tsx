import React from 'react';
import type { Movie, MovieAsset } from '../models';
import { useTranslation } from 'react-i18next';

interface SourceData {
  source_name?: string | null;
  source_url?: string | null;
  license_type?: string | null;
  license_url?: string | null;
  attribution?: string | null;
  is_public_domain?: boolean;
}

interface SourceAttributionProps {
  /** Pass either a movie or an individual asset — both carry the same source fields */
  movie?: Movie;
  asset?: MovieAsset;
  /** Optional label shown as the heading (default: "Source and License") */
  label?: string;
}

const ExternalLinkIcon: React.FC = () => (
  <svg
    className="source-attribution__external-icon"
    viewBox="0 0 16 16"
    fill="none"
    stroke="currentColor"
    strokeWidth="1.75"
    strokeLinecap="round"
    strokeLinejoin="round"
    aria-hidden="true"
  >
    <path d="M6.5 3.5H3.5a1 1 0 0 0-1 1v8a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1v-3" />
    <path d="M9.5 2.5h4v4" />
    <path d="M13.5 2.5L7.5 8.5" />
  </svg>
);

/**
 * Displays source, license, and attribution information.
 * Accepts either a Movie or a MovieAsset — renders nothing if all source fields are empty.
 */
const SourceAttribution: React.FC<SourceAttributionProps> = ({ movie, asset, label }) => {
  const { t } = useTranslation(['movies']);
  const data: SourceData = asset ?? movie ?? {};

  const {
    source_name,
    source_url,
    license_type,
    license_url,
    attribution,
    is_public_domain,
  } = data;

  // Don't render anything if there is no source data at all
  const hasAnyData = source_name || license_type || attribution || is_public_domain;
  if (!hasAnyData) return null;

  const isTmdb = source_name?.toLowerCase().includes('tmdb') ||
                 source_name?.toLowerCase().includes('the movie database');

  return (
    <aside className="source-attribution" id="source-attribution">
      <h3 className="source-attribution__heading">{label || t("movies:sourceAttribution.title", "Source and license")}</h3>

      <dl className="source-attribution__list">
        {source_name && (
          <>
            <dt>{t("movies:sourceAttribution.source", "Source")}</dt>
            <dd>
              {source_url ? (
                <a
                  href={source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="source-attribution__link"
                >
                  <span>{source_name}</span>
                  <ExternalLinkIcon />
                </a>
              ) : (
                source_name
              )}
            </dd>
          </>
        )}

        {license_type && (
          <>
            <dt>{t("movies:sourceAttribution.license", "License")}</dt>
            <dd>
              {license_url ? (
                <a
                  href={license_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="source-attribution__link"
                >
                  <span>{license_type}</span>
                  <ExternalLinkIcon />
                </a>
              ) : (
                license_type
              )}
              {is_public_domain && (
                <span className="source-attribution__badge">{t("movies:sourceAttribution.publicDomain", "Public Domain")}</span>
              )}
            </dd>
          </>
        )}

        {!license_type && is_public_domain && (
          <>
            <dt>{t("movies:sourceAttribution.license", "License")}</dt>
            <dd>
              <span className="source-attribution__badge">{t("movies:sourceAttribution.publicDomain", "Public Domain")}</span>
            </dd>
          </>
        )}

        {attribution && (
          <>
            <dt>{t("movies:sourceAttribution.attribution", "Attribution")}</dt>
            <dd className="source-attribution__text">{attribution}</dd>
          </>
        )}
      </dl>

      {isTmdb && (
        <p className="source-attribution__disclaimer">
          {t("movies:sourceAttribution.tmdbDisclaimer", "This product uses the TMDB API but is not endorsed or certified by TMDB.")}
        </p>
      )}
    </aside>
  );
};

export default SourceAttribution;
