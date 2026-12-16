import React, { useCallback, useEffect, useRef, useState } from 'react';
import { useTranslation } from 'react-i18next';
import type { AdminSubtitleTrack } from '../../models';
import {
  SubtitleApiError,
  deleteAdminSubtitle,
  getAdminSubtitles,
  replaceAdminSubtitleFile,
  updateAdminSubtitle,
  uploadAdminSubtitle,
} from '../../services/subtitleService';

interface SubtitleManagerProps {
  movieId: string | null;
}

const BCP47_RE = /^[a-z]{2,3}(?:-[a-z0-9]{2,8})*$/i;

function formatFileSize(bytes: number): string {
  if (!Number.isFinite(bytes) || bytes < 1024) {
    return `${bytes} B`;
  }
  return `${(bytes / 1024).toFixed(1)} KB`;
}

export const SubtitleManager: React.FC<SubtitleManagerProps> = ({ movieId }) => {
  const { t } = useTranslation('admin');
  const tRef = useRef(t);
  tRef.current = t;

  const [tracks, setTracks] = useState<AdminSubtitleTrack[]>([]);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  const [languagePreset, setLanguagePreset] = useState<'vi' | 'en' | 'custom'>('vi');
  const [customLanguage, setCustomLanguage] = useState('');
  const [displayLabel, setDisplayLabel] = useState('Tiếng Việt');
  const [labelEditedManually, setLabelEditedManually] = useState(false);
  const [isDefault, setIsDefault] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [uploading, setUploading] = useState(false);
  const [replacingId, setReplacingId] = useState<string | null>(null);
  const [updatingId, setUpdatingId] = useState<string | null>(null);
  const [confirmDeleteId, setConfirmDeleteId] = useState<string | null>(null);
  const [deletingId, setDeletingId] = useState<string | null>(null);

  const loadTracks = useCallback(
    async (signal?: AbortSignal) => {
      if (!movieId) {
        setTracks([]);
        return;
      }
      setLoading(true);
      try {
        const items = await getAdminSubtitles(movieId, signal);
        if (!signal?.aborted) {
          setTracks(items);
        }
      } catch (err) {
        if (signal?.aborted) return;
        const message =
          err instanceof SubtitleApiError
            ? err.message
            : tRef.current('admin:subtitles.errorLoad', 'Failed to load subtitle tracks.');
        setErrorMsg(message);
      } finally {
        if (!signal?.aborted) {
          setLoading(false);
        }
      }
    },
    [movieId]
  );

  useEffect(() => {
    const controller = new AbortController();
    setErrorMsg(null);
    setStatusMsg(null);
    setConfirmDeleteId(null);
    void loadTracks(controller.signal);
    return () => controller.abort();
  }, [loadTracks]);

  const handlePresetChange = (preset: 'vi' | 'en' | 'custom') => {
    setLanguagePreset(preset);
    if (!labelEditedManually) {
      if (preset === 'vi') setDisplayLabel('Tiếng Việt');
      else if (preset === 'en') setDisplayLabel('English');
      else setDisplayLabel('');
    }
  };

  const handleUpload = async () => {
    if (!movieId) return;
    setErrorMsg(null);
    setStatusMsg(null);

    const rawLang = languagePreset === 'custom' ? customLanguage : languagePreset;
    const normalizedLang = rawLang.trim().toLowerCase();
    if (!normalizedLang || !BCP47_RE.test(normalizedLang)) {
      setErrorMsg(t('admin:subtitles.errorLangRequired', 'Please enter a valid language code.'));
      return;
    }

    const trimmedLabel = displayLabel.trim();
    if (!trimmedLabel) {
      setErrorMsg(t('admin:subtitles.errorLabelRequired', 'Please enter a display label.'));
      return;
    }

    if (!selectedFile) {
      setErrorMsg(t('admin:subtitles.errorNoFile', 'Please select a .vtt file.'));
      return;
    }

    setUploading(true);
    try {
      await uploadAdminSubtitle(movieId, {
        language_code: normalizedLang,
        label: trimmedLabel,
        is_default: isDefault,
        file: selectedFile,
      });
      setSelectedFile(null);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
      setIsDefault(false);
      setLabelEditedManually(false);
      setStatusMsg(t('admin:subtitles.uploadSuccess', 'Subtitle track uploaded.'));
      await loadTracks();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : t('admin:subtitles.errorLoad', 'Failed to load subtitle tracks.'));
    } finally {
      setUploading(false);
    }
  };

  const handleToggleDefault = async (track: AdminSubtitleTrack) => {
    if (!movieId) return;
    setErrorMsg(null);
    setStatusMsg(null);
    setUpdatingId(track.id);
    try {
      await updateAdminSubtitle(movieId, track.id, { is_default: !track.is_default });
      setStatusMsg(t('admin:subtitles.updateSuccess', 'Subtitle track updated.'));
      await loadTracks();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : t('admin:subtitles.errorLoad', 'Failed to load subtitle tracks.'));
    } finally {
      setUpdatingId(null);
    }
  };

  const handleReplaceFile = async (trackId: string, file: File | undefined) => {
    if (!movieId || !file) return;
    setErrorMsg(null);
    setStatusMsg(null);
    setReplacingId(trackId);
    try {
      await replaceAdminSubtitleFile(movieId, trackId, file);
      setStatusMsg(t('admin:subtitles.replaceSuccess', 'Subtitle file replaced.'));
      await loadTracks();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : t('admin:subtitles.errorLoad', 'Failed to load subtitle tracks.'));
    } finally {
      setReplacingId(null);
    }
  };

  const handleDelete = async (trackId: string) => {
    if (!movieId) return;
    setErrorMsg(null);
    setStatusMsg(null);
    setDeletingId(trackId);
    try {
      await deleteAdminSubtitle(movieId, trackId);
      setConfirmDeleteId(null);
      setStatusMsg(t('admin:subtitles.deleteSuccess', 'Subtitle track deleted.'));
      await loadTracks();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : t('admin:subtitles.errorLoad', 'Failed to load subtitle tracks.'));
    } finally {
      setDeletingId(null);
    }
  };

  return (
    <section
      className="subtitle-manager"
      aria-labelledby="subtitle-manager-heading"
      data-testid="subtitle-manager"
    >
      <h3 id="subtitle-manager-heading" className="subtitle-manager__heading">
        {t('admin:subtitles.title', 'Subtitle Management')}
      </h3>

      {!movieId ? (
        <p className="subtitle-manager__create-first" data-testid="subtitle-create-first">
          <em>
            {t(
              'admin:subtitles.createFirst',
              'Please save the movie first before uploading WebVTT (.vtt) subtitle tracks.'
            )}
          </em>
        </p>
      ) : (
        <>
          {errorMsg && (
            <div className="subtitle-manager__alert subtitle-manager__alert--error" role="alert">
              {errorMsg}
            </div>
          )}
          {statusMsg && (
            <div className="subtitle-manager__alert subtitle-manager__alert--success" role="status">
              {statusMsg}
            </div>
          )}

          {loading ? (
            <p className="subtitle-manager__status">{t('admin:subtitles.loading', 'Loading subtitle tracks…')}</p>
          ) : tracks.length === 0 ? (
            <p className="subtitle-manager__empty">{t('admin:subtitles.empty', 'No subtitle tracks uploaded yet.')}</p>
          ) : (
            <ul className="subtitle-manager__list" data-testid="subtitle-track-list">
              {tracks.map((track) => (
                <li key={track.id} className="subtitle-manager__item" data-testid={`subtitle-item-${track.language_code}`}>
                  <div className="subtitle-manager__item-info">
                    <span className="subtitle-manager__item-label">{track.label}</span>
                    <span className="subtitle-manager__item-lang">{track.language_code}</span>
                    <span className="subtitle-manager__item-size">{formatFileSize(track.file_size)}</span>
                    {track.is_default && (
                      <span className="subtitle-manager__default-badge">
                        {t('admin:subtitles.defaultBadge', 'Default')}
                      </span>
                    )}
                  </div>

                  <div className="subtitle-manager__item-actions">
                    <button
                      type="button"
                      className="subtitle-manager__btn"
                      disabled={updatingId === track.id}
                      onClick={() => handleToggleDefault(track)}
                    >
                      {track.is_default
                        ? t('admin:subtitles.clearDefault', 'Clear default')
                        : t('admin:subtitles.setDefault', 'Set default')}
                    </button>

                    <label className="subtitle-manager__btn subtitle-manager__replace-label">
                      {replacingId === track.id
                        ? t('admin:subtitles.replacing', 'Replacing…')
                        : t('admin:subtitles.replaceFile', 'Replace .vtt')}
                      <input
                        type="file"
                        accept=".vtt,text/vtt"
                        className="subtitle-manager__hidden-input"
                        disabled={replacingId === track.id}
                        aria-label={`${t('admin:subtitles.replaceFile', 'Replace .vtt')} (${track.label})`}
                        onChange={(e) => {
                          const file = e.target.files?.[0];
                          e.target.value = '';
                          void handleReplaceFile(track.id, file);
                        }}
                      />
                    </label>

                    {confirmDeleteId === track.id ? (
                      <span className="subtitle-manager__confirm-group">
                        <span className="subtitle-manager__confirm-text">
                          {t('admin:subtitles.confirmDelete', 'Delete subtitle track "{{label}}" ({{lang}})?', {
                            label: track.label,
                            lang: track.language_code,
                          })}
                        </span>
                        <button
                          type="button"
                          className="subtitle-manager__btn subtitle-manager__btn--danger"
                          disabled={deletingId === track.id}
                          onClick={() => handleDelete(track.id)}
                        >
                          {t('admin:subtitles.confirmDeleteYes', 'Confirm delete')}
                        </button>
                        <button
                          type="button"
                          className="subtitle-manager__btn"
                          onClick={() => setConfirmDeleteId(null)}
                        >
                          {t('admin:subtitles.cancel', 'Cancel')}
                        </button>
                      </span>
                    ) : (
                      <button
                        type="button"
                        className="subtitle-manager__btn subtitle-manager__btn--danger"
                        onClick={() => setConfirmDeleteId(track.id)}
                      >
                        {t('admin:subtitles.delete', 'Delete')}
                      </button>
                    )}
                  </div>
                </li>
              ))}
            </ul>
          )}

          {/* Upload form container (div instead of nested form inside MovieForm) */}
          <div className="subtitle-manager__upload-box">
            <div className="subtitle-manager__upload-grid">
              <div className="admin-form-group">
                <label htmlFor="sub-lang-preset">{t('admin:subtitles.languageLabel', 'Language')}</label>
                <select
                  id="sub-lang-preset"
                  value={languagePreset}
                  onChange={(e) => handlePresetChange(e.target.value as 'vi' | 'en' | 'custom')}
                >
                  <option value="vi">{t('admin:subtitles.languageVi', 'Vietnamese (vi)')}</option>
                  <option value="en">{t('admin:subtitles.languageEn', 'English (en)')}</option>
                  <option value="custom">{t('admin:subtitles.languageCustom', 'Other BCP-47 code')}</option>
                </select>
              </div>

              {languagePreset === 'custom' && (
                <div className="admin-form-group">
                  <label htmlFor="sub-lang-custom">{t('admin:subtitles.languageCustom', 'Other BCP-47 code')}</label>
                  <input
                    id="sub-lang-custom"
                    type="text"
                    value={customLanguage}
                    onChange={(e) => setCustomLanguage(e.target.value)}
                    placeholder={t('admin:subtitles.customLanguagePlaceholder', 'e.g. ja, ko, fr, en-us')}
                  />
                </div>
              )}

              <div className="admin-form-group">
                <label htmlFor="sub-display-label">{t('admin:subtitles.displayLabel', 'Display Label')}</label>
                <input
                  id="sub-display-label"
                  type="text"
                  maxLength={100}
                  value={displayLabel}
                  onChange={(e) => {
                    setDisplayLabel(e.target.value);
                    setLabelEditedManually(true);
                  }}
                  placeholder={t('admin:subtitles.displayLabelPlaceholder', 'e.g. Tiếng Việt, English')}
                />
              </div>

              <div className="admin-form-group">
                <label htmlFor="sub-vtt-file">{t('admin:subtitles.fileLabel', 'WebVTT File (.vtt, max 2 MiB)')}</label>
                <input
                  ref={fileInputRef}
                  id="sub-vtt-file"
                  type="file"
                  accept=".vtt,text/vtt"
                  onChange={(e) => setSelectedFile(e.target.files?.[0] ?? null)}
                />
              </div>
            </div>

            <div className="subtitle-manager__upload-footer">
              <label className="subtitle-manager__checkbox-label">
                <input
                  type="checkbox"
                  checked={isDefault}
                  onChange={(e) => setIsDefault(e.target.checked)}
                />
                <span>{t('admin:subtitles.defaultCheckbox', 'Set as default track')}</span>
              </label>

              <button
                type="button"
                className="subtitle-manager__upload-btn"
                disabled={uploading}
                onClick={handleUpload}
                data-testid="subtitle-upload-btn"
              >
                {uploading
                  ? t('admin:subtitles.uploading', 'Uploading…')
                  : t('admin:subtitles.uploadButton', 'Upload Subtitle')}
              </button>
            </div>
          </div>
        </>
      )}
    </section>
  );
};
