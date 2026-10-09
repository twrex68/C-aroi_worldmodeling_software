# 14 — R-B1-10 sub-sea-level pit fill

**Written 2026-09-17, session S4.** Author ruling given the same session. Script:
`scripts/l3_pit_fill.py`, invoked from `scripts/l3_b1_finalize.py` (build v6).

## Physical target

Canon: **the Riftlands are the only land below sea level on Cëaroi.** Everywhere else, a land cell
below 0 m is either a real endorheic depression the author has not drawn, or an artifact. Build v5
had no floor at all — `l3_b1_finalize.py` clamped the ceiling and zeroed the sea, and nothing
stopped the erosion pass from cutting land below datum.

## What was measured, build v5

| sheet | sub-zero land outside rift | share of land | in coastal band | deepest cell |
|---|---|---|---|---|
| maris | 755,428 | 2.70% | 40% | −1,858 m |
| lp | 511,840 (+162,395 genuine rift) | 1.82% | 83% | **−41,070 m** |
| alturasia | 550,419 | 2.40% | — | −3,803 m |
| sironia | 535,581 | 2.06% | 37% | −1,653 m |
| karas_guran | 419,609 | 2.14% | 66% | −10,588 m |
| kal_torith | 400,178 | 1.79% | — | −1,060 m |
| arisca_ulthwain | 269,605 | 1.92% | 84% | −21,203 m |
| kethara | 201,428 | 1.31% | — | −4,381 m |
| ela_tarem | 111,739 | 0.74% | — | −10,132 m |
| kal_ushar | 73,473 | 1.70% | — | −4,306 m |

Zero of these cells fell inside the `lakes` mask on any sheet.

**Two populations, and they are not the same thing.**

1. **Coastal.** On the mountain sheets 66–84% of the sub-zero land sits within 30 px of ocean — the
   stream-power pass incising an outlet below base level at a river mouth. Physically explicable;
   numerically still wrong, because the outlet's base level *is* the sea.
2. **Interior.** On Maris and Sironia only 37–40% is coastal. The rest shows in a 1:1 render as
   isolated comma-shaped gouges on open hillslopes with no channel feeding them, and the
   pit-difference map (`b1/_B1_PITDIFF_<slug>.jpg`) shows them arranged in a **coherent diagonal
   fabric** — droplet tracks, not valleys.

The −10 km to −41 km tail (177 cells on LP alone below −5 km) is neither: it is numerical garbage
from the droplet deposition/incision pass.

## The rule

Operand: `neg = (h < 0) & land & ~rift & ~lakes`, 8-connected components.

| blob | test | action | reason |
|---|---|---|---|
| estuary | 8-connected to an ocean cell | set to **0 m** | its outlet is the sea; base level is 0 |
| rift-fed | touches the `rift` mask, not ocean | **left unchanged** | drains into a real depression; canon permits it |
| closed | neither | fill to the **minimum land elevation on its own boundary ring** | a gouge heals to the surrounding hillslope |

The ring is one cell of 3×3 dilation outside the blob; the minimum is taken over ring cells that are
land, not rift, and not themselves sub-zero — which by construction of the components means h ≥ 0,
so a closed blob can never be filled to a negative value. A blob whose ring has no such cell (fully
enclosed by ocean and rift) falls back to 0.

**Rejected alternatives**, and why:

- *Flat clamp `h = max(h, 0)` outside rift.* One line, but it truncates rather than heals: it leaves
  2% of land as flat patches sitting exactly at sea level, which L8 would then treat as sinks at
  datum and which a naive `h > 0` land test would misclassify. The gouge's shape survives as a scar.
- *Full priority-flood depression fill.* Correct in general, but it would also erase legitimate
  endorheic basins above sea level, which are not what was being fixed, and costs a full flood pass
  per 67 M-cell sheet instead of one connected-components pass.
- *Re-run B2 erosion with a floor in the droplet pass.* The fix at source, and the only one that
  removes the gouges rather than healing them. Rejected for now at ~90 min of rebuild plus a droplet
  code change and re-derivation, for a defect that moves no climate-relevant number. **Tracked as
  debt** — see limitations.
- *Accept as canon.* Rejected by the author: canon reserves sub-sea-level land to the Riftlands.

## Achieved results, build v6

Sub-zero land outside rift, after: **0 cells on nine sheets.** LP retains 1,258 cells in 113
rift-fed blobs at a minimum of −453 m, preserved deliberately. No NaN or inf on any sheet.

Hypsometry barely moves, which is the point — the fill removes artifacts, it does not retune the
world:

    sheet            land mean v5 -> v6 (m, excl. lakes)     touched cells
    lp                        806 -> 807                     1.15%
    alturasia                 769 -> 770                     —
    kethara                   703 -> 704                     —
    karas_guran               907 -> 908                     —
    ela_tarem                 618 -> 619                     —
    arisca_ulthwain           595 -> 596                     —
    kal_ushar                1096 -> 1097                    —
    kal_torith                382 -> 382                     —
    maris                     487 -> 488                     1.37%
    sironia                   395 -> 395                     0.91%

Every `pct_lt500` / `pct_gt3km` band figure is unchanged to the tenth of a point.

**A v5 defect fixed in passing:** the `_meta` string said build "v1" on a v5 product and quoted the
lake-INCLUDED land mean while the acceptance stats quoted the lake-EXCLUDED one, which is how LP was
simultaneously 769 m and 806 m. v6 states its build and both means, and the two now agree to 0.5 m.

## Constants

None. The rule is topological — connectivity and a boundary minimum — so there is nothing to tune
and nothing to sweep. That is deliberate: per the master prompt, a bound you can prove beats a clamp
you have to choose.

## Sensitivity

The only free choice is the connectivity (8 vs 4). 8-connectivity merges diagonally-touching gouges
into one blob and makes a diagonally coast-touching blob an estuary. With 4-connectivity a handful
of diagonal-only coastal blobs would instead be treated as closed and filled to their ring minimum
rather than 0 — a difference of metres on a few hundred cells. Not material.

## Known limitations

1. **This heals the symptom, not the cause.** The droplet pass still produces a directional gouging
   fabric; the fill only removes the part of it that crossed zero. Above sea level the same bias is
   still in the texture at smaller amplitude. Visible in `b1/_B1_PITDIFF_sironia.jpg` as a diagonal
   speckle through the continental interior. **Tracked debt: give the droplet pass a floor and a
   direction audit before any future B2 rebuild.**
2. **Estuary cells are now exactly 0 m and are still LAND.** Phase C must test land with the land
   mask, never with `h > 0`. Noted in the handoff.
3. **Closed blobs are filled flat** at their ring minimum. At the sizes involved (median well under
   1,000 cells) that is below the resolution anyone will look at, but a very large closed blob would
   read as a plateau. The largest on any sheet is 201,943 cells across 60 blobs on Maris — worth a
   look if Maris's interior ever renders oddly.

## Reproducibility

    python3 scripts/l3_b1_finalize.py SLUG intermediates/rf1/b1/SLUG_eroded_K200_i8_n0w12_a0D0x0_d1.5_b2.npy
    # or the whole sheet, backup + finalize + render with retry:
    bash scripts/b2_finalize_v6.sh SLUG

v5 products preserved at `intermediates/rf1/b1/_pre-rerun/cont_elev_<slug>_rf1_v5-prepitfill.npy`
(plus meta, acceptance and relief). Unit test of the three branches is in the session log; the
synthetic case checks estuary→0, closed→ring minimum, rift-adjacent untouched.

## Improvement priority

1. Floor and direction audit in the droplet pass (removes the cause).
2. Re-check the closed-blob fill once L8 hydrology exists — a filled blob that a real river would
   have drained should become a channel, not a flat.
3. Revisit whether estuary cells should carry a small positive value rather than 0, once Phase C's
   coastline treatment is settled.
