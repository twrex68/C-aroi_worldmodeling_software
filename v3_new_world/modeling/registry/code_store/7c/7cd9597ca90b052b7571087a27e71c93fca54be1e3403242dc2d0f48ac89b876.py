"""R-B1-10 sub-sea-level pit fill.

Canon: the Riftlands are the only land below sea level on Cearoi. Build v5 nonetheless carried
0.74-2.70% of each sheet's land below 0 m outside the rift mask, with a tail to -41,070 m on LP.
Two populations, and they are not the same thing:

  * cells at a river mouth, hard against the coast - the stream-power pass incising its outlet
    below base level. On the mountain sheets 66-84% of the sub-zero land sits in the coastal band.
  * isolated comma-shaped gouges on open hillslopes with no channel feeding them - droplet tracks.
    On Maris and Sironia only 37-40% is coastal; the rest is this.

Neither is a landform. This pass removes them without touching anything that is:

  estuary   blob 8-connected to ocean          -> 0 m   (its outlet is the sea; base level is 0)
  rift-fed  blob touching the rift mask        -> left alone, it drains into a real depression
  closed    blob touching neither              -> filled to the minimum land elevation on its
                                                  own boundary ring, so a gouge heals to the
                                                  surrounding hillslope rather than being
                                                  truncated flat at 0

Lakes are excluded from the operand entirely (they are carried as LAND through the build, and
measured zero sub-zero cells on all ten sheets, but the ruling says leave them alone).

Runs on masks only - no float math beyond the ring minimum - so it is cheap: one connected-
components pass and one 3x3 dilation per sheet.

Author ruling 2026-09-17 (session S4). Derivation: derivations/14_pit_fill.md
"""
import numpy as np, cv2

def fill_subsea_pits(h, land, rift, lakes=None, verbose=True):
    """h float32 (modified in place and returned), land/rift/lakes bool. Returns (h, report)."""
    neg = (h < 0) & land & ~rift
    if lakes is not None: neg &= ~lakes
    n_neg = int(neg.sum())
    rep = {"subzero_cells": n_neg, "estuary_cells": 0, "closed_cells": 0, "riftfed_cells": 0,
           "blobs": 0, "estuary_blobs": 0, "closed_blobs": 0, "riftfed_blobs": 0,
           "deepest_before_m": float(h[neg].min()) if n_neg else 0.0, "max_fill_m": 0.0}
    if n_neg == 0:
        if verbose: print("  no sub-sea-level land outside rift; nothing to do")
        return h, rep

    nlab, lab = cv2.connectedComponents(neg.astype(np.uint8), connectivity=8)
    nblob = nlab - 1
    rep["blobs"] = nblob

    # one-cell ring around every blob, carrying that blob's label
    labd = cv2.dilate(lab.astype(np.float32), np.ones((3, 3), np.uint8)).astype(np.int32)
    ring = (labd > 0) & (lab == 0)
    rl = labd[ring]
    del labd

    ocean = ~land
    touch_ocean = np.zeros(nlab, bool); touch_rift = np.zeros(nlab, bool)
    np.logical_or.at(touch_ocean, rl, ocean[ring])
    np.logical_or.at(touch_rift,  rl, rift[ring])

    # ring minimum over sound land only: not ocean, not rift, not itself sub-zero
    good = ring & land & ~rift & (h >= 0)
    ringmin = np.full(nlab, np.inf, np.float64)
    np.minimum.at(ringmin, rl[good[ring]], h[good])
    del ring, rl, good

    fillv = np.zeros(nlab, np.float32)
    kind = np.zeros(nlab, np.uint8)          # 0 leave, 1 estuary->0, 2 closed->ringmin
    for l in range(1, nlab):
        if touch_ocean[l]:
            kind[l] = 1; fillv[l] = 0.0
        elif touch_rift[l]:
            kind[l] = 0                      # drains into the rift; canon allows it below sea level
        else:
            kind[l] = 2
            fillv[l] = 0.0 if not np.isfinite(ringmin[l]) else np.float32(ringmin[l])

    sel = neg & (kind[lab] > 0)
    before = h[sel].copy() if sel.any() else np.empty(0, np.float32)
    newv = fillv[lab[sel]]
    if sel.any():
        rep["max_fill_m"] = float((newv - before).max())
        h[sel] = newv

    k = kind[lab]
    rep["estuary_cells"] = int((neg & (k == 1)).sum())
    rep["closed_cells"]  = int((neg & (k == 2)).sum())
    rep["riftfed_cells"] = int((neg & (k == 0)).sum())
    rep["estuary_blobs"] = int((kind[1:] == 1).sum())
    rep["closed_blobs"]  = int((kind[1:] == 2).sum())
    rep["riftfed_blobs"] = int((kind[1:] == 0).sum())
    rep["remaining_subzero_nonrift"] = int(((h < 0) & land & ~rift & (~lakes if lakes is not None else True)).sum())

    if verbose:
        print(f"  pit fill: {n_neg:,} sub-zero land cells in {nblob:,} blobs "
              f"(deepest {rep['deepest_before_m']:.0f} m) -> "
              f"estuary {rep['estuary_cells']:,} in {rep['estuary_blobs']:,} | "
              f"closed {rep['closed_cells']:,} in {rep['closed_blobs']:,} | "
              f"rift-fed left {rep['riftfed_cells']:,} in {rep['riftfed_blobs']:,} | "
              f"largest lift {rep['max_fill_m']:.0f} m | remaining {rep['remaining_subzero_nonrift']:,}")
    return h, rep

if __name__ == "__main__":
    import sys, json
    SL = sys.argv[1]; D = "intermediates/rf1"
    h = np.load(f"{D}/cont_elev_{SL}_rf1.npy")
    z = np.load(f"{D}/{SL}_rf1_masks.npz")
    h, rep = fill_subsea_pits(h, z["land"], z["rift"], z["lakes"])
    print(json.dumps(rep, indent=1))
