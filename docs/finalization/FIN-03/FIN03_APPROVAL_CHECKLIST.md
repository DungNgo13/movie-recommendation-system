# FIN-03 Approval, Supervisor Gate & Source Unblock Checklist

- **Document ID**: `FIN03-DOC-20`
- **FIN-03R Reconciliation Verdict**: `CORRECTED_BUT_SOURCE_BLOCKED`
- **FIN-03 Formal Approval Status**: **`PENDING`** (`fin03_approval = PENDING`)
- **FIN-04 Implementation Authorization**: **`PENDING`** (Do NOT edit application code until approved)

---

## 1. Checklist A — Official Source Unblocking (Owner Action Required Immediately)

- [ ] Ensure `.local/` is added to `.gitignore` **before** placing any private `.docx` / `.drawio` files (`git check-ignore -v .local` currently returns unignored!).
- [ ] Place all missing primary `.docx` and `.drawio` files (`SRC-01`–`SRC-05`, existing `W1–7`, existing thesis, `SRC-10`) into `.local/graduation-inputs/`.
- [ ] Verify `.gitignore` covers `.local/` so zero private files or personal info leak into Git history.
- [ ] Record SHA-256 checksums of imported templates in FIN-03 addendum / FIN-07 archive.
- [ ] Reconcile exact text diffs between `DOC-23..DOC-25` (`GRADUATION_COMMITMENT_FINAL_DRAFT_VI.md`, `PROJECT_OBJECTIVES_FINAL_DRAFT_VI.md`, `PROJECT_SCOPE_FINAL_DRAFT_VI.md`) and official `.docx` forms prior to `2026-12-12`.

---

## 2. Checklist B — Project Owner Review & Threshold Sign-Off (`SUP-03`)

- [ ] Confirm `M01`–`M14` registry thresholds & denominators in [`METRIC_REGISTRY.md`](./METRIC_REGISTRY.md) and [`METRIC_THRESHOLD_JUSTIFICATION.md`](./METRIC_THRESHOLD_JUSTIFICATION.md) (including official `TC2.7` SUS tiers `55/68/80` vs `DEC-08` owner target `15` users / `SUS >= 80`, and restored performance acceptance `2000/3000 ms` vs target `1000/1000 ms` vs stretch `300/500 ms`).
- [ ] Approve **`PROPOSED_REMAINING_WORK_ALLOCATION`** (`WP-D01..12` = `55` pts, `WP-H01..10` = `45` pts; `100` pts total of remaining work) in [`STUDENT_WORK_ALLOCATION_PLAN.md`](./STUDENT_WORK_ALLOCATION_PLAN.md).
- [ ] Approve **FIN-04A** implementation plan (`P0-01`, `P0-02` Option A head `b8a4e2c1d905`, `P0-09`) in [`FIN04_IMPLEMENTATION_HANDOFF.md`](./FIN04_IMPLEMENTATION_HANDOFF.md) before authorizing code changes.
- [ ] Confirm live Cloudflare R2 sandbox credentials and VPS SSH/TLS deployment access (`tltn.laetus.io.vn`) are ready solely inside encrypted/local `.env` / GitHub Secrets for FIN-04.

---

## 3. Checklist C — Supervisor Review & Blocking Rule Gates (`TS. PHAN THỊ THỂ`)

- [ ] **`SUP-01` (`G1` Gate before `2026-12-12`)**: Confirm in writing from `TS. PHAN THỊ THỂ` that the project's formal written commitment was submitted **before 50% of implementation time** (`G1`), distinct from `G9` individual contribution review (`12-30`).
- [ ] **`SUP-02` (`DEC-09` / `TC2.6` Level 5 Caveat)**: Confirm whether non-Docker Linux/Nginx/systemd VPS CI/CD satisfies `TC2.6`, OR mandate adding verified Docker Compose packaging before `12-21`/`12-31`.
- [ ] **`SUP-03`**: Review and approve frozen Vietnamese drafts (`DOC-23` Cam kết, `DOC-24` Mục tiêu, `DOC-25` Phạm vi) for `2026-12-12` portal submission.
- [ ] **`SUP-04`**: Validate stakeholder consultation scope (`STK-01`..`STK-03`) and 15-user external evaluation protocol (`FIN-05`).

---

## 4. Formal Sign-Off Record *(Blank Pending Physical/Digital Signature)*

| Role | Full Name / Title | Decision | Date | Signature / Reference |
|---|---|---|---|---|
| **Project Owner / Student 1** | Ngô Đình Dũng (`24810080`) | `PENDING` | `____-__-__` | `[PENDING_SIGNATURE]` |
| **Student 2** | Nguyễn Thanh Hoàng (`24810082`) | `PENDING` | `____-__-__` | `[PENDING_SIGNATURE]` |
| **Thesis Supervisor** | TS. PHAN THỊ THỂ | `PENDING` | `____-__-__` | `[PENDING_SIGNATURE]` |
