# Scope and organization audit — 7 November 2026

The original audit was read-only. The author subsequently approved PR #1 repairs and corrections to its recommendations on 7 November; the main report and handoff now distinguish those approved repairs from later proposals. Original observations and scans remain dated evidence. Terrain approvals and resource limits are unchanged.

| File | Content |
|---|---|
| [AUDIT_AND_ORGANIZATION_PLAN.md](AUDIT_AND_ORGANIZATION_PLAN.md) | The main report. It covers the recommendation, a scope/status matrix, the local-versus-GitHub comparison, the architecture, findings F01–F12, a render check, the target organization, storage policy, registry and test plan, the phases, and a self-review. |
| [MODEL_INVENTORY.json](MODEL_INVENTORY.json) | 28 model/component families. Each records the executable selected by the runner or loader, any candidates not wired in, status kept separate, location, and limitations. |
| [FILE_DISPOSITION.csv](FILE_DISPOSITION.csv) | 23 proposed dispositions, each with its owner, prerequisites, risk, rollback and phase. These are proposals, not authorization. |
| [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md) | Identities, the commands run with their elapsed time, read coverage, access gaps, and the checks that were not performed. |
| [IMPLEMENTATION_HANDOFF.md](IMPLEMENTATION_HANDOFF.md) | Work packages A1–A5, B1–B6 and C1–C3, with acceptance criteria and rollback for each. |
| Local `inventory/` | Historical machine scans: per-file hashes/Git state, version families, duplicate groups, absolute-path embedding and script references. Bulk scans remain preserved locally; only the compact scan summary and historical link-check record accompany this correction in Git. They describe the original audit, not current CI or production readiness. |
