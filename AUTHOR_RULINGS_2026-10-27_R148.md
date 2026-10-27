# Author ruling R148 (2026-10-27): LP Stage D candidate wall stop and lone summit review

Recorded by the maintainer from the author's answers carried verbatim in `consulting - claude/2026-10-26_time_to_viable_candidate_diagnostic.md` §7 and the author's pasted candidate-first directive of 27 October. This records the author's decisions; the consultant document alone does not bind them.

## The author, verbatim

> Q1: raise the full Stage D wall stop to 18 h, all other limits unchanged.
>
> Q2: (a) report the lone summit gate on the plates and continue to review.

## R148-1 — full-run stop

The one whole-LP, full-duration Stage D review-candidate attempt has an 18 h (64,800 s) wall stop. Its worker, memory, disk, checkpoint, and same-command resume limits are unchanged. The five-step probe retains its separate short stop. Reaching 18 h is a stop for a reported per-tile ledger and author decision, not a silent resume.

## R148-2 — known lone summit gate

If the full run's `one_summit_per_lone` gate is red for the known `height_off_local_target_v56` family, count and mark the affected lones by sheet, ID and location; show target and realized summit heights on the review plates, and continue to author review after independent saved-file readback. A different summit failure, nonfinite elevation, new refusal, or source/protection/held-cell/ceiling failure remains a G2 stop. This ruling does not accept the geography, hydrology, or GIS.

## Scope

R148 applies only to the candidate-first milestone in the author's pasted directive. The consolidated G4 preflight and its single go still precede the runner binding, five-step probe, and full launch. No terrain equation or source is changed by this ruling.
