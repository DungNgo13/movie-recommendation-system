# Business KPI Registry, Competitor Benchmark & Stakeholder Plan (`TC1`) — FIN-03

- **Document ID**: `FIN03-DOC-09`
- **Rubric Alignment**: `TC1 — Problem Analysis & Business Understanding (10 points)`
- **Machine-Readable Companion**: [`business_kpi_registry.csv`](./business_kpi_registry.csv)

> [!CAUTION]
> **Anti-Fabrication Rule (`G4`)**: Zero stakeholder interviews or live competitor traffic telemetry have been executed at `2026-12-02`. This document defines the **quantified target KPIs**, **stakeholder consultation execution plan (`>= 3` stakeholders)**, and **competitor evaluation framework (`>= 3` platforms)** to be populated authentically during **FIN-05** & **FIN-07**.

---

## 1. Problem Definition & Market Gap Statement

1. **Core User Pain Point**: Mainstream streaming platforms rely either on heavy proprietary collaborative-filtering black boxes (requiring massive cold-start data and hiding why titles are suggested) or static genre lists with poor bilingual English/Vietnamese metadata parity. Conversely, open student prototypes typically offer toy catalogs without functional adaptive video playback (`HLS`) or verifiable explainability.
2. **MovSug Product Value Proposition**: Combine reproducible content-based personalization (**`TF-IDF v1.1 + Cosine Similarity`** with explicit **grounded bilingual EN/VI explanations**) alongside complete end-to-end **self-hosted/R2-sourced adaptive HLS streaming (`F09A` + `F09B` + `F10`)** and **Human-in-the-Loop TMDB curation (`F03`)**.

---

## 2. Quantified Business & Product KPIs (`KPI-01`–`KPI-07`)

| KPI ID | Business Dimension | KPI Name | Baseline (`ee6b7f7`) | Target Benchmark (Post FIN-05/06) | Measurement Formula / Proxy in Academic Evaluation | Target Phase | Owner |
|---|---|---|---|---|---|---|---|
| **`KPI-01`** | Discovery Effectiveness | Recommendation-to-Click / Play Intent Rate (Study Tasks) | `NOT_MEASURED` (`0` user sessions) | `>= 60%` of participants open/select at least 1 recommended title during discovery task | `(Participants engaging >= 1 recommended item / Total study participants N >= 15) * 100` | `FIN-05` | `Hoàng` |
| **`KPI-02`** | Time-to-Decision | Median Time from Login/Home to First Video Playback | `NOT_MEASURED` | `<= 90 seconds` median (Round 2 `<=` Round 1, noting learning effect) | Median elapsed wall-clock seconds in repeated-measures study (`M08.03`) | `FIN-05` | `Hoàng` |
| **`KPI-03`** | Explanation Trust | User Perceived Recommendation Transparency & Trust (`F08`) | `UNGROUNDED_AT_BASELINE` (`DEF-11`) | `>= 3.6 / 5.0` min (`>= 4.1 / 5.0` target) + `100%` grounded overlap | Mean 5-point Likert score on explanation clarity (`M08.06`) + `M05` unit pass | `FIN-04`, `FIN-05` | `Dũng` & `Hoàng` |
| **`KPI-04`** | Bilingual Accessibility | Complete Bilingual EN/VI UI & Core Metadata Availability | `DEF-03` duplicate keys; Phase 8E `12/37` VI overviews | `100%` UI chrome (`0` duplicate/missing keys) + transparent fallback labeling | Automated i18n parity `100%` + clean catalog fallback indicator (`no misleading blanks`) | `FIN-04` | `Hoàng` & `Dũng` |
| **`KPI-05`** | Streaming Experience | Adaptive Video Start Success & Re-watch Resume Accuracy | `NOT_VERIFIED` (`F09A`/`F09B` unverified runtime) | `100%` startup across `F09A` + `F09B` streams; resume delta `<= 5s` | `(Successful play + ABR + resume runs / Total tested sessions) * 100` (`M06`) | `FIN-04`, `FIN-05` | `Dũng` & `Hoàng` |
| **`KPI-06`** | Curator Efficiency | Admin Publishing Workflow Speed (`HITL TMDB` + `R2/Local` HLS) | `PARTIAL` (HITL verified ~`425ms` TMDB; R2 unverified live) | `< 3 minutes` end-to-end admin publish cycle for standard short MP4 (`F09A`/`F09B`) | Wall-clock timing logged during FIN-04 `P0-10`/`P0-12` acceptance trials | `FIN-04` | `Dũng` & `Hoàng` |
| **`KPI-07`** | Overall Product Usability | System Usability Scale (`SUS`) & Willingness-to-Use | `NOT_MEASURED` | Official L4 `>= 68.0` / **`>= 80.0` L5 & `DEC-08` target** *(L3 `>=55.0`)* | Standard 10-item `SUS` composite across same `N=15` repeated-measures users (`M08.04`) | `FIN-05` | `Hoàng` & `Dũng` |

---

## 3. Stakeholder Consultation Execution Plan (`>= 3` Required Roles for `TC1`)

To satisfy `TC1` Level 4/5 without inventing quotes, `Nguyễn Thanh Hoàng` (lead) and `Ngô Đình Dũng` will conduct and archive **structured 15–20 minute interviews** with at least **3 distinct stakeholder perspectives** during `FIN-05` (`2026-12-09`–`2026-12-20`):

| Stakeholder Slot | Target Role / Persona (Real Participant, Non-Team) | Core Questions & Focus | Required Verifiable Artifact |
|---|---|---|---|
| **`STK-01`** | **Frequent Bilingual Movie Viewer** (non-IT student / working adult watching EN/VI films weekly) | Discovery friction, why recommendations feel generic, subtitle/language expectations, resume playback habits | Anonymized consent + dated interview notes / transcript summary + pain-point tags mapped to `F02/F07/F08` |
| **`STK-02`** | **Independent Content Curator / Media Club Admin** (person managing small video libraries or student film club archives) | Pain points uploading large files, metadata entry time, verifying TMDB accuracy before publish, broken video monitoring | Dated consultation record mapped to `F03 (TMDB HITL)`, `F09A`, `F09B`, `cleanup` |
| **`STK-03`** | **Faculty / Technical Software Evaluator or Web Accessibility Reviewer** *(independent from core team)* | UX clarity, explanation trustworthiness, cold-start behavior, responsive layout, demo reliability | Structured feedback form archived in FIN-07 appendix |

---

## 4. Competitor Benchmark Framework (`>= 3` Platforms for `TC1`)

Comparative analysis framework ready for factual population & citation in `FIN-07` (`Bao cao KLTN` Chapter 1):

| Dimension | Competitor A: **Netflix / Commercial SVOD** | Competitor B: **IMDb / Letterboxd** | Competitor C: **Open Self-Hosted Media (Jellyfin / Plex)** | **MovSug (Frozen `v1.1` Target)** |
|---|---|---|---|---|
| **Primary Recommendation Signal** | Large-scale proprietary CF + Deep Learning | Popularity, editorial lists, user-list similarity | Basic metadata sort / external plugins (no native TF-IDF explainer) | **Transparent `TF-IDF v1.1` + optional `MMR` diversity** |
| **Recommendation Explanation ("Why this?")** | Broad row labels ("Because you watched X") | Indirect tags / reviews | Minimal / absent | **Strict profile-overlap grounded tokens (EN/VI)** (`P0-11`) |
| **Playback Pipeline (`HLS`)** | Closed DRM CDN | None (trailers/links only) | Local transcoding (requires sysadmin setup) | **Browser `hls.js` + Dual `Local (F09A)` & `Cloudflare R2 (F09B)` -> HLS** |
| **Metadata Enrichment Control** | Automated internal studio feeds | Crowdsourced / studio | Automated scraper (error-prone overwrites) | **Human-in-the-Loop TMDB preview + explicit admin approval** |
| **Target Scale & Honest Limitation** | Global commercial scale | Metadata catalog only | Home server power users | **Academic prototype (`~40` demo films + `9,742` MovieLens eval)** |
