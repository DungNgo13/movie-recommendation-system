import { API_BASE_URL } from '../config';
import type { AdminSubtitleTrack, SubtitleTrack } from '../models';
import { getToken } from './authService';

export class SubtitleApiError extends Error {
  readonly status: number | null;
  readonly code: string | null;

  constructor(message: string, status: number | null, code: string | null = null) {
    super(message);
    this.name = 'SubtitleApiError';
    this.status = status;
    this.code = code;
  }
}

async function parseErrorResponse(res: Response, fallback: string): Promise<SubtitleApiError> {
  const body = (await res.json().catch(() => null)) as { detail?: unknown; code?: unknown } | null;
  const detail = typeof body?.detail === 'string' && body.detail.trim() ? body.detail : fallback;
  const code = typeof body?.code === 'string' ? body.code : null;
  return new SubtitleApiError(detail, res.status, code);
}

export async function getPublicSubtitles(movieId: string, signal?: AbortSignal): Promise<SubtitleTrack[]> {
  const res = await fetch(`${API_BASE_URL}/movies/${encodeURIComponent(movieId)}/subtitles`, { signal });
  if (!res.ok) {
    throw await parseErrorResponse(res, `Failed to load subtitles (HTTP ${res.status})`);
  }
  const data = (await res.json()) as { items?: SubtitleTrack[] };
  return Array.isArray(data.items) ? data.items : [];
}

export async function getAdminSubtitles(movieId: string, signal?: AbortSignal): Promise<AdminSubtitleTrack[]> {
  const token = getToken();
  const res = await fetch(`${API_BASE_URL}/admin/movies/${encodeURIComponent(movieId)}/subtitles`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
    signal,
  });
  if (!res.ok) {
    throw await parseErrorResponse(res, `Failed to load admin subtitles (HTTP ${res.status})`);
  }
  const data = (await res.json()) as { items?: AdminSubtitleTrack[] };
  return Array.isArray(data.items) ? data.items : [];
}

export async function uploadAdminSubtitle(
  movieId: string,
  params: { language_code: string; label: string; is_default: boolean; file: File },
): Promise<AdminSubtitleTrack> {
  const token = getToken();
  const formData = new FormData();
  formData.append('language_code', params.language_code);
  formData.append('label', params.label);
  formData.append('is_default', String(params.is_default));
  formData.append('file', params.file);

  const res = await fetch(`${API_BASE_URL}/admin/movies/${encodeURIComponent(movieId)}/subtitles`, {
    method: 'POST',
    headers: token ? { Authorization: `Bearer ${token}` } : {},
    body: formData,
  });
  if (!res.ok) {
    throw await parseErrorResponse(res, `Failed to upload subtitle (HTTP ${res.status})`);
  }
  return (await res.json()) as AdminSubtitleTrack;
}

export async function updateAdminSubtitle(
  movieId: string,
  subtitleId: string,
  patch: { label?: string; is_default?: boolean },
): Promise<AdminSubtitleTrack> {
  const token = getToken();
  const res = await fetch(
    `${API_BASE_URL}/admin/movies/${encodeURIComponent(movieId)}/subtitles/${encodeURIComponent(subtitleId)}`,
    {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: JSON.stringify(patch),
    },
  );
  if (!res.ok) {
    throw await parseErrorResponse(res, `Failed to update subtitle (HTTP ${res.status})`);
  }
  return (await res.json()) as AdminSubtitleTrack;
}

export async function replaceAdminSubtitleFile(
  movieId: string,
  subtitleId: string,
  file: File,
): Promise<AdminSubtitleTrack> {
  const token = getToken();
  const formData = new FormData();
  formData.append('file', file);

  const res = await fetch(
    `${API_BASE_URL}/admin/movies/${encodeURIComponent(movieId)}/subtitles/${encodeURIComponent(subtitleId)}/file`,
    {
      method: 'PUT',
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      body: formData,
    },
  );
  if (!res.ok) {
    throw await parseErrorResponse(res, `Failed to replace subtitle file (HTTP ${res.status})`);
  }
  return (await res.json()) as AdminSubtitleTrack;
}

export async function deleteAdminSubtitle(
  movieId: string,
  subtitleId: string,
): Promise<{ deleted: boolean; subtitle_id: string; file_cleaned: boolean }> {
  const token = getToken();
  const res = await fetch(
    `${API_BASE_URL}/admin/movies/${encodeURIComponent(movieId)}/subtitles/${encodeURIComponent(subtitleId)}`,
    {
      method: 'DELETE',
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    },
  );
  if (!res.ok) {
    throw await parseErrorResponse(res, `Failed to delete subtitle (HTTP ${res.status})`);
  }
  return (await res.json()) as { deleted: boolean; subtitle_id: string; file_cleaned: boolean };
}
