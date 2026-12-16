import { describe, it, expect } from 'vitest';

import enAdminRaw from './locales/en/admin.json?raw';
import enAuthRaw from './locales/en/auth.json?raw';
import enCommonRaw from './locales/en/common.json?raw';
import enMoviesRaw from './locales/en/movies.json?raw';
import enRecommendationRaw from './locales/en/recommendation.json?raw';

import viAdminRaw from './locales/vi/admin.json?raw';
import viAuthRaw from './locales/vi/auth.json?raw';
import viCommonRaw from './locales/vi/common.json?raw';
import viMoviesRaw from './locales/vi/movies.json?raw';
import viRecommendationRaw from './locales/vi/recommendation.json?raw';

const LOCALE_RAW_MAP: Record<string, { en: string; vi: string }> = {
  'admin.json': { en: enAdminRaw, vi: viAdminRaw },
  'auth.json': { en: enAuthRaw, vi: viAuthRaw },
  'common.json': { en: enCommonRaw, vi: viCommonRaw },
  'movies.json': { en: enMoviesRaw, vi: viMoviesRaw },
  'recommendation.json': { en: enRecommendationRaw, vi: viRecommendationRaw },
};

/**
 * Lightweight recursive raw-JSON tokenizer that detects duplicate object keys
 * BEFORE standard JSON.parse() silently overwrites earlier occurrences.
 */
export function findDuplicateJsonKeys(rawJson: string): string[] {
  const duplicates: string[] = [];
  let pos = 0;
  const len = rawJson.length;

  function skipWs(): void {
    while (pos < len && /\s/.test(rawJson[pos])) {
      pos++;
    }
  }

  function parseString(): string {
    if (rawJson[pos] !== '"') {
      throw new Error(`Expected '"' at offset ${pos}`);
    }
    const start = pos;
    pos++;
    while (pos < len) {
      const ch = rawJson[pos];
      if (ch === '\\') {
        pos += 2;
        continue;
      }
      if (ch === '"') {
        pos++;
        return JSON.parse(rawJson.slice(start, pos)) as string;
      }
      pos++;
    }
    throw new Error(`Unterminated string starting at offset ${start}`);
  }

  function parseValue(keyPath: string): void {
    skipWs();
    if (pos >= len) {
      throw new Error(`Unexpected end of JSON at offset ${pos}`);
    }
    const ch = rawJson[pos];
    if (ch === '{') {
      pos++;
      skipWs();
      const seen = new Set<string>();
      if (rawJson[pos] === '}') {
        pos++;
        return;
      }
      while (pos < len) {
        skipWs();
        const key = parseString();
        const nextPath = keyPath ? `${keyPath}.${key}` : key;
        if (seen.has(key)) {
          duplicates.push(nextPath);
        }
        seen.add(key);
        skipWs();
        if (rawJson[pos] !== ':') {
          throw new Error(`Expected ':' at offset ${pos}`);
        }
        pos++;
        parseValue(nextPath);
        skipWs();
        if (rawJson[pos] === ',') {
          pos++;
          continue;
        }
        if (rawJson[pos] === '}') {
          pos++;
          return;
        }
        throw new Error(`Expected ',' or '}' at offset ${pos}`);
      }
    } else if (ch === '[') {
      pos++;
      skipWs();
      if (rawJson[pos] === ']') {
        pos++;
        return;
      }
      let idx = 0;
      while (pos < len) {
        parseValue(`${keyPath}[${idx++}]`);
        skipWs();
        if (rawJson[pos] === ',') {
          pos++;
          continue;
        }
        if (rawJson[pos] === ']') {
          pos++;
          return;
        }
        throw new Error(`Expected ',' or ']' at offset ${pos}`);
      }
    } else if (ch === '"') {
      parseString();
    } else {
      const m = rawJson.slice(pos).match(/^(true|false|null|-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)/);
      if (!m) {
        throw new Error(`Unexpected token at offset ${pos}`);
      }
      pos += m[0].length;
    }
  }

  parseValue('');
  return duplicates;
}

const PLURAL_SUFFIXES = ['_zero', '_one', '_two', '_few', '_many', '_other'];

function stripPluralSuffix(keyPath: string): string {
  for (const suffix of PLURAL_SUFFIXES) {
    if (keyPath.endsWith(suffix)) {
      return keyPath.slice(0, -suffix.length);
    }
  }
  return keyPath;
}

function collectLeafKeys(obj: Record<string, unknown>, prefix = ''): Set<string> {
  const keys = new Set<string>();
  for (const [k, v] of Object.entries(obj)) {
    const p = prefix ? `${prefix}.${k}` : k;
    if (v && typeof v === 'object' && !Array.isArray(v)) {
      for (const nested of collectLeafKeys(v as Record<string, unknown>, p)) {
        keys.add(nested);
      }
    } else {
      keys.add(p);
    }
  }
  return keys;
}

describe('i18n locale integrity (P0-03)', () => {
  it('detector catches both top-level and nested duplicate keys', () => {
    expect(findDuplicateJsonKeys('{"a": 1, "a": 2}')).toEqual(['a']);
    expect(
      findDuplicateJsonKeys('{"outer": {"x": 1, "x": 2}, "ok": {"k": "v"}}'),
    ).toEqual(['outer.x']);
  });

  it('has zero duplicate keys across every EN and VI locale file', () => {
    const entries = Object.entries(LOCALE_RAW_MAP);
    expect(entries.length).toBe(5);

    for (const [file, pair] of entries) {
      for (const [lang, raw] of Object.entries(pair)) {
        const dups = findDuplicateJsonKeys(raw);
        expect(dups, `Duplicate keys in ${lang}/${file}: ${dups.join(', ')}`).toEqual([]);
      }
    }
  });

  it('maintains EN/VI key parity across all namespaces (accounting for plural suffixes)', () => {
    for (const [file, pair] of Object.entries(LOCALE_RAW_MAP)) {
      const enObj = JSON.parse(pair.en) as Record<string, unknown>;
      const viObj = JSON.parse(pair.vi) as Record<string, unknown>;
      const enKeys = new Set([...collectLeafKeys(enObj)].map(stripPluralSuffix));
      const viKeys = new Set([...collectLeafKeys(viObj)].map(stripPluralSuffix));

      const missingInVi = [...enKeys].filter((k) => !viKeys.has(k));
      const missingInEn = [...viKeys].filter((k) => !enKeys.has(k));

      expect(missingInVi, `Missing in vi/${file}`).toEqual([]);
      expect(missingInEn, `Missing in en/${file}`).toEqual([]);
    }
  });

  it('exposes every required movies:favorites.* key in both EN and VI', () => {
    const requiredKeys = [
      'title',
      'empty',
      'guestSync',
      'guestSyncPlural',
      'guestSyncDesc',
      'noFavorites',
      'noFavoritesGuestDesc',
      'noFavoritesDesc',
      'add',
      'remove',
    ];

    for (const [lang, raw] of [
      ['en', enMoviesRaw],
      ['vi', viMoviesRaw],
    ] as const) {
      const moviesJson = JSON.parse(raw) as { favorites?: Record<string, unknown> };
      expect(moviesJson.favorites).toBeDefined();
      for (const k of requiredKeys) {
        const val = moviesJson.favorites?.[k];
        expect(typeof val, `${lang}/movies.json favorites.${k}`).toBe('string');
        expect((val as string).trim().length, `${lang}/movies.json favorites.${k}`).toBeGreaterThan(0);
      }
    }
  });

  it('uses MovSug branding in common.json EN/VI with zero Laetus product references (UI-T01..UI-T03)', () => {
    const enCommon = JSON.parse(enCommonRaw) as {
      app?: { brand?: string; title?: string };
      footer?: { disclaimer?: string };
    };
    const viCommon = JSON.parse(viCommonRaw) as {
      app?: { brand?: string; title?: string };
      footer?: { disclaimer?: string };
    };

    expect(enCommon.app?.brand).toBe('MovSug');
    expect(viCommon.app?.brand).toBe('MovSug');
    expect(enCommon.app?.title).toBe('MovSug — Movie Recommendation System');
    expect(viCommon.app?.title).toBe('MovSug — Hệ thống gợi ý phim');
    expect(enCommon.footer?.disclaimer).toContain('MovSug');
    expect(viCommon.footer?.disclaimer).toContain('MovSug');
    expect(enCommonRaw).not.toMatch(/laetus/i);
    expect(viCommonRaw).not.toMatch(/laetus/i);
  });

  it('exposes all FIN-04F playback and source-card localization keys in EN and VI (UI-T10, UI-T11)', () => {
    const enMovies = JSON.parse(enMoviesRaw) as Record<string, Record<string, string>>;
    const viMovies = JSON.parse(viMoviesRaw) as Record<string, Record<string, string>>;

    expect(viMovies.detail.continueFrom).toBe('Tiếp tục từ {{time}}?');
    expect(viMovies.detail.resume).toBe('Tiếp tục');
    expect(viMovies.detail.startOver).toBe('Xem từ đầu');
    expect(viMovies.detail.releaseYear).toBe('Năm phát hành');
    expect(viMovies.detail.yourRating).toBe('Đánh giá của bạn');
    expect(viMovies.detail.loginToRate).toBe('Đăng nhập để đánh giá phim');

    expect(viMovies.plyr.captions).toBe('Phụ đề');
    expect(viMovies.plyr.disabled).toBe('Tắt');
    expect(viMovies.plyr.auto).toBe('Tự động');
    expect(viMovies.plyr.quality).toBe('Chất lượng');
    expect(viMovies.plyr.speed).toBe('Tốc độ phát');
    expect(viMovies.plyr.enterFullscreen).toBe('Toàn màn hình');

    expect(enMovies.plyr.captions).toBe('Subtitles');
    expect(enMovies.plyr.disabled).toBe('Off');
    expect(enMovies.plyr.auto).toBe('Auto');
    expect(enMovies.plyr.quality).toBe('Quality');
    expect(enMovies.plyr.speed).toBe('Playback speed');
    expect(enMovies.plyr.enterFullscreen).toBe('Fullscreen');

    expect(viMovies.sourceAttribution.title).toBe('Nguồn và giấy phép');
    expect(viMovies.sourceAttribution.source).toBe('Nguồn');
    expect(viMovies.sourceAttribution.license).toBe('Giấy phép');
    expect(enMovies.sourceAttribution.title).toBe('Source and license');
    expect(enMovies.sourceAttribution.source).toBe('Source');
    expect(enMovies.sourceAttribution.license).toBe('License');
  });
});
