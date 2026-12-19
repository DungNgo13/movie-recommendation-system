import { afterEach, describe, expect, it, vi } from 'vitest';
import {
  SubtitleApiError,
  deleteAdminSubtitle,
  getAdminSubtitles,
  getPublicSubtitles,
  replaceAdminSubtitleFile,
  updateAdminSubtitle,
  uploadAdminSubtitle,
} from './subtitleService';

vi.mock('./authService', () => ({
  getToken: () => 'test-jwt-token',
}));

describe('subtitleService', () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('fetches public subtitles and admin subtitles with auth header', async () => {
    const fetchMock = vi
      .spyOn(globalThis, 'fetch')
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ items: [{ id: 's1', language_code: 'vi', label: 'Tiếng Việt', url: '/u', is_default: true }] }), {
          status: 200,
        }),
      )
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ items: [{ id: 's1', movie_id: 'm1', language_code: 'vi', label: 'Tiếng Việt', url: '/u', is_default: true, file_size: 10, content_sha256: 'x', created_at: '', updated_at: '' }] }), {
          status: 200,
        }),
      );

    const pub = await getPublicSubtitles('m1');
    expect(pub).toHaveLength(1);
    expect(fetchMock).toHaveBeenNthCalledWith(1, expect.stringContaining('/movies/m1/subtitles'), { signal: undefined });

    const adm = await getAdminSubtitles('m1');
    expect(adm).toHaveLength(1);
    expect(fetchMock.mock.calls[1][1]).toMatchObject({
      headers: { Authorization: 'Bearer test-jwt-token' },
    });
  });

  it('uploads, patches, replaces, deletes, and throws SubtitleApiError on failure', async () => {
    const file = new File(['WEBVTT\n\n00:00:01.000 --> 00:00:02.000\nOk\n'], 'vi.vtt', { type: 'text/vtt' });
    const fetchMock = vi
      .spyOn(globalThis, 'fetch')
      .mockResolvedValueOnce(new Response(JSON.stringify({ id: 's1' }), { status: 201 }))
      .mockResolvedValueOnce(new Response(JSON.stringify({ id: 's1', is_default: false }), { status: 200 }))
      .mockResolvedValueOnce(new Response(JSON.stringify({ id: 's1' }), { status: 200 }))
      .mockResolvedValueOnce(new Response(JSON.stringify({ deleted: true, subtitle_id: 's1', file_cleaned: true }), { status: 200 }))
      .mockResolvedValueOnce(new Response(JSON.stringify({ detail: 'Invalid WebVTT header', code: 'subtitle_invalid_content' }), { status: 400 }));

    await uploadAdminSubtitle('m1', { language_code: 'vi', label: 'Tiếng Việt', is_default: true, file });
    expect(fetchMock.mock.calls[0][1]?.method).toBe('POST');

    await updateAdminSubtitle('m1', 's1', { is_default: false });
    expect(fetchMock.mock.calls[1][1]?.method).toBe('PATCH');

    await replaceAdminSubtitleFile('m1', 's1', file);
    expect(fetchMock.mock.calls[2][1]?.method).toBe('PUT');

    const del = await deleteAdminSubtitle('m1', 's1');
    expect(del.deleted).toBe(true);

    await expect(
      uploadAdminSubtitle('m1', { language_code: 'vi', label: 'VI', is_default: false, file }),
    ).rejects.toThrow(SubtitleApiError);
  });
});
