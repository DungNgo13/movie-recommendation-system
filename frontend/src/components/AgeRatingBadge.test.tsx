import { render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import { AgeRatingBadge } from './AgeRatingBadge';
import MovieCard from './MovieCard';
import RecommendationCard from './RecommendationCard';
import ContinueWatchingCard from './ContinueWatchingCard';

describe('AgeRatingBadge', () => {
  it('renders 16+ badge with accessible label for PG16', () => {
    render(<AgeRatingBadge ageRating="PG16" />);
    const badge = screen.getByText('16+');
    expect(badge).toBeInTheDocument();
    expect(badge).toHaveAttribute('data-age-rating', 'PG16');
    expect(badge).toHaveAttribute(
      'aria-label',
      'Rated 16+ — Content intended for viewers aged 16 and above',
    );
  });

  it('renders 18+ badge with accessible label for PG18', () => {
    render(<AgeRatingBadge ageRating="PG18" />);
    const badge = screen.getByText('18+');
    expect(badge).toBeInTheDocument();
    expect(badge).toHaveAttribute('data-age-rating', 'PG18');
    expect(badge).toHaveAttribute(
      'aria-label',
      'Rated 18+ — Content intended for viewers aged 18 and above',
    );
  });

  it('renders General badge for explicit GENERAL classification', () => {
    render(<AgeRatingBadge ageRating="GENERAL" />);
    const badge = screen.getByText('General');
    expect(badge).toHaveAttribute('data-age-rating', 'GENERAL');
  });

  it('renders nothing when unclassified unless showUnclassified is enabled', () => {
    const { container, rerender } = render(<AgeRatingBadge ageRating={null} />);
    expect(container.firstChild).toBeNull();

    rerender(<AgeRatingBadge ageRating={null} showUnclassified />);
    expect(screen.getByText('Unclassified')).toHaveAttribute('data-age-rating', 'UNCLASSIFIED');
  });

  it('displays 16+ and 18+ badges on MovieCard, RecommendationCard, and ContinueWatchingCard and omits badge for unclassified movies', () => {
    const { container } = render(
      <MemoryRouter>
        <MovieCard
          movie={{ id: 'm1', title: 'Unrated Movie', poster_url: null, backdrop_url: null, age_rating: null }}
          isFavorite={false}
          onToggleFavorite={vi.fn()}
        />
        <MovieCard
          movie={{ id: 'm2', title: 'Rated 16 Movie', poster_url: null, backdrop_url: null, age_rating: 'PG16' }}
          isFavorite={false}
          onToggleFavorite={vi.fn()}
        />
        <RecommendationCard
          movie={{ id: 'm3', title: 'Recommended 18', poster_url: null, release_year: 2024, score: 0.9, reason: 'Genre match', age_rating: 'PG18' }}
          isFavorite={false}
          onToggleFavorite={vi.fn()}
        />
        <ContinueWatchingCard
          movie={{ id: 'm4', title: 'Resumed 16', poster_url: null, age_rating: 'PG16' }}
          progressPercent={50}
          playbackPositionSeconds={30}
          isFavorite={false}
          onToggleFavorite={vi.fn()}
        />
      </MemoryRouter>,
    );

    expect(screen.getAllByText('16+')).toHaveLength(2);
    expect(screen.getAllByText('18+')).toHaveLength(1);
    expect(screen.queryByText('Unclassified')).not.toBeInTheDocument();
    expect(container.querySelectorAll('.age-rating-badge')).toHaveLength(3);
  });
});
