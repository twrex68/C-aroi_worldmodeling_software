# Habitability Read-Out — Status

## Coverage as of 2026-09-11

- **Northwest region (4 continents, 16 quadrants):** drafted in `HABITABILITY_v12.md`. Grounded in v12 pre-rerun L6/L7/L8 numbers + closed-form EBM temperature reconstruction that was subsequently discarded.
- **North-central region** (Kal Ushar, Alturëasia, Kethara): not drafted.
- **Northeast region** (Karas Guran, Ela Tarëm): not drafted.
- **Polar region** (Maris, Kal Torith, Sironia, Polnaria): not drafted.
- **Island chains** (14 letter-labeled locations, all named — see `HABITABILITY_v12.md` header): not drafted.

## Blocking on

The L4→L9 pipeline rerun (see `modeling/HANDOFF.md`) is expected to produce real, persisted temperature intermediates. Once complete, the fresh cascade output supersedes the reconstruction the NW draft used, and the whole read-out needs re-verification quadrant by quadrant + drafting the three remaining regions and island chains.

## What to do first when picking up

1. Read `modeling/HANDOFF.md` and confirm the L4→L9 rerun is complete before proceeding.
2. Re-verify NW-region numbers against the fresh v12 cascade output. Numbers that shift by >2% get called out and fixed.
3. Draft North-central, Northeast, Polar regions using the same per-continent-quadrant format the NW section established.
4. Draft island-chain entries (grouped: New Cathuay chain, Federation of Guran, Kal Fellorin chain, Isles of Fain, plus standalone islands New Dawn / Min Usha / Nassar / Renas / Emar / Muer Ero).
5. Include seasonal average temperatures per quadrant (was deferred in the NW draft because temperature data wasn't available — will be available post-rerun).
6. Rank multiple ideal areas per quadrant (was updated mid-draft; NW draft is single-best-place style and needs a re-pass under the ranked-multiple format).

## Format anchors already locked in with author

- One article per continent-quadrant (NW/NE/SW/SE of each continent).
- Region grouping method: compass quadrants of the world (Northwest, North-central, Northeast, Polar).
- Köppen naming: full name spelled out with letter marker in parens on first mention per quadrant.
- Multiple ideal areas per quadrant, ranked (updated after NW draft — NW draft still uses single-best-place format).
- Seasonal average temperatures per quadrant (waiting for L4→L9 rerun to have real T data).
- "Drawn choice" callouts should be preserved.
