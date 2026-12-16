import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { SubtitleManager } from './SubtitleManager';
import type { AdminSubtitleTrack } from '../../models';

const getAdminSubtitlesMock = vi.fn();
const uploadAdminSubtitleMock = vi.fn();
const updateAdminSubtitleMock = vi.fn();
const replaceAdminSubtitleFileMock = vi.fn();
const deleteAdminSubtitleMock = vi.fn();

vi.mock('../../services/subtitleService', () => ({
  SubtitleApiError: class extends Error {},
  getAdminSubtitles: (...args: unknown[]) => getAdminSubtitlesMock(...args),
  uploadAdminSubtitle: (...args: unknown[]) => uploadAdminSubtitleMock(...args),
  updateAdminSubtitle: (...args: unknown[]) => updateAdminSubtitleMock(...args),
  replaceAdminSubtitleFile: (...args: unknown[]) => replaceAdminSubtitleFileMock(...args),
  deleteAdminSubtitle: (...args: unknown[]) => deleteAdminSubtitleMock(...args),
}));

const TRACK_VI: AdminSubtitleTrack = {
  id: 'sub-vi',
  movie_id: 'movie-1',
  language_code: 'vi',
  label: 'Tiếng Việt',
  url: '/api/v1/movies/movie-1/subtitles/sub-vi/file?v=abc',
  is_default: true,
  file_size: 256,
  content_sha256: 'abc123',
  created_at: '2026-12-15T00:00:00Z',
  updated_at: '2026-12-15T00:00:00Z',
};

describe('SubtitleManager', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('shows save-first notice when movieId is null', () => {
    render(<SubtitleManager movieId={null} />);
    expect(screen.getByTestId('subtitle-create-first')).toBeInTheDocument();
    expect(screen.queryByTestId('subtitle-upload-btn')).not.toBeInTheDocument();
    expect(getAdminSubtitlesMock).not.toHaveBeenCalled();
  });

  it('lists tracks, uploads valid VTT, toggles default, replaces file, and deletes with confirmation', async () => {
    getAdminSubtitlesMock.mockResolvedValue([TRACK_VI]);
    uploadAdminSubtitleMock.mockResolvedValue({ ...TRACK_VI, id: 'sub-en', language_code: 'en', label: 'English', is_default: false });
    updateAdminSubtitleMock.mockResolvedValue({ ...TRACK_VI, is_default: false });
    replaceAdminSubtitleFileMock.mockResolvedValue(TRACK_VI);
    deleteAdminSubtitleMock.mockResolvedValue({ deleted: true, subtitle_id: 'sub-vi', file_cleaned: true });

    render(<SubtitleManager movieId="movie-1" />);
    await screen.findByTestId('subtitle-item-vi');

    // Validation when uploading with missing file
    await userEvent.click(screen.getByTestId('subtitle-upload-btn'));
    expect(screen.getByRole('alert')).toBeInTheDocument();
    expect(uploadAdminSubtitleMock).not.toHaveBeenCalled();

    // Select English preset, attach file, and upload
    await userEvent.selectOptions(screen.getByLabelText('Language'), 'en');
    expect((screen.getByLabelText('Display Label') as HTMLInputElement).value).toBe('English');

    const fileInput = screen.getByLabelText('WebVTT File (.vtt, max 2 MiB)') as HTMLInputElement;
    const vttFile = new File(['WEBVTT\n\n00:00:01.000 --> 00:00:03.000\nHi\n'], 'en.vtt', { type: 'text/vtt' });
    fireEvent.change(fileInput, { target: { files: [vttFile] } });
    await userEvent.click(screen.getByTestId('subtitle-upload-btn'));

    await waitFor(() =>
      expect(uploadAdminSubtitleMock).toHaveBeenCalledWith('movie-1', {
        language_code: 'en',
        label: 'English',
        is_default: false,
        file: vttFile,
      }),
    );

    // Clear default
    await userEvent.click(screen.getByRole('button', { name: 'Clear default' }));
    await waitFor(() =>
      expect(updateAdminSubtitleMock).toHaveBeenCalledWith('movie-1', 'sub-vi', { is_default: false }),
    );

    // Replace .vtt
    const repInput = screen.getByLabelText(/Replace \.vtt/i) as HTMLInputElement;
    const newVtt = new File(['WEBVTT\n\n00:00:01.000 --> 00:00:02.000\nNew\n'], 'new.vtt', { type: 'text/vtt' });
    fireEvent.change(repInput, { target: { files: [newVtt] } });
    await waitFor(() => expect(replaceAdminSubtitleFileMock).toHaveBeenCalledWith('movie-1', 'sub-vi', newVtt));

    // Delete with inline confirmation
    await userEvent.click(screen.getByRole('button', { name: 'Delete' }));
    await userEvent.click(screen.getByRole('button', { name: 'Confirm delete' }));
    await waitFor(() => expect(deleteAdminSubtitleMock).toHaveBeenCalledWith('movie-1', 'sub-vi'));
  });
});
