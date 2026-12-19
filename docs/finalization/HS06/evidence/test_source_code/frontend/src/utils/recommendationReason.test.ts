import { describe, it, expect } from 'vitest';
import enRec from '../i18n/locales/en/recommendation.json';
import viRec from '../i18n/locales/vi/recommendation.json';
import enMovies from '../i18n/locales/en/movies.json';
import viMovies from '../i18n/locales/vi/movies.json';
import { getLocalizedRecommendationReason } from './recommendationReason';
import type { TFunction } from 'i18next';

function makeTranslator(lang: 'en' | 'vi'): TFunction {
  const dict =
    lang === 'vi'
      ? { recommendation: viRec, movies: viMovies }
      : { recommendation: enRec, movies: enMovies };

  return ((
    key: string,
    defaultOrOpts?: string | Record<string, unknown>,
    maybeOpts?: Record<string, unknown>,
  ) => {
    const [ns, rawPath] = key.includes(':') ? key.split(':') : ['recommendation', key];
    let cur: unknown = dict[ns as 'recommendation' | 'movies'];
    for (const seg of rawPath.split('.')) {
      cur = cur && typeof cur === 'object' ? (cur as Record<string, unknown>)[seg] : undefined;
    }
    const opts = typeof defaultOrOpts === 'object' ? defaultOrOpts : maybeOpts;
    const fallback = typeof defaultOrOpts === 'string' ? defaultOrOpts : key;
    let text = typeof cur === 'string' ? cur : fallback;
    if (opts) {
      for (const [k, v] of Object.entries(opts)) {
        if (k !== 'defaultValue') {
          text = text.replace(`{{${k}}}`, String(v));
        }
      }
    }
    return text;
  }) as unknown as TFunction;
}

describe('getLocalizedRecommendationReason (P0-11)', () => {
  it('localizes grounded metadata overlap in EN and VI including reference movie titles', () => {
    const explanation = {
      explanation_type: 'grounded_metadata_overlap' as const,
      is_cold_start: false,
      dominant_signal: 'rating' as const,
      matched_genres: ['Action', 'Sci-Fi'],
      matched_directors: ['Christopher Nolan'],
      matched_cast: ['Tom Hardy'],
      matched_keywords: ['dream'],
      reference_movies: ['Inception'],
      reference_movies_vi: ['Kẻ Đánh Cắp Giấc Mơ'],
    };

    const enOut = getLocalizedRecommendationReason('raw fallback', makeTranslator('en'), explanation, 'en');
    expect(enOut).toContain('Shared genres: Action, Sci-Fi');
    expect(enOut).toContain('Shared director: Christopher Nolan');
    expect(enOut).toContain('Based on Inception');

    const viOut = getLocalizedRecommendationReason('raw fallback', makeTranslator('vi'), explanation, 'vi');
    expect(viOut).toContain('Cùng thể loại: Hành động, Khoa học viễn tưởng');
    expect(viOut).toContain('Cùng đạo diễn: Christopher Nolan');
    expect(viOut).toContain('Từ phim Kẻ Đánh Cắp Giấc Mơ');
  });

  it('localizes profile_similarity_only and cold_start_recent explanations cleanly', () => {
    const simExpl = {
      explanation_type: 'profile_similarity_only' as const,
      is_cold_start: false,
      dominant_signal: 'favorite' as const,
    };
    expect(
      getLocalizedRecommendationReason(
        'Based on your favorites · Good match',
        makeTranslator('vi'),
        simExpl,
        'vi',
      ),
    ).toBe(viRec.reasons.favorites_good);

    const coldExpl = {
      explanation_type: 'cold_start_recent' as const,
      is_cold_start: true,
      dominant_signal: null,
    };
    expect(
      getLocalizedRecommendationReason('ignored', makeTranslator('vi'), coldExpl, 'vi'),
    ).toBe(viRec.reasons.cold_start);
  });

  it('preserves backward-compatible 2-argument legacy string translation', () => {
    expect(
      getLocalizedRecommendationReason('Based on your ratings · Strong match', makeTranslator('en')),
    ).toBe(enRec.reasons.ratings_strong);
    expect(
      getLocalizedRecommendationReason('Custom unmapped string', makeTranslator('vi')),
    ).toBe('Custom unmapped string');
  });
});
