import { getToken } from './authService';
import type { AgeRating } from '../models';

import { API_BASE_URL } from '../config';

export interface RecommendationExplanation {
  explanation_type:
    | 'grounded_metadata_overlap'
    | 'profile_similarity_only'
    | 'cold_start_recent';
  is_cold_start: boolean;
  dominant_signal?: 'rating' | 'favorite' | 'watch' | null;
  matched_genres?: string[];
  matched_directors?: string[];
  matched_cast?: string[];
  matched_keywords?: string[];
  reference_movies?: string[];
  reference_movies_vi?: string[];
  note?: string;
}

export interface RecommendedMovie {
  id: string;
  title: string;
  title_vi?: string | null;
  poster_url: string | null;
  release_year: number | null;
  age_rating?: AgeRating | null;
  score: number;
  reason: string;
  explanation?: RecommendationExplanation | null;
}

/**
 * Fetch personalized recommendations for the current user.
 * Returns empty array if not logged in.
 */
export const getRecommendations = async (topN = 10): Promise<RecommendedMovie[]> => {
  const token = getToken();
  if (!token) return [];

  const response = await fetch(`${API_BASE_URL}/recommendations/me?top_n=${topN}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!response.ok) return [];
  return response.json();
};
