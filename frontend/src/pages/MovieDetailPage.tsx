import React, { useEffect, useState, useRef, useCallback } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { getLocalizedTitle, getLocalizedOverview, getLocalizedKeywordLabel } from '../utils/localizedMovie';
import type { AppLanguage } from '../i18n/languageStorage';
import type { Movie, MovieAsset, MovieListItem, SubtitleTrack } from '../models';
import { getMovieById, getMoviesByMetadata } from '../services/movieService';
import type { MetadataFilterType } from '../services/movieService';
import { getPublicSubtitles } from '../services/subtitleService';
import { API_BASE_URL, resolveMediaUrl } from '../config';
import {
  saveWatchProgress,
  saveWatchProgressBeacon,
  getWatchProgress,
  saveGuestWatchProgress,
  getGuestWatchProgressForMovie,
  isWatchCompleted,
  formatPlaybackTime,
} from '../services/continueWatchingService';
import { getMyRating, rateMovie } from '../services/ratingService';
import { getRecommendations } from '../services/recommendationService';
import type { RecommendedMovie } from '../services/recommendationService';
import { useFavorites } from '../hooks/useFavorites';
import { useAuth } from '../hooks/useAuthHook';
import RecommendationCard from '../components/RecommendationCard';
import MovieCard from '../components/MovieCard';
import HeartIcon from '../components/HeartIcon';
import StarRating from '../components/StarRating';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import HlsPlayer from '../components/HlsPlayer';
import SourceAttribution from '../components/SourceAttribution';
import { AgeRatingBadge } from '../components/AgeRatingBadge';
import { AgeWarningGate } from '../components/AgeWarningGate';

interface ActiveMetadataFilter {
  type: MetadataFilterType;
  value: string;
}

const PLACEHOLDER_IMAGE = '/placeholder-poster.svg';
// Save position every N seconds of playback change
const SAVE_INTERVAL_SECONDS = 15;
// Only prompt to resume if position is at least this many seconds in.
// Lowered to 3 so short videos (e.g. 31s) can show a resume prompt.
const MIN_RESUME_SECONDS = 3;

/** True when a recommendation came from the cold-start / popular fallback. */
const isColdStartRec = (movie: RecommendedMovie): boolean =>
  Boolean(movie.explanation?.is_cold_start) ||
  movie.explanation?.explanation_type === 'cold_start_recent' ||
  movie.score === 0 ||
  (movie.reason ?? '').toLowerCase().includes('popular movie') ||
  (movie.reason ?? '').toLowerCase().includes('recently released');

const MovieDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { user } = useAuth();
  const { t, i18n } = useTranslation(['movies', 'recommendation']);
  const [movie, setMovie] = useState<Movie | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [imageSrc, setImageSrc] = useState<string>(PLACEHOLDER_IMAGE);
  const [myRating, setMyRating] = useState<number | null>(null);
  const [personalizedRecs, setPersonalizedRecs] = useState<RecommendedMovie[]>([]);
  const [assets, setAssets] = useState<MovieAsset[]>([]);
  const [subtitles, setSubtitles] = useState<SubtitleTrack[]>([]);
  const [acknowledgedKey, setAcknowledgedKey] = useState<string | null>(null);

  // ── Metadata discovery mode ──────────────────────────────────────
  const [activeMetadataFilter, setActiveMetadataFilter] = useState<ActiveMetadataFilter | null>(null);
  const [metadataMovies, setMetadataMovies] = useState<MovieListItem[]>([]);
  const [metadataLoading, setMetadataLoading] = useState(false);
  const [metadataError, setMetadataError] = useState<string | null>(null);
  const metadataAbortRef = useRef<AbortController | null>(null);

  // Resume state
  const [initialTime, setInitialTime] = useState<number>(0);
  const [savedPosition, setSavedPosition] = useState<number>(0);
  const [showResumePrompt, setShowResumePrompt] = useState(false);

  // Refs to track save throttle without causing re-renders
  const lastSavedTimeRef = useRef<number>(0);
  const lastDurationRef = useRef<number>(0);

  // Called by HlsPlayer on every timeupdate (~4Hz).
  // Throttled: only saves to backend every SAVE_INTERVAL_SECONDS.
  // Falls through to guest localStorage save when no user is authenticated.
  const handleTimeUpdate = (currentTime: number, duration: number) => {
    if (!Number.isFinite(currentTime) || !Number.isFinite(duration) || duration <= 0) {
      if (import.meta.env.DEV) {
        console.debug('[watch-progress] save skipped — invalid values', {
          currentTime, duration, reason: 'non-finite or duration<=0',
        });
      }
      return;
    }
    lastDurationRef.current = duration;
    if (!movie) return;
    if (Math.abs(currentTime - lastSavedTimeRef.current) >= SAVE_INTERVAL_SECONDS) {
      lastSavedTimeRef.current = currentTime;
      if (import.meta.env.DEV) {
        console.debug('[watch-progress] save accepted', {
          movieId: movie.id, currentTime, duration, trigger: 'timeupdate',
        });
      }
      if (user) {
        saveWatchProgress(movie.id, currentTime, duration);
      } else {
        saveGuestWatchProgress(movie.id, currentTime, duration);
      }
    }
  };

  // Save immediately on pause
  const handlePause = (currentTime: number, duration: number) => {
    if (!movie || currentTime < 1) return;
    if (!Number.isFinite(currentTime) || !Number.isFinite(duration) || duration <= 0) return;
    lastSavedTimeRef.current = currentTime;
    lastDurationRef.current = duration;
    if (import.meta.env.DEV) {
      console.debug('[watch-progress] save accepted', {
        movieId: movie.id, currentTime, duration, trigger: 'pause',
      });
    }
    if (user) {
      saveWatchProgress(movie.id, currentTime, duration);
    } else {
      saveGuestWatchProgress(movie.id, currentTime, duration);
    }
  };

  // Save as completed when video ends
  const handleEnded = (duration: number) => {
    if (!movie) return;
    if (!Number.isFinite(duration) || duration <= 0) return;
    // Save at 100% — backend will mark is_completed = true
    if (user) {
      saveWatchProgress(movie.id, duration, duration);
    } else {
      saveGuestWatchProgress(movie.id, duration, duration);
    }
  };

  // Save on unmount (navigate away mid-watch)
  const movieRef = useRef<Movie | null>(null);
  movieRef.current = movie;
  const userRef = useRef(user);
  userRef.current = user;

  /**
   * Shared helper — saves current progress from refs.
   * @param beacon  Use keepalive/beacon transport (for page-exit events).
   */
  const saveProgressFromRefs = (beacon = false) => {
    const pos = lastSavedTimeRef.current;
    const dur = lastDurationRef.current;
    if (movieRef.current && Number.isFinite(pos) && Number.isFinite(dur) && pos > 1 && dur > 0) {
      if (import.meta.env.DEV) {
        console.debug('[watch-progress] save accepted', {
          movieId: movieRef.current.id, currentTime: pos, duration: dur,
          trigger: beacon ? 'page-exit (beacon)' : 'unmount',
        });
      }
      if (userRef.current) {
        if (beacon) {
          // Use keepalive fetch — survives page unload
          saveWatchProgressBeacon(movieRef.current.id, pos, dur);
        } else {
          saveWatchProgress(movieRef.current.id, pos, dur);
        }
      } else {
        saveGuestWatchProgress(movieRef.current.id, pos, dur);
      }
    }
  };

  // Save on: unmount, visibilitychange (tab hidden), beforeunload (page close)
  useEffect(() => {
    const handleVisibilityChange = () => {
      if (document.visibilityState === 'hidden') {
        // Use beacon transport — page may be closing
        saveProgressFromRefs(true);
      }
    };
    const handleBeforeUnload = () => {
      // Use beacon transport — regular fetch gets cancelled during unload
      saveProgressFromRefs(true);
    };

    document.addEventListener('visibilitychange', handleVisibilityChange);
    window.addEventListener('beforeunload', handleBeforeUnload);

    return () => {
      document.removeEventListener('visibilitychange', handleVisibilityChange);
      window.removeEventListener('beforeunload', handleBeforeUnload);
      // Final save on component unmount (route change) — regular fetch is fine here
      saveProgressFromRefs();
    };
  }, []);

  // Fetch personalized recommendations (only for authenticated users)
  useEffect(() => {
    if (!user) { setPersonalizedRecs([]); return; }
    getRecommendations(4).then(setPersonalizedRecs).catch(() => {});
  }, [user]);

  // Reset movie-specific metadata, subtitle & age-gate state when navigating to a different movie
  useEffect(() => {
    setActiveMetadataFilter(null);
    setMetadataMovies([]);
    setMetadataError(null);
    setMetadataLoading(false);
    metadataAbortRef.current?.abort();
    setAcknowledgedKey(null);
    setSubtitles([]);
    setShowResumePrompt(false);
    setSavedPosition(0);
    setInitialTime(0);
    lastSavedTimeRef.current = 0;
    lastDurationRef.current = 0;
  }, [id]);

  // Fetch metadata movies when filter changes
  useEffect(() => {
    if (!activeMetadataFilter || !movie) return;

    // Cancel previous metadata request
    metadataAbortRef.current?.abort();
    const controller = new AbortController();
    metadataAbortRef.current = controller;

    setMetadataLoading(true);
    setMetadataError(null);

    getMoviesByMetadata(
      { type: activeMetadataFilter.type, value: activeMetadataFilter.value },
      { excludeMovieId: movie.id, limit: 10, signal: controller.signal },
    )
      .then((items) => {
        if (!controller.signal.aborted) {
          setMetadataMovies(items);
          setMetadataLoading(false);
        }
      })
      .catch((err) => {
        if (controller.signal.aborted) return; // don't treat abort as error
        setMetadataError(err?.message || 'Failed to load metadata movies');
        setMetadataLoading(false);
      });

    return () => controller.abort();
  }, [activeMetadataFilter, movie]);

  // ── Metadata filter handler ──────────────────────────────────────
  const handleMetadataFilter = useCallback((type: MetadataFilterType, value: string) => {
    const trimmed = value.trim();
    if (!trimmed) return;
    setActiveMetadataFilter({ type, value: trimmed });
  }, []);

  const clearMetadataFilter = useCallback(() => {
    metadataAbortRef.current?.abort();
    setActiveMetadataFilter(null);
    setMetadataMovies([]);
    setMetadataError(null);
    setMetadataLoading(false);
  }, []);

  const isMetadataMode = activeMetadataFilter !== null;

  // Fetch movie + resume position
  useEffect(() => {
    const fetchMovie = async () => {
      if (!id) return;
      try {
        setLoading(true);
        setError(null);

        const data = await getMovieById(id);
        setMovie(data);
        setImageSrc(resolveMediaUrl(data.backdrop_url) || resolveMediaUrl(data.poster_url) || PLACEHOLDER_IMAGE);

        // Fetch per-asset license data and public WebVTT subtitles concurrently (non-blocking)
        const [, loadedSubtitles] = await Promise.all([
          fetch(`${API_BASE_URL}/movies/${id}/assets`)
            .then(async (assetRes) => {
              if (!assetRes.ok) return;
              const assetData = await assetRes.json();
              setAssets(assetData.items || []);
              const posterAsset = (assetData.items || []).find(
                (a: MovieAsset) => a.asset_type === 'poster' && a.media_rights_status !== 'blocked' && a.media_rights_status !== 'unknown' && a.url
              );
              const backdropAsset = (assetData.items || []).find(
                (a: MovieAsset) => a.asset_type === 'backdrop' && a.media_rights_status !== 'blocked' && a.media_rights_status !== 'unknown' && a.url
              );
              if (backdropAsset?.url || posterAsset?.url) {
                setImageSrc(backdropAsset?.url || posterAsset?.url || data.backdrop_url || data.poster_url || PLACEHOLDER_IMAGE);
              }
            })
            .catch(() => {
              // Non-blocking — assets endpoint is optional
            }),
          getPublicSubtitles(id).catch(() => []),
        ]);
        setSubtitles(loadedSubtitles);

        if (user) {
          try {
            const progress = await getWatchProgress(data.id);
            const pos = progress.current_time_seconds;
            if (import.meta.env.DEV) {
              console.debug('[watch-progress] resume check', {
                movieId: data.id, savedPosition: pos,
                isCompleted: progress.is_completed,
                meetsMinimum: pos >= MIN_RESUME_SECONDS,
              });
            }
            if (pos >= MIN_RESUME_SECONDS && !progress.is_completed) {
              setSavedPosition(pos);
              setShowResumePrompt(true);
            }
          } catch {
            // Non-blocking
          }
        } else {
          // Guest: check localStorage for a saved resume position
          const guestProgress = getGuestWatchProgressForMovie(data.id);
          if (
            guestProgress &&
            guestProgress.playback_position_seconds >= MIN_RESUME_SECONDS &&
            !isWatchCompleted(guestProgress.progress_percent)
          ) {
            setSavedPosition(guestProgress.playback_position_seconds);
            setShowResumePrompt(true);
          }
        }

        // NOTE: Do NOT call recordWatch(data.id, 0) here.
        // The old call reset playback_position_seconds to 0 in the database,
        // destroying the saved resume position that was just fetched above.
        // The watch_progress save during actual playback already creates/updates
        // the history record via the upsert in save_watch_progress.
      } catch {
        setError('movies:detail.fetchError');
      } finally {
        setLoading(false);
      }
    };
    fetchMovie();
  }, [id, user]);

  // Rating
  useEffect(() => {
    if (!id || !user) { setMyRating(null); return; }
    getMyRating(id).then(setMyRating).catch(() => {});
  }, [id, user]);

  const handleRate = async (rating: number) => {
    if (!id || !user) return;
    try {
      await rateMovie(id, rating);
      setMyRating(rating);
    } catch { /* silently fail */ }
  };

  // Resume prompt actions
  const handleResume = () => {
    setInitialTime(savedPosition);
    lastSavedTimeRef.current = savedPosition;
    setShowResumePrompt(false);
  };

  const handleRestart = () => {
    setInitialTime(0);
    lastSavedTimeRef.current = 0;
    setShowResumePrompt(false);
  };

  const { favoriteIds, isFavorite, toggleFavorite, loading: favoritesLoading } = useFavorites();
  const savedCount = favoriteIds?.length ?? 0;
  const [favoriteNotice, setFavoriteNotice] = useState<{ message: string; showLink: boolean } | null>(null);
  const noticeTimerRef = useRef<number | null>(null);

  useEffect(() => {
    return () => {
      if (noticeTimerRef.current != null) window.clearTimeout(noticeTimerRef.current);
    };
  }, []);

  const handleToggleFavorite = useCallback(async (movieId: string, titleOverride?: string) => {
    const wasFavorite = isFavorite(movieId);
    const matchedTitle =
      titleOverride ||
      (movie && movie.id === movieId ? getLocalizedTitle(movie, i18n.language as AppLanguage) : '') ||
      (() => {
        const rec = personalizedRecs.find((r) => r.id === movieId);
        return rec ? getLocalizedTitle(rec, i18n.language as AppLanguage) : '';
      })() ||
      (() => {
        const m = metadataMovies.find((item) => item.id === movieId);
        return m ? getLocalizedTitle(m, i18n.language as AppLanguage) : '';
      })();

    await toggleFavorite(movieId);

    if (noticeTimerRef.current != null) window.clearTimeout(noticeTimerRef.current);
    const message = wasFavorite
      ? t('movies:favorites.removedToast', 'Removed from your favorites list.')
      : matchedTitle
        ? t('movies:favorites.addedToastWithTitle', 'Saved "{{title}}" to your favorites list.', { title: matchedTitle })
        : t('movies:favorites.addedToast', 'Saved to your favorites list.');
    setFavoriteNotice({ message, showLink: !wasFavorite });
    noticeTimerRef.current = window.setTimeout(() => {
      setFavoriteNotice(null);
      noticeTimerRef.current = null;
    }, 6000);
  }, [isFavorite, movie, personalizedRecs, metadataMovies, i18n.language, toggleFavorite, t]);

  const handleImageError = () => {
    if (!movie) { setImageSrc(PLACEHOLDER_IMAGE); return; }
    const backdrop = movie.backdrop_url || '';
    const poster = movie.poster_url || '';
    if (imageSrc === backdrop && poster && poster !== backdrop) { setImageSrc(poster); return; }
    if (imageSrc !== PLACEHOLDER_IMAGE) setImageSrc(PLACEHOLDER_IMAGE);
  };

  if (loading) return <LoadingSpinner />;
  if (error)   return <ErrorMessage message={t(error, 'Failed to fetch movie details.')} />;
  if (!movie)  return <div>{t('movies:detail.notFound', 'Movie not found.')}</div>;

  const formattedSavedTime = formatPlaybackTime(savedPosition);
  const localizedMovieTitle = getLocalizedTitle(movie, i18n.language as AppLanguage);
  const isCurrentFavorite = isFavorite(movie.id);
  const detailHasPersonalized = personalizedRecs.some((rec) => !isColdStartRec(rec));
  const restrictedRating: 'PG16' | 'PG18' | null =
    movie.age_rating === 'PG16' || movie.age_rating === 'PG18' ? movie.age_rating : null;
  const expectedAckKey = restrictedRating ? `${movie.id}:${restrictedRating}` : null;
  const isAgeGateBlocking = Boolean(restrictedRating && acknowledgedKey !== expectedAckKey);

  const handleAgeGateCancel = () => {
    if (window.history.length > 1) {
      navigate(-1);
    } else {
      navigate('/');
    }
  };

  return (
    <div className="movie-detail-page">

      {/* Resume prompt banner (deferred until PG-16/PG-18 warning is acknowledged) */}
      {showResumePrompt && !isAgeGateBlocking && (
        <div className="resume-prompt" role="region" aria-label={t('movies:detail.resume', 'Resume')}>
          <span>{t('movies:detail.continueFrom', 'Continue from {{time}}?', { time: formattedSavedTime })}</span>
          <div className="resume-prompt__actions">
            <button type="button" onClick={handleResume} className="resume-prompt__btn-primary">
              {t('movies:detail.resume', 'Resume')}
            </button>
            <button type="button" onClick={handleRestart} className="resume-prompt__btn-secondary">
              {t('movies:detail.startOver', 'Start over')}
            </button>
          </div>
        </div>
      )}

      {movie.video_status === 'ready' && movie.hls_playlist_url ? (
        <div
          className={`movie-player-container ${
            movie.backdrop_url
              ? 'movie-player-container--backdrop'
              : 'movie-player-container--portrait-poster'
          }`}
        >
          {isAgeGateBlocking && restrictedRating ? (
            <AgeWarningGate
              ageRating={restrictedRating}
              movieTitle={localizedMovieTitle}
              contentWarning={movie.content_warning}
              onConfirm={() => setAcknowledgedKey(expectedAckKey)}
              onCancel={handleAgeGateCancel}
            />
          ) : (
            <HlsPlayer
              src={resolveMediaUrl(movie.hls_playlist_url) || movie.hls_playlist_url}
              poster={imageSrc}
              initialTime={initialTime}
              subtitles={subtitles}
              onTimeUpdate={handleTimeUpdate}
              onPause={handlePause}
              onEnded={handleEnded}
            />
          )}
        </div>
      ) : (
        <>
          <div className="movie-banner">
            <div
              className="movie-banner__bg"
              style={{ backgroundImage: `url(${imageSrc})` }}
              aria-hidden="true"
            />
            <img
              src={imageSrc}
              alt={`${movie.title} backdrop`}
              onError={handleImageError}
              className="movie-banner__img"
            />
          </div>
          {movie.video_status === 'processing' && (
            <div className="video-status-banner video-status-banner--processing">
              <strong>{t('movies:detail.processingLabel', 'Processing:')}</strong>{' '}
              {t('movies:detail.processingDesc', 'High-Definition video is currently being generated. Check back shortly!')}
            </div>
          )}
          {movie.video_status === 'failed' && (
            <div className="video-status-banner video-status-banner--failed">
              <strong>{t('movies:detail.errorLabel', 'Error:')}</strong>{' '}
              {movie.processing_error ?? t('movies:detail.processingFailed', 'Video stream conversion failed. Please contact an administrator.')}
            </div>
          )}
        </>
      )}

      <h1>{localizedMovieTitle}</h1>
      <p>{getLocalizedOverview(movie, i18n.language as AppLanguage)}</p>

      {/* ── Metadata block ────────────────────────────────────────────── */}
      <div className="movie-meta-block">

        {/* Content Classification — neutral Unclassified if unset */}
        <p className="movie-meta-row">
          <span className="movie-meta-label">{t('movies:detail.ageClassification', 'Classification')}</span>
          <AgeRatingBadge ageRating={movie.age_rating} showUnclassified />
        </p>

        {/* Release year — plain text */}
        <p className="movie-meta-row">
          <span className="movie-meta-label">{t('movies:detail.releaseYear', 'Release Year')}</span>
          <span>{movie.release_date ? movie.release_date.split('-')[0] : 'N/A'}</span>
        </p>

        {/* Director — clickable button */}
        <p className="movie-meta-row">
          <span className="movie-meta-label">{t("movies:detail.director", "Director")}</span>
          {movie.director ? (
            <button
              type="button"
              className="movie-metadata-button"
              onClick={() => handleMetadataFilter('director', movie.director!)}
              aria-label={t('movies:detail.directorAria', 'Show movies directed by {{director}}', { director: movie.director })}
            >
              {movie.director}
            </button>
          ) : (
            <span>N/A</span>
          )}
        </p>

        {/* Cast — clickable chips */}
        {movie.cast && movie.cast.length > 0 && (
          <div className="movie-meta-row movie-meta-scroll-row">
            <span className="movie-meta-label">{t("movies:detail.cast", "Cast")}</span>
            <div className="movie-meta-scroll-track">
              {movie.cast.map((actor) => (
                <button
                  key={actor}
                  type="button"
                  className="movie-metadata-chip detail-cast-badge"
                  onClick={() => handleMetadataFilter('cast', actor)}
                  aria-label={t('movies:detail.castAria', 'Show movies featuring {{actor}}', { actor })}
                >
                  {actor}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Keywords — clickable chips */}
        {movie.keywords && movie.keywords.length > 0 && (
          <div className="movie-meta-row movie-meta-scroll-row">
            <span className="movie-meta-label">{t("movies:detail.keywords", "Keywords")}</span>
            <div className="movie-meta-scroll-track">
              {movie.keywords.map((kw) => {
                const localizedKw = getLocalizedKeywordLabel(kw, movie.keyword_labels_vi, i18n.language as AppLanguage);
                return (
                  <button
                    key={kw}
                    type="button"
                    className="movie-metadata-chip detail-keyword-badge"
                    onClick={() => handleMetadataFilter('keyword', kw)}
                    aria-label={t('movies:detail.keywordAria', 'Show movies tagged {{keyword}}', { keyword: localizedKw })}
                  >
                    #{localizedKw}
                  </button>
                );
              })}
            </div>
          </div>
        )}

      </div>

      {/* ── Source & License ───────────────────────────────────────────── */}
      <SourceAttribution movie={movie} />

      {/* Per-asset attribution (only shown for assets with source data) */}
      {assets.filter(a => a.source_name || a.attribution || a.license_type).map(a => (
        <SourceAttribution
          key={a.id}
          asset={a}
          label={t('movies:sourceAttribution.assetSource', '{{assetType}} — Source', { assetType: a.asset_type })}
        />
      ))}

      <div className="favorite-section" data-testid="detail-favorite-section">
        <h3>{t('movies:favorites.sectionTitle', 'Favorites')}</h3>
        <div className="favorite-section__actions">
          <button
            type="button"
            className={`detail-favorite-btn${isCurrentFavorite ? ' detail-favorite-btn--active' : ''}`}
            onClick={() => handleToggleFavorite(movie.id, localizedMovieTitle)}
            disabled={Boolean(favoritesLoading)}
            aria-pressed={isCurrentFavorite}
          >
            <HeartIcon filled={isCurrentFavorite} className="detail-favorite-btn__icon" />
            <span>
              {isCurrentFavorite
                ? t('movies:favorites.savedButtonLabel', 'Saved in Favorites')
                : t('movies:favorites.addButtonLabel', 'Add to Favorites')}
            </span>
          </button>
          <Link to="/favorites" className="detail-favorites-shortcut">
            {savedCount > 0
              ? t('movies:favorites.openSavedWithCount', 'Open saved list ({{count}})', { count: savedCount })
              : t('movies:favorites.openSaved', 'Open saved list')}
          </Link>
        </div>
      </div>

      <div className="rating-section">
        <h3>{t('movies:detail.yourRating', 'Your Rating')}</h3>
        {user ? (
          <>
            <StarRating currentRating={myRating} onRate={handleRate} />
            {myRating && <span className="rating-label">{myRating}/5</span>}
          </>
        ) : (
          <p className="rating-login-hint">{t('movies:detail.loginToRate', 'Login to rate this movie')}</p>
        )}
      </div>

      {/* ── Recommendation / Metadata Discovery Section ────────────── */}
      {(personalizedRecs.length > 0 || isMetadataMode) && (
        <section
          data-rec-mode={isMetadataMode ? 'metadata' : detailHasPersonalized ? 'personalized' : 'cold-start'}
          className={`recommendations-section${
            !isMetadataMode
              ? ` recommendations-spotlight${detailHasPersonalized ? '' : ' recommendations-spotlight--cold-start'}`
              : ''
          }`}
        >

          {/* Section header with filter controls */}
          {isMetadataMode ? (
            <div className="recommendation-mode-header">
              <h2>
                {activeMetadataFilter.type === 'director' && t("movies:metadata.moreByDirector", "More by {{director}}", { director: activeMetadataFilter.value })}
                {activeMetadataFilter.type === 'cast' && t("movies:metadata.featuringCast", "Movies featuring {{cast}}", { cast: activeMetadataFilter.value })}
                {activeMetadataFilter.type === 'keyword' && t("movies:metadata.taggedKeyword", "Movies tagged #{{keyword}}", { keyword: getLocalizedKeywordLabel(activeMetadataFilter.value, movie.keyword_labels_vi, i18n.language as AppLanguage) })}
              </h2>
              <div className="recommendation-filter-controls">
                <span className="recommendation-filter-chip">
                  {activeMetadataFilter.type === 'keyword' ? `#${getLocalizedKeywordLabel(activeMetadataFilter.value, movie.keyword_labels_vi, i18n.language as AppLanguage)}` : activeMetadataFilter.value}
                  <button
                    type="button"
                    className="recommendation-filter-chip__dismiss"
                    onClick={clearMetadataFilter}
                    aria-label={t('movies:metadata.removeFilter', 'Remove filter')}
                  >
                    ×
                  </button>
                </span>
                <button
                  type="button"
                  className="recommendation-filter-clear"
                  onClick={clearMetadataFilter}
                >
                  {t("movies:metadata.backToRecommendations", "Back to Recommendations")}
                </button>
              </div>
            </div>
          ) : (
            <div className="recommendations-header-block">
              <span
                className={`recommendations-badge ${
                  detailHasPersonalized
                    ? 'recommendations-badge--personalized'
                    : 'recommendations-badge--cold-start'
                }`}
              >
                {detailHasPersonalized
                  ? t('recommendation:badgePersonalized', 'Personalized picks')
                  : t('recommendation:badgeColdStart', 'Not personalized yet · Recent releases')}
              </span>
              <h2>
                {detailHasPersonalized
                  ? t('recommendation:title', 'Recommended for You')
                  : t('recommendation:coldStartTitle', 'Starter Picks (Recent Releases)')}
              </h2>
              <p className="recommendations-subtitle">
                {detailHasPersonalized
                  ? t(
                      'recommendation:subtitlePersonalized',
                      'Tailored from movies you watched, rated, and favorited — separate from the general catalog below.',
                    )
                  : t(
                      'recommendation:subtitleColdStart',
                      'Your account has no interaction signals yet, so recent releases are shown. Rate movies (3–5★) or add favorites to activate personalized recommendations.',
                    )}
              </p>
            </div>
          )}

          {/* Metadata mode content */}
          {isMetadataMode && (
            <>
              {metadataLoading && <LoadingSpinner />}
              {metadataError && (
                <div className="metadata-error-state">
                  <p>
                    {t('movies:metadata.loadError', 'Unable to load movies for {{value}}.', {
                      value: activeMetadataFilter.type === 'keyword' ? `#${activeMetadataFilter.value}` : activeMetadataFilter.value,
                    })}
                  </p>
                  <button type="button" className="btn btn--secondary" onClick={clearMetadataFilter}>
                    {t("movies:metadata.backToRecommendations", "Back to Recommendations")}
                  </button>
                </div>
              )}
              {!metadataLoading && !metadataError && metadataMovies.length === 0 && (
                <div className="metadata-empty-state">
                  <p>{t("movies:metadata.noOtherMovies", "No other movies found.")}</p>
                  <button type="button" className="btn btn--secondary" onClick={clearMetadataFilter}>
                    {t("movies:metadata.backToRecommendations", "Back to Recommendations")}
                  </button>
                </div>
              )}
              {!metadataLoading && !metadataError && metadataMovies.length > 0 && (
                <div className="movie-list">
                  {metadataMovies.map((m) => (
                    <div key={m.id} className="metadata-result-card">
                      <MovieCard
                        movie={m}
                        isFavorite={isFavorite(m.id)}
                        onToggleFavorite={handleToggleFavorite}
                      />
                      <span className="metadata-match-label">
                        {activeMetadataFilter.type === 'director' && t('movies:metadata.directorMatch', 'Director: {{value}}', { value: activeMetadataFilter.value })}
                        {activeMetadataFilter.type === 'cast' && t('movies:metadata.castMatch', 'Cast match: {{value}}', { value: activeMetadataFilter.value })}
                        {activeMetadataFilter.type === 'keyword' && t('movies:metadata.keywordMatch', 'Keyword match: #{{value}}', { value: activeMetadataFilter.value })}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </>
          )}

          {/* Personalized mode content */}
          {!isMetadataMode && (
            <div className="movie-list">
              {personalizedRecs.map((rec) => (
                <RecommendationCard
                  key={rec.id}
                  movie={rec}
                  isFavorite={isFavorite(rec.id)}
                  onToggleFavorite={handleToggleFavorite}
                />
              ))}
            </div>
          )}
        </section>
      )}

      {favoriteNotice && (
        <div className="favorite-status-toast" role="status" aria-live="polite">
          <span>{favoriteNotice.message}</span>
          {favoriteNotice.showLink && (
            <Link to="/favorites" className="favorite-status-toast__link">
              {t('movies:favorites.viewListNow', 'View saved list →')}
            </Link>
          )}
          <button
            type="button"
            className="favorite-status-toast__close"
            onClick={() => setFavoriteNotice(null)}
            aria-label={t('movies:favorites.dismissNotice', 'Dismiss notification')}
          >
            ×
          </button>
        </div>
      )}
    </div>
  );
};

export default MovieDetailPage;
