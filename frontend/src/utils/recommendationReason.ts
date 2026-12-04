import type { TFunction } from "i18next";
import type { RecommendationExplanation } from "../services/recommendationService";

const knownReasons: Record<string, string> = {
  "Based on your ratings · Strong match": "recommendation:reasons.ratings_strong",
  "Based on your ratings · Good match": "recommendation:reasons.ratings_good",
  "Based on your ratings · You might like this": "recommendation:reasons.ratings_might_like",
  "Based on your favorites · Strong match": "recommendation:reasons.favorites_strong",
  "Based on your favorites · Good match": "recommendation:reasons.favorites_good",
  "Based on your favorites · You might like this": "recommendation:reasons.favorites_might_like",
  "Similar to movies you watched · Strong match": "recommendation:reasons.history_strong",
  "Similar to movies you watched · Good match": "recommendation:reasons.history_good",
  "Similar to movies you watched · You might like this": "recommendation:reasons.history_might_like",
  "Recommended for you": "recommendation:reasons.default",
  "Popular movie — rate or favorite some movies for personalized picks!": "recommendation:reasons.fallback",
  "Recently released movie — rate or favorite some movies for personalized picks!": "recommendation:reasons.cold_start",
};

export function getLocalizedRecommendationReason(
  reason: string,
  t: TFunction,
  explanation?: RecommendationExplanation | null,
  language?: string,
): string {
  if (explanation) {
    if (explanation.is_cold_start || explanation.explanation_type === "cold_start_recent") {
      return t("recommendation:reasons.cold_start");
    }

    if (explanation.explanation_type === "grounded_metadata_overlap") {
      const parts: string[] = [];

      if (explanation.matched_genres && explanation.matched_genres.length > 0) {
        const localizedGenres = explanation.matched_genres
          .slice(0, 3)
          .map((genre) => t(`movies:genres.${genre}`, genre));
        parts.push(
          t("recommendation:grounded.sharedGenres", {
            items: localizedGenres.join(", "),
            defaultValue: `Shared genres: ${localizedGenres.join(", ")}`,
          }),
        );
      }

      if (explanation.matched_directors && explanation.matched_directors.length > 0) {
        const director = explanation.matched_directors[0];
        parts.push(
          t("recommendation:grounded.sharedDirector", {
            director,
            defaultValue: `Shared director: ${director}`,
          }),
        );
      }

      if (explanation.matched_cast && explanation.matched_cast.length > 0) {
        const castList = explanation.matched_cast.slice(0, 2).join(", ");
        parts.push(
          t("recommendation:grounded.sharedCast", {
            items: castList,
            defaultValue: `Shared cast: ${castList}`,
          }),
        );
      }

      if (
        parts.length < 2 &&
        explanation.matched_keywords &&
        explanation.matched_keywords.length > 0
      ) {
        const kwList = explanation.matched_keywords.slice(0, 3).join(", ");
        parts.push(
          t("recommendation:grounded.sharedKeywords", {
            items: kwList,
            defaultValue: `Shared themes: ${kwList}`,
          }),
        );
      }

      const refs =
        language && language.toLowerCase().startsWith("vi")
          ? explanation.reference_movies_vi ?? explanation.reference_movies
          : explanation.reference_movies;
      if (refs && refs.length > 0) {
        parts.push(
          t("recommendation:grounded.similarTo", {
            movie: refs[0],
            defaultValue: `Based on ${refs[0]}`,
          }),
        );
      }

      if (parts.length > 0) {
        return parts.join(" · ");
      }
    }
  }

  const key = knownReasons[reason];
  if (!key) {
    return reason;
  }
  return t(key);
}
