# Real-User Empirical Evaluation Protocol (`M08`, `DEC-08`, `TC2.7`) — FIN-03

- **Document ID**: `FIN03-DOC-14`
- **Owner Decision Reference**: `DEC-08` (`15` target real users, `>= 90%` completion, `SUS >= 80` target, `>= 1` improvement cycle + before/after)
- **Blocking Rule & Rubric Distinction**: `G7` (**absence of real-user experimentation**); **`TC2.7 Level 5`** requires `>= 10` actual target users (not only classmates), `>= 90%` completion, `SUS >= 80` (or officially accepted equivalent), and `>= 1` improvement cycle with quantitative remeasurement.
- **Study Design**: **Repeated-Measures Paired Design (`Within-Subjects`, Same `15` Participants Evaluated Before and After Improvements)**
- **Leads**: `Nguyễn Thanh Hoàng` (recruitment, logistics, data collection, SUS logging) & `Ngô Đình Dũng` (system changes, paired statistical analysis)

> [!CAUTION]
> **Execution Boundary (`G4`)**: Zero real-user study data has been collected in FIN-03 (`0/15`). Actual data collection belongs exclusively to **FIN-05**. Repeat Round 2 sessions MUST **never** be counted as additional independent participants (`15` unique users x `2` rounds = **`15` participants**, not `30`).

---

## 1. Participant Eligibility, Sampling & Anti-Bias Rules

1. **Sample Size & Design Integrity (`Repeated-Measures Same-15`)**:
   - **Primary Design**: Recruit **`15` unique external target participants (`P01`..`P15`)**. The **same `15` participants** evaluate the **Baseline Product Version (Round 1)**, wait through the targeted engineering/UI improvement release, and then evaluate the **Post-Improvement Product Version (Round 2)** on matched tasks (`>= 10` actual target non-classmates required for `TC2.7 Level 5`; `15` per `DEC-08`).
   - **Independent-Cohort Fallback Clause (Only if forced by severe attrition)**: If participant dropouts make repeated-measures re-testing impossible for the full set, any switch to partially independent cohorts MUST explicitly document design justification, sample allocation across versions, and reduced cross-group comparability in the FIN-05 report; **repeat attendees from Round 1 are still counted once**.
2. **Non-Classmate Recruitment Rule (`TC2.7 Level 5`)**:
   - **Prohibited**: Testing exclusively on SE/IT classmates or project insiders familiar with MovSug internals.
   - **Required Diversity**: Recruit across `>= 3` viewer segments (non-IT university students, working adults, bilingual EN/VI film hobbyists across mobile & desktop); **0** team members.
3. **Informed Consent & Anonymization (`SRC-13`)**:
   - Every participant receives and signs anonymous consent (`P01`..`P15`), no PII committed to Git/thesis, right to withdraw anytime.

---

## 2. Standardized 5-Task Scripted Protocol (~15–20 Minutes / Round)

Participants execute the exact same 5 scripted tasks on `https://tltn.laetus.io.vn` against tagged software releases (**Round 1 Baseline Version Tag** vs. **Round 2 Post-Improvement Version Tag**):

| Task ID | Scripted User Task | Linked Feature(s) | Pass Criterion | Max Expected Time |
|---|---|---|---|---|
| **T1** | Register account & switch UI language (`EN <-> VI`), verify home catalog navigation | `F01`, `F02` | Successfully registers, logs in, switches language cleanly | `<= 120s` |
| **T2** | Search & filter catalog by genre/year, open movie detail page, inspect metadata & rate `>= 3` movies (integer `1`–`5` stars) & add `>= 1` favorite | `F02`, `F04`, `F05` | Saves `>= 3` ratings & `>= 1` favorite without UI confusion | `<= 180s` |
| **T3** | Refresh/visit personalized recommendations (`F07`), inspect **why each movie was recommended (`F08`)**, and open 1 recommended movie | `F07`, `F08`, `KPI-01`, `KPI-03` | Identifies grounded reason accurately & navigates to detail page | `<= 120s` |
| **T4** | Start HLS playback (`F10`), wait 10s, toggle quality level (`Auto` <-> explicit height), seek past 30s, reload page & verify resume playback (`F06`) | `F10`, `F06`, `KPI-05` | Video plays, switches cleanly, and resumes within `<= 5s` of previous spot | `<= 150s` |
| **T5** | Navigate to `Favorites` & `History` sections (`F05`, `F06`), verify saved items remain intact | `F05`, `F06` | Confirms saved list visibility | `<= 60s` |

---

## 3. Quantitative & Qualitative Instruments

1. **System Usability Scale (`SUS`, 10 items, 1–5 Likert)**:
   - Standard Brooke formula: Odd items `(score - 1)`, Even items `(5 - score)`, sum multiplied by `2.5` -> `0..100` scale.
   - **Provenance Thresholds**:
     - Official `TC2.7 Level 3`: `3–4` participants, `>= 60%` completion, `SUS >= 55` (or qualitative evidence).
     - Official `TC2.7 Level 4`: `5–9` real participants, `>= 80%` completion, **`SUS >= 68`**.
     - Official `TC2.7 Level 5` & Owner `DEC-08`: `>= 10` real target users (`DEC-08 = 15`), `>= 90%` completion, **`SUS >= 80`**. *(Note: `SUS >= 70` is never claimed as an official threshold.)*
2. **Recommendation Relevance & Explanation Usefulness (`1–5` Likert)**:
   - `Q-REL` (`M08.05`): *"The recommended movies matched my rated tastes."* (`FIN03_ACCEPTANCE >= 3.5`, `Target >= 4.0`)
   - `Q-EXP` (`M08.06`): *"The recommendation explanation helped me understand why the movie was suggested."* (`FIN03_ACCEPTANCE >= 3.6`, `Target >= 4.1`)
3. **Qualitative Feedback Log**: Open-ended post-task debrief capturing exact UI/explanation/playback friction points verbatim per anonymous ID.

---

## 4. Repeated-Measures Execution, Improvement Register & Confounders (`M08.07`, `M08.08`)

1. **Round 1 — Baseline Product Version (`~2026-12-12`–`12-16`)**: All `15` participants (`P01..P15`) complete `T1`–`T5` + Round 1 `SUS` + `Q-REL`/`Q-EXP` + qualitative feedback on pinned Baseline tag (`v-study-r1`).
2. **Feedback-Driven Improvement Register (`~12-17`–`12-19`)**: Record every UI/UX/explanation change in an **Improvement Register** (`issue_id`, `round1_frequency`, `root_cause`, `pr_commit_sha`, `deployed_version_tag v-study-r2`) deployed via CI/CD to `tltn.laetus.io.vn`.
3. **Round 2 — Post-Improvement Re-Evaluation (`~12-20`–`12-26`)**: The **same `15` participants** re-execute `T1`–`T5` + Round 2 `SUS` + `Q-REL`/`Q-EXP` on `v-study-r2`. Track **participant attrition** explicitly (log withdrawals honestly, recruit backup participants under new `P16+` IDs only for attrition replacement, and report paired subset `N_matched` separately from drop-outs).
4. **Matched Before/After Paired Analysis & Learning-Effect Limitations**:
   - Compute participant-level paired differences ($\Delta_i = \text{Round 2}_i - \text{Round 1}_i$) across completion rate, duration, `SUS`, `Q-REL`, and `Q-EXP` (with mean, median, SD, and paired test where valid).
   - **Mandatory Learning-Effect Limitation Disclosure**: Explicitly discuss in FIN-05 & thesis Chapter 5 that repeated exposure to the interface in Round 2 introduces familiarity bias (particularly reducing task duration `T1–T5`), and separate objective bug fixes / clarity improvements from familiarity gains using qualitative evidence.
