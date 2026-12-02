# Real-User Empirical Evaluation Protocol (`M08`, `DEC-08`, `TC2.7`) — FIN-03

- **Document ID**: `FIN03-DOC-14`
- **Owner Decision Reference**: `DEC-08` (`N = 15` target real users, `>= 90%` completion, `SUS >= 80` target, `>= 1` improvement cycle + before/after)
- **Blocking Rule**: `G7` (User experiment), `G4` (No fabricated study data, no classmates-only cohort)
- **Leads**: `Nguyễn Thanh Hoàng` (recruitment, logistics, data collection, SUS logging) & `Ngô Đình Dũng` (system changes, statistical analysis)

---

## 1. Participant Eligibility, Sampling & Anti-Bias Rules

1. **Sample Size**: Target **`N >= 15`** completed participants (**`Cohort A` `N >= 7–8`**, followed by code/UI improvement cycle, followed by **`Cohort B` `N >= 7–8`**; total minimum floor `>= 10` non-classmates, target `>= 15` valid completions).
2. **Non-Classmate Recruitment Rule (`G7`)**:
   - **Prohibited**: Testing exclusively on SE/IT classmates or project insiders familiar with MovSug internals.
   - **Required Diversity**: Recruit across `>= 3` demographic/viewer segments (e.g., non-IT university students, working professionals, bilingual EN/VI film hobbyists, varying mobile/desktop device habits). Maximum `<= 30%` may be acquaintances from outside the SE major, and **0** project team members.
3. **Informed Consent & Anonymization (`SRC-13`)**:
   - Every participant signs digital/paper informed consent explaining anonymous evaluation (`P01..P15+`), no sensitive personal data retained in Git/thesis, right to withdraw anytime, and permission to log interaction outcomes & SUS responses.

---

## 2. Standardized 5-Task Scripted Protocol (~15–20 Minutes / User)

Each participant runs tests on the live VPS deployment (`https://tltn.laetus.io.vn`) in their chosen language (`EN` or `VI`) after registering a fresh test account:

| Task ID | Scripted User Task | Linked Feature(s) | Pass Criterion | Max Expected Time |
|---|---|---|---|---|
| **T1** | Register account & switch UI language (`EN <-> VI`), verify home catalog navigation | `F01`, `F02` | Successfully registers, logs in, switches language cleanly | `<= 120s` |
| **T2** | Search & filter catalog by genre/year, open movie detail page, inspect metadata & rate `>= 3` movies (`1`–`5` stars) & add `>= 1` favorite | `F02`, `F04`, `F05` | Saves >= 3 ratings & >= 1 favorite without UI confusion | `<= 180s` |
| **T3** | Refresh/visit personalized recommendations (`F07`), inspect **why each movie was recommended (`F08`)**, and open 1 recommended movie | `F07`, `F08`, `KPI-01`, `KPI-03` | Identifies grounded reason accurately & navigates to detail page | `<= 120s` |
| **T4** | Start HLS playback (`F10`), wait 10s, toggle quality level (`Auto` <-> explicit height), seek past 30s, reload page & verify resume playback (`F06`) | `F10`, `F06`, `KPI-05` | Video plays, switches cleanly, and resumes within `<= 5s` of previous spot | `<= 150s` |
| **T5** | Navigate to `Favorites` & `History` sections (`F05`, `F06`), verify saved items remain intact | `F05`, `F06` | Confirms saved list visibility | `<= 60s` |

---

## 3. Quantitative & Qualitative Instruments

1. **System Usability Scale (`SUS`, 10 items, 1–5 Likert)**:
   - Standard Brooke formula: Odd items `(score - 1)`, Even items `(5 - score)`, sum multiplied by `2.5` -> `0..100` scale.
   - **Thresholds**: **`FIN03_ACCEPTANCE` floor = `>= 70.0`**, **`DEC-08` Owner Target = `>= 80.0`**. Both cohorts reported individually and pooled cleanly.
2. **Recommendation Quality & Trust Survey (2 Likert Items, 1–5 Scale)**:
   - `Q-REL` (`M08.05`): *"The recommended movies matched my rated tastes."* (`Min >= 3.5`, `Target >= 4.0`)
   - `Q-EXP` (`M08.06`): *"The recommendation explanation helped me understand why the movie was suggested."* (`Min >= 3.6`, `Target >= 4.1`)
3. **Structured Friction Notes**: Observer records exact failure step, screen confusion, language bug, or latency complaint per task without leading the user.

---

## 4. Mandatory Iterative Improvement Cycle (`>= 1` Cycle, `M08.07`, `M08.08`)

1. **Cycle Trigger (`~2026-12-16`..`12-18`, after Cohort A `N=7–8`)**: Freeze Cohort A telemetry; compute baseline task completion, task times, `SUS`, and top UX/RecSys pain points.
2. **Targeted Remediation (`Dũng` & `Hoàng`)**: Implement concrete, tagged PR changes directly addressing Cohort A findings (e.g., explanation badge clarity, player control discoverability, loading states, cold-start onboarding hints).
3. **Re-Test (`Cohort B` `N=7–8+`, `~12-20`..`12-26`)**: Deploy improvement commit via CI/CD to `tltn.laetus.io.vn`; run identical 5-task protocol on Cohort B; compute before-vs-after deltas (`M08.08`) honestly (no score smoothing).
