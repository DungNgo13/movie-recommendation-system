# FIN-03 Approval, Supervisor Gate & Source Unblock Checklist

- **Document ID**: `FIN03-DOC-20`
- **FIN-03 Execution Verdict**: `PARTIAL_BLOCKED_SOURCE_ACCESS`
- **FIN-03 Formal Approval Status**: **`PENDING`** (`fin03_approval = PENDING`)
- **FIN-04 Implementation Authorization**: **`PENDING`** (Do NOT edit application code until approved)

---

## 1. Checklist A — Official Source Unblocking (Owner Action Required Immediately)

- [ ] Place all 13 primary `.docx`, `.drawio`, and official rubric/report files (`SRC-01`–`SRC-13`) into gitignored `.local/graduation-inputs/`.
- [ ] Verify `.gitignore` covers `.local/` so zero private files or personal info leak into Git history.
- [ ] Record SHA-256 checksums of imported templates in FIN-03 addendum / FIN-07 archive.
- [ ] Reconcile exact text diffs between `DOC-23..DOC-25` (`GRADUATION_COMMITMENT_FINAL_DRAFT_VI.md`, `PROJECT_OBJECTIVES_FINAL_DRAFT_VI.md`, `PROJECT_SCOPE_FINAL_DRAFT_VI.md`) and official `.docx` forms prior to `2026-12-12`.

---

## 2. Checklist B — Project Owner Review & Threshold Sign-Off (`SUP-03`)

- [ ] Confirm `M01`–`M14` registry thresholds & denominators in [`METRIC_REGISTRY.md`](./METRIC_REGISTRY.md) and [`METRIC_THRESHOLD_JUSTIFICATION.md`](./METRIC_THRESHOLD_JUSTIFICATION.md) (including transparent dual reporting of `SUS >= 70.0` academic floor vs `SUS >= 80.0` `DEC-08` target).
- [ ] Approve Student Forward WBS Plan (`WP-D01..12` = `55` pts, `WP-H01..10` = `45` pts; `100` pts total) in [`STUDENT_WORK_ALLOCATION_PLAN.md`](./STUDENT_WORK_ALLOCATION_PLAN.md).
- [ ] Approve `FIN-04` technical handoff specification (`P0-01`–`P0-12` + `POST_BASELINE_ADDITION` `FIN4-09`) and authorize transition from FIN-03 planning to FIN-04 implementation.
- [ ] Confirm live Cloudflare R2 sandbox credentials and VPS SSH/TLS deployment access (`tltn.laetus.io.vn`) are ready solely inside encrypted/local `.env` / GitHub Secrets for FIN-04.

---

## 3. Checklist C — Supervisor Review & Blocking Rule Gates (`TS. PHAN THỊ THỂ`)

- [ ] **`SUP-01` (`G1` Gate before `2026-12-12`)**: Confirm whether baseline state + signed commitment satisfies **`G1` (`>= 50%` progress & timely commitment)** and clarify 2-student contribution split expectations under `G1`/`G9`.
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
