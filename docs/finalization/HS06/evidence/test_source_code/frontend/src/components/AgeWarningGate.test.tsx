import { fireEvent, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';
import { AgeWarningGate } from './AgeWarningGate';

describe('AgeWarningGate', () => {
  it('renders PG-16 localized advisory, plain-text note, and handles confirm/cancel', async () => {
    const onConfirm = vi.fn();
    const onCancel = vi.fn();

    render(
      <AgeWarningGate
        ageRating="PG16"
        movieTitle="Sample Thriller"
        contentWarning={'Intense <script>alert(1)</script> scenes'}
        onConfirm={onConfirm}
        onCancel={onCancel}
      />,
    );

    expect(screen.getByText('Age Advisory — 16+')).toBeInTheDocument();
    expect(screen.getByText('Sample Thriller')).toBeInTheDocument();
    expect(screen.getByText('Content intended for viewers aged 16 and above.')).toBeInTheDocument();
    expect(screen.getByTestId('age-warning-custom')).toHaveTextContent(
      'Intense <script>alert(1)</script> scenes',
    );
    expect(document.querySelector('script')).toBeNull();

    await userEvent.click(screen.getByTestId('age-warning-confirm'));
    expect(onConfirm).toHaveBeenCalledTimes(1);

    await userEvent.click(screen.getByTestId('age-warning-cancel'));
    expect(onCancel).toHaveBeenCalledTimes(1);
  });

  it('renders PG-18 confirmation label and triggers cancel on Escape key', () => {
    const onCancel = vi.fn();

    render(
      <AgeWarningGate
        ageRating="PG18"
        movieTitle="Mature Drama"
        onConfirm={vi.fn()}
        onCancel={onCancel}
      />,
    );

    expect(screen.getByText('I am 18 or older — Continue')).toBeInTheDocument();
    expect(screen.getByText(/does not verify legal age/i)).toBeInTheDocument();
    expect(screen.queryByTestId('age-warning-custom')).not.toBeInTheDocument();

    fireEvent.keyDown(screen.getByTestId('age-warning-gate'), { key: 'Escape' });
    expect(onCancel).toHaveBeenCalledTimes(1);
  });
});
