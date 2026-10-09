# Author rulings R8 — polar flattening, Sil timing, pre-erosion status

**Given 2026-09-18.** Chain: R2 → R3 → R4 → R5 → R6 → R7 → R8.

---

## R8-1 — Progressive polar flattening replaces the R-B1-7 hard cap

R-B1-7 capped LP north of 55°N at 2,950 m. That hard cap is **retired**. In its place:

**North.** Relief is flattened **15% at the highest latitude land actually reaches**, decaying
to zero equatorward. The anchor is **not the pole** — it is the northernmost land, which is Kal
Torith's tip, measured at **84.9°N** over its land mask.

**The decay reaches zero at 55°N** (author, option 1), giving **0.502 percentage points per
degree**. A first reading used 1 point per degree, which put zero at 70°N and reached only 7.3%
of LP's land — leaving 27.6% of the continent, the bulk of the fjordland between 55°N and 70°N,
entirely unflattened and still carrying the 8,424 m ceiling peak. R-B1-7 governed everything
north of 55°N, so the decay is stretched to cover the same ground while keeping the author's 15%
figure and the measured anchor.

    flatten_pct(lat) = clip( 15 * (lat - 55) / (84.9 - 55), 0, 15 )   for northern land

**South.** Polnaria takes a **uniform 20%** across the whole continent — that is R6-1's ice-cap
reduction, and it *is* the southern treatment. Polnaria does **not** also take the progressive
decay; the two would compound.

**Not covered by either rule:** non-Polnaria southern land, which reaches −74.9° (Ela Tarëm) and
−71.7° (Arisca-Ulthwain). Left untouched and reported rather than assumed symmetric.

### Achieved

    sheet         mean flattening   max      land mean m    max m
    kal_torith          4.71%     15.00%          310.8    5353.5
    maris               6.14%     12.71%          419.5    5831.6
    sironia             5.21%     11.66%          351.0    4730.6
    lp                  1.69%     12.89%          570.3    8424.0
    kethara             1.30%     11.83%          562.8    8424.0

## R8-2 — These fields are fresh and sharp, by design

The R7 height fields carry **no erosion or smoothing**: no fluvial stream-power, ridged
dissection, hillslope diffusion, droplet texture, cliffs or apron grassfire beyond derivation
11's linear apron. The author confirms this is intended at this stage.

**They are therefore not comparable to the post-erosion v6 statistics.** Every mean sits well
below v6's (LP 570 against 807, Kal Ushar 583 against 1097) because erosion redistributes mass
into the middle bands. The ordering between sheets differs too. Do not read the two tables
against each other.

## R8-3 — Sil craters come after erosion

The Sil craters are a **recent geological feature** and must be cut **after** the erosion passes,
not before. They are deliberately absent from the R7 height fields.

Canon depths and widths stay as derivation 11 records them.

## R8-4 — Preserve everything

All data, scripts and intermediates are to be kept so future sessions can analyse and resume.
Standing practice in this session: every run writes to a new versioned directory, nothing is
deleted or overwritten, and each output carries a `_meta` or report JSON naming its producer,
inputs and parameters.

Height generations on disk: `heights_r7_20260918` (first, `foot`-mask defect), `_v2` (hill mask
corrected, apron added), `_v3` (flattening anchored at 90°, superseded), `_v4` (anchor 84.9°,
zero at 70°, superseded), **`_v5` (current: zero at 55°, all eleven sheets)**.
