# Cëaroi S12 rollout audit scope and decision record

Started 1 October 2026 in response to the author's request for a visual, code and data audit of S12_rollout_v2 against the supplied reference images, with three recomputation budgets and complex-terrain tests before recommending recomputation.

## Authority and scope

Read the current handoff, project master physical-model prompt, ChatGPT/AGENTS.md, F67–F69 of the build audit, the current manifest and R106/R107. The author's present request authorizes review, proposals and bounded pilot tests. It does not order production rollout, canon changes, replacement of candidates, or interruption of the ongoing islands work. All new outputs stay in this folder. Existing datasets are read in place; derived windows and experiment variants are retained separately. The delegation instruction in the master prompt is applied to independent visual and pipeline reviews. The author request supplies authorization for the small-window tests described here, without a second approval of the same work.

## Initial evidence and decisions

1. Treat S12_rollout_v2 as a named evidence set. Verify the actual driver and generation for each sheet; folder names and v17 labels are insufficient provenance. Initial records show v32, v33 and the Polnaria v34 adapter path.
2. Separate rendering visibility, resolvable terrain geometry, and unresolved sub-grid forms. Cosmetic contrast cannot establish physical realism. Source posters provide visual targets but not measured elevations or a universal map scale. Cached ETOPO arrays are the quantitative comparator where available.
3. Preserve successful terrain. Seek rendering-only improvements first; then bounded late-stage or tile-level changes; then consider more expensive model changes only if their measured/visible benefit warrants it.
4. Use named fixed pilot variants, not an undisclosed parameter search. Report retained and rejected variants, actual elapsed time, boundaries, changed elevations, and limits of local drainage evidence. Do not interpret an artificial window outlet as a valid full-basin outlet.
5. Inspection and pilots are expected to take minutes each. No continent-scale LEM or multi-day build is launched for this audit.
6. Keep an evidence trail of observations, hypotheses, tests and decisions. These are audit findings and concise rationale, not a record of private internal deliberation.

## Tool and environment record

The bundled Python is 3.12.14. Its default environment does not expose SciPy. Existing project scientific packages are present under ChatGPT/.python-packages, but the sandbox denied reading their contents. Requested use of those existing packages with elevated read access; no installation requested or performed. Read-only images and source review proceed independently.

## Concurrent reviewers

- pipeline_audit: source/run provenance, gates, compute history, selective recomputation dependencies.
- visual_audit: independent inspection of the eleven sheet plates and reference images.
- primary integrator: matched-scale evidence, pilot design/execution, source validation and final three-plan synthesis.

Production records remain authoritative. New recommendations are explicitly proposals; successful local experiments are not production validation.
