# Author rulings R110 (2026-10-01): ADQ-159 — isolated spikes flattened and graded

Recorded by the integrator (S12, Opus). Chain: … R108 → R109 → **R110**.

## R110-1 — the one-cell spikes (ADQ-159, D36): **flatten and grade to neighbours**
> *"adq159 flatten and grade to neighbours"*

*(impl)* A new pass, `l3_spike_grade_v1`, runs after Stage F and before the sea-cliff collapse (chain v6).

**What counts as a spike:** a group of 1–3 land cells standing more than **1,100 m above the highest cell of the ring
around it**, outside the authored range and lone stamps. The 1,100 m threshold is the integrator's reading: it is the
illiriac face limit (R107-7) exceeded on every side.

**The fix:** the group is replaced by the harmonic (Laplace) grade of its neighbours, so the ground grades smoothly
between them. A cell is never raised, and water never changes.

**The eleven-sheet sweep (2026-10-01, the candidates' Stage F):**
- Below the threshold: about 560 groups of 1–3 cells at 300–1,100 m above their ring, outside the stamps. These are the
  dissected terrain's own summits (300 m over a 1.6 km cell is about 10° on every side). They are left alone.
- Above the threshold: **16 needles on five sheets** — the D36 kind.
  - Ela Tarëm: 8 at the full threshold, three of them at about 5,560 m on low plains.
  - Arisca-Ulthwain: 3, one of 5,897 m.
  - Alturasia: 3.
  - LP: 2, one of 2,936 m in a channel.
  - Kal Torith: 1.
- Inside the stamps, 12 groups over 1,100 m are reported and left (Kal Torith 5, Maris 5, Kal Ushar 1, Karas Guran 1),
  since the author's lone and range rules govern those (ADQ-129).
- The Ela Tarëm test passes every gate: only lowering, only the spike cells, water bit-exact, and no spike left outside
  the stamps. D36's cell went from 5,568 m to 15.5 m.

**Refits.** Ela Tarëm, LP, Arisca-Ulthwain and Alturasia are refit again with the spike grade and the collapse together
(tag `20261001_c2`), superseding their `20261001_c1`. Kal Torith takes it in the three-island refit (R108-4). Kal Ushar,
Maris, Karas Guran, Kethara, Sironia and Polnaria have no spike outside the stamps.
