import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import SourceAttribution from './SourceAttribution';
import type { Movie } from '../models';

const BLENDER_FIXTURE: Movie = {
  id: 'blender-sintel',
  title: 'Sintel',
  overview: 'Open movie fixture.',
  release_date: '2010-09-27',
  genres: ['Animation'],
  cast: [],
  keywords: [],
  director: 'Colin Levy',
  poster_url: null,
  backdrop_url: null,
  source_name: 'Blender Studio',
  source_url: 'https://studio.blender.org/films/sintel/',
  license_type: 'CC BY 4.0',
  license_url: 'https://creativecommons.org/licenses/by/4.0/',
  attribution: '© copyright Blender Foundation | durian.blender.org',
  is_public_domain: false,
};

describe('SourceAttribution (FIN-04F UI-02/UI-03)', () => {
  it('renders nothing when all source/license fields are empty', () => {
    const emptyMovie: Movie = {
      ...BLENDER_FIXTURE,
      source_name: null,
      source_url: null,
      license_type: null,
      license_url: null,
      attribution: null,
      is_public_domain: false,
    };
    const { container } = render(<SourceAttribution movie={emptyMovie} />);
    expect(container.firstChild).toBeNull();
  });

  it('preserves source attribution name, URL, license, and attribution text', () => {
    render(<SourceAttribution movie={BLENDER_FIXTURE} />);

    const sourceLink = screen.getByRole('link', { name: /Blender Studio/i });
    expect(sourceLink).toHaveAttribute('href', 'https://studio.blender.org/films/sintel/');
    expect(sourceLink).toHaveAttribute('target', '_blank');
    expect(sourceLink).toHaveAttribute('rel', 'noopener noreferrer');
    expect(sourceLink).toHaveClass('source-attribution__link');

    const licenseLink = screen.getByRole('link', { name: /CC BY 4\.0/i });
    expect(licenseLink).toHaveAttribute('href', 'https://creativecommons.org/licenses/by/4.0/');
    expect(licenseLink).toHaveClass('source-attribution__link');

    expect(screen.getByText('© copyright Blender Foundation | durian.blender.org')).toBeInTheDocument();
  });

  it('renders decorative external-link icon with aria-hidden="true" inside links', () => {
    render(<SourceAttribution movie={BLENDER_FIXTURE} />);
    const sourceLink = screen.getByRole('link', { name: /Blender Studio/i });
    const svg = sourceLink.querySelector('svg');
    expect(svg).toBeInTheDocument();
    expect(svg).toHaveAttribute('aria-hidden', 'true');
  });

  it('renders TMDB disclaimer only when source is TMDB', () => {
    const { rerender } = render(<SourceAttribution movie={BLENDER_FIXTURE} />);
    expect(screen.queryByText(/TMDB API/i)).not.toBeInTheDocument();

    rerender(
      <SourceAttribution
        movie={{
          ...BLENDER_FIXTURE,
          source_name: 'TMDB',
          source_url: 'https://www.themoviedb.org/',
        }}
      />,
    );
    expect(screen.getByText(/TMDB API/i)).toBeInTheDocument();
  });
});
