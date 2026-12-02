# AI Usage Accountability & Code Ownership Framework (`M13`, `TC2.3`, `G3`, `G4`) — FIN-03

- **Document ID**: `FIN03-DOC-18`
- **Target Evidence Artifact (FIN-07)**: `docs/finalization/FIN-07/AI_USAGE_LOG.md` (minimum `10` verified entries across both students, including **`>= 5` real defects/edge cases caught during verification**)

---

## 1. Mandatory 14-Column AI Usage Log Schema

Every significant AI-assisted engineering, testing, or documentation task from `FIN-04` onward (plus verified historical tasks reconstructed strictly from real transcripts/commits) must record all **14 columns**:

| # | Column Name | Strict Requirement |
|---:|---|---|
| 1 | `entry_id` | Sequential ID (`AI-001`, `AI-002`, ...) |
| 2 | `date` | ISO date (`YYYY-MM-DD`) |
| 3 | `student_name` | `Ngô Đình Dũng` or `Nguyễn Thanh Hoàng` |
| 4 | `student_id` | `24810080` or `24810082` |
| 5 | `task_or_wp_id` | Linked backlog/WBS ID (`P0-04`, `WP-D04`, `WP-H03`, etc.) |
| 6 | `ai_tool_model` | Exact tool/assistant used (e.g., ChatGPT / Gemini / Copilot) |
| 7 | `prompt_summary_or_goal` | **Authentic** summary of prompt/intent (**never** fabricated post-hoc) |
| 8 | `generated_artifact_or_scope` | Affected file(s) or design module |
| 9 | `verification_method` | How student tested/checked output (pytest rule, curl, PG run, manual trace) |
| 10 | `ai_error_or_gap_caught` | Specific bug, wrong assumption, or omission caught by human verification |
| 11 | `human_modification_made` | Exact fix or rewrite authored by the student |
| 12 | `linked_commit_or_doc` | Verifiable Git commit SHA, PR number, or doc path |
| 13 | `reviewer_check` | Peer / supervisor verification note |
| 14 | `status` | `VERIFIED_LOG_ENTRY` or `NEEDS_PROMPT_CONFIRMATION` |

---

## 2. Candidate Real Technical Defect Catches (Requiring Owner Prompt Confirmation)

The following **real defects caught in repository audits (`FIN-01`/`FIN-02`)** qualify as authentic `ai_error_or_gap_caught` evidence once students supply exact prompt dates & commit links — **never invent fake prompts**:

1. **`DEF-01` (`seed.py` schema mismatch)**: Earlier code referenced non-existent `poster_url`/`backdrop_url` instead of `poster_path`/`backdrop_path`, caught by inspection/audit before clean seeding.
2. **`DEF-02` (`1780d0eefc59` partial Alembic migration)**: Early migration assumed pre-existing tables without baseline `CREATE TABLE` DDL, failing on clean PostgreSQL (`Option A` required).
3. **`DEF-03` (Duplicate `"favorites"` JSON blocks)**: Multiple `"favorites"` objects in `en/vi/movies.json` silently shadowed keys under standard JSON parsing.
4. **`DEF-04..06` (Auth security edge flaws)**: `suspect` flag ignored after issuance, `change_password` JWT reusable as normal session token and non-atomic under concurrency, no rate-limit proxy handling.
5. **`DEF-11` (`explainer_admin.py` L112–123 ungrounded overlap)**: Admin explainer returned non-intersection tokens instead of strict positive-profile overlap; `Phase8DCollector` hardcoded `run_001` (`Run 002` mismatch).

---

## 3. Dual-Student Code Ownership & Oral Walkthrough Checklist (`M13.02`, `G4`)

Before `2026-12-21` and `2027-01-21`, **both students** must complete an internal recorded/witnessed oral defense walkthrough covering:

| Verification Topic | Ngô Đình Dũng (`24810080`) Expected Mastery | Nguyễn Thanh Hoàng (`24810082`) Expected Mastery |
|---|---|---|
| **Architecture & DB Schema** | 12 tables, Option A bootstrap, REST/router-service layering, R2 vs local storage boundary | User-facing workflows, entity relationships, seeded EN/VI catalog fields |
| **Authentication & Security (`DEC-05`)** | JWT `purpose` separation, `suspect` state lifecycle, atomic password confirm SQL guard, rate limiting | Login/reset user journeys, error states, brute-force UX behavior, QA security test scenarios |
| **Recommendation & Explaining (`DEC-07`)** | TF-IDF v1.1 cosine math, MovieLens split hashes, grounded positive intersection, negative filter | Why recommendations appear, cold-start behavior, bilingual UI strings, user study `Q-REL`/`Q-EXP` findings |
| **Video Streaming (`F09A` + `F09B` + `F10`)** | Presigned R2 PUT, `HeadObject`, `video_source_resolver` `tmp_sources` cleanup, FFmpeg no-upscale ladder, `hls.js` | Admin upload flows (`F09A` vs `F09B`), sample licensing, manual ABR quality switch & resume test cases |
| **CI/CD & User Study (`DEC-03`, `DEC-08`)** | 7-stage GitHub Actions workflow, VPS `/health` & rollback steps, statistical honesty on `ml-latest-small` & `SUS` | Recruitment diversity (non-classmates), 5-task timing protocol, Brooke SUS scoring formula, Cohort A->B fixes |
