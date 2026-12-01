# Git History Audit — MovSug Finalization (FIN-01)

| Field | Value |
|---|---|
| **Audit Date** | 2026-12-01 (UTC+7) |
| **Reference Audit Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` |
| **Branch** | `main` (tracking `origin/main`, 0 ahead / 0 behind) |
| **Secondary Local Branch** | `fix/tmdb-vi-fallback-provenance-20261126` at `a287821` (merged into `main` via PR #1 `582234a`) |

---

## 1. Quantitative Git Metrics (Explicit Denominators)

| Metric | Window: All-Time (`2026-03-19` → `2026-11-28`) | Window: Finalization Period (`2026-10-05` → `2026-12-01`) | Evidence Command |
|---|---:|---:|---|
| **Total commits** | 246 (`246 / 246`) | 71 (`71 / 246 = 28.86%`) | `git rev-list --count HEAD` / `git log --since=2026-10-05` |
| **Earliest commit** | `75d3766` (`2026-03-19 17:59:12 +0700`) | `d276c54` (`2026-10-25 17:01:31 +0700`) | `git log --format="%H\|%ai\|%an\|%ae\|%s"` |
| **Latest commit** | `ee6b7f7` (`2026-11-28 11:40:58 +0700`) | `ee6b7f7` (`2026-11-28 11:40:58 +0700`) | `git rev-parse HEAD` |
| **ISO weeks with commits** | 23 active weeks out of 37 calendar weeks (`23 / 37 = 62.16%`) | 6 active weeks out of 9 weeks (`6 / 9 = 66.67%`, W43–W48) | ISO calendar grouping over commit timestamps |
| **Merge commits** | — | 2 (`2 / 71 = 2.82%`): `582234a` (PR #1), `ee6b7f7` (remote main merge) | `git log` parent count > 1 |

---

## 2. Contributions by Author

| Author Name | Email | All-Time Commits (`N=246`) | Share (`All-Time`) | Since `2026-10-05` (`N=71`) | Share (`Since 2026-10-05`) | Notes |
|---|---|---:|---:|---:|---:|---|
| `DungNgo13` | `lekimhanu8@gmail.com` | 236 | 95.93% | 64 | 90.14% | Primary GitHub handle |
| `Đình Dũng` | `lekimhanu8@gmail.com` | 10 | 4.07% | 7 | 9.86% | Same email (`lekimhanu8@gmail.com`) — single developer across local/GitHub identities |
| **Total** | **1 unique email** | **246** | **100.00%** | **71** | **100.00%** | Solo graduation project |

---

## 3. Weekly Commit Cadence (`2026-10-05` to `2026-12-01`)

| ISO Week | Date Range | Commits | Major Themes |
|---|---|---:|---|
| `2026-W41` | Oct 05 – Oct 11 | 0 | No commits recorded |
| `2026-W42` | Oct 12 – Oct 18 | 0 | No commits recorded |
| `2026-W43` | Oct 19 – Oct 25 | 14 | R2 direct upload & HLS integration, system audit docs, TF-IDF v1.0 & v1.1 ablation |
| `2026-W44` | Oct 26 – Nov 01 | 7 | MMR re-ranking & ablation, Test & Evaluation Center (TEC) v1 |
| `2026-W45` | Nov 02 – Nov 08 | 26 | TEC coverage/lint/build, Phase 8A TMDB enrichment, Phase 8B semantic embeddings, Phase 8C research eval |
| `2026-W46` | Nov 09 – Nov 15 | 8 | Phase 8D live pilot (`run_001` 74/74 TLS fail), circuit breaker, Phase 8D.3 TLS probe diagnostics |
| `2026-W47` | Nov 16 – Nov 22 | 5 | Phase 8D.5 4G smoke test, Phase 8D.6 recovery `run_002`, Phase 8E live pilot audit |
| `2026-W48` | Nov 23 – Nov 29 | 11 | PR #1 (`fix/tmdb-vi-fallback-provenance-20261126`), dotenv path fix & live enrichment verification (`d7af693`, `ee6b7f7`) |
| `2026-W49` | Nov 30 – Dec 01 | 0 | Entering FIN-01 audit |
| **Total** | **9 weeks** | **71** | **6 active weeks (avg 11.83 commits/active week; 7.89 commits/week overall)** |

---

## 4. Pull Requests & Code Review Evidence

| Artifact | Evidence | Assessment |
|---|---|---|
| **GitHub Pull Request #1** | `582234a` — `Merge pull request #1 from DungNgo13/fix/tmdb-vi-fallback-provenance-20261126` (2026-11-26) | Only PR merge in Git history; merged 4 commits (`82496fa`..`a287821`) from same sole developer (`lekimhanu8@gmail.com`). No external reviewer approval evidence in Git. |
| **Merge Commit `ee6b7f7`** | `Merge branch 'main' of https://github.com/DungNgo13/movie-recommendation-system` (2026-11-28) | Reconciled rewritten local commit `d7af693` with previously pushed `ab22ba1` (`origin/main`), leaving duplicate `verify_live_*.py` files in both `backend/tests/` and `backend/scripts/`. |
| **CI/CD PR Gate Evidence** | None | `.github/workflows/` absent; no automated PR status checks. |

---

## 5. Key Audit Observations on History

1. **Consistent single-author attribution**: Both `DungNgo13` and `Đình Dũng` share `lekimhanu8@gmail.com`.
2. **High engineering velocity in W43–W48**: 71 commits across 6 active weeks built R2 direct upload, offline evaluation, TEC, Phase 8A–8E, and live TMDB fixes.
3. **Commit `ee6b7f7` duplication artifact**: Merging `d7af693` and `ab22ba1` retained `verify_live_tmdb.py` and `verify_live_enrichment_workflow.py` under both `backend/tests/` and `backend/scripts/`. Recommended cleanup in FIN-02: remove the redundant copies from `backend/tests/` in a normal commit (without rewriting history).
