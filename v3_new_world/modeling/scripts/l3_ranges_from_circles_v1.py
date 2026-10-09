"""R7: partition mountain ink into ranges, lone peaks, passes and valleys from author circles.

The author circled every mountain range in red on nine of the ten hill-art sheets, and set the
translation rules (2026-09-18):

  * A range means the mountains are connected to each other by ridges and valleys.
  * A stamp 60% or more inside a red circle is part of that range.
  * Lone mountains are uncircled, or touch less than 40% of a circled area. The farther from a
    range, the more dramatically they rise from the surrounding plains or elevated country.
  * Dense stamps mean closer ridges and fewer valleys. Stamp size sets max peak/ridge height.
    A range's width in stamps sets its relative size -- 2 stamps wide is smaller than 6 wide.
  * A complete separation in stamps is a PASS. Wide passes are saddle passes, broad transits of
    the range; narrow ones are ordinary passes. Others exist but are unresolvable at this scale.
  * A gap that is enclosed and does NOT pass through to non-mountain ground is a VALLEY.
  * Hill stamps inside a range are still hills under hill rules; they mark where the true range
    is transitioning to rough country.

This supersedes the old range/lone split, which used a connected-blob AREA break (LONE_PX,
10,000 px on LP) rather than stamp counts and authored boundaries.

Geometry only. Produces the classification and its measurements for review; assigns no heights.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None
PROJECT = Path(__file__).resolve().parents[3]
REVIEW = PROJECT / "Review"
S8 = np.ones((3, 3), bool)

CIRCLED = {
    "lp": "Lishan and Palantine V2 flat hill extent- ranges circled.png",
    "alturasia": "Altruëasia v2 flat hill extent- ranges circled.png",
    "arisca_ulthwain": "Arisca and ulthwain flat hill extent - ranges circled.png",
    "ela_tarem": "Ela Tarëm hill extent- ranges circled.png",
    "kal_torith": "Kal Torith flat hill extent- ranges circled.png",
    "kal_ushar": "Kal Ushar update flat zoom hill extent- ranges circled.png",
    "karas_guran": "Karas Guran flat hill extent - ranges circled.png",
    "kethara": "Kethara Detail flat hill extent - ranges circled.png",
    "sironia": "Sironia flat hill extent - ranges circled.png",
    "maris": "Maris Flat hill extent- ranges circled.png",
    "polnaria": "Polnaria V2 with hills- ranges circled.png",
}
# R7-3 keys peak height to stamp size, so the scale reference must be trustworthy. Measured from
# isolated components and converted to ground scale, seven sheets agree at 124-174 km across.
# Kal Torith (28 km) and Sironia (69 km) disagree, and they have much the smallest samples of
# isolated stamps -- almost everything on them is circled, so few stamps are left to measure.
# Author agreed: fall back to the cross-sheet consensus where the local estimate is untrustworthy.
# Relative stamp size WITHIN a sheet is untouched, which is what R7-3 actually uses.
CONSENSUS_STAMP_KM = 141.0
MIN_LONE_SAMPLE = 30
PLAUSIBLE_KM = (90.0, 220.0)
KM_PER_DEG = 183.42
MEMBER_IN = 0.60      # author: >=60% inside a circle -> part of the range
LONE_OUT = 0.40       # author: <40% inside -> lone mountain
MIN_RANGE_PX = 3000   # reject stray red marks only. The small island ranges are genuine and
                      # sit near 11,000 px; a 20,000 floor silently dropped three of LP's ten.


def red_ranges(path, shape):
    im = np.asarray(Image.open(path).convert("RGB"))
    if im.shape[:2] != shape:
        raise ValueError(f"circled sheet {im.shape[:2]} != masks {shape}")
    r = im[..., 0].astype(np.int16); g = im[..., 1].astype(np.int16); b = im[..., 2].astype(np.int16)
    red = (r > 130) & (r > g + 50) & (r > b + 50)
    del im, r, g, b
    # The circles are hand-drawn strokes; close small breaks before filling, or a leaky circle
    # floods the whole sheet and the range is lost.
    red = ndimage.binary_closing(red, S8, iterations=6)
    filled = ndimage.binary_fill_holes(red)
    lab, n = ndimage.label(filled, structure=S8)
    area = np.bincount(lab.ravel(), minlength=n + 1); area[0] = 0
    keep = np.flatnonzero(area >= MIN_RANGE_PX)
    out = np.zeros(lab.shape, np.int32)
    for i, k in enumerate(keep, 1):
        out[lab == k] = i
    return out, red, len(keep)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--gen", default="inner_foothills_v4_20260918_01")
    ap.add_argument("--output", required=True, type=Path)
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=True)

    # R7-1: a mountain stamp is mountain in full. The lower-slope colour change is artistic only,
    # so mountain ink is the whole stamp set, never a warm/cool split.
    if a.slug == "polnaria":
        # The eleventh sheet: own extraction, polar frame, own whole-stamp mountain mask.
        mp = PROJECT / "v3_new_world/modeling/intermediates/rf1/polnaria_20260918_v5/polnaria_rf1_masks.npz"
        z = np.load(mp, allow_pickle=False)
        land, mnt, hill = z["land"], z["mountain"], z["hill"]
        px_per_deg = json.loads((PROJECT / "v3_new_world/modeling/intermediates/rf1/"
                                 "polnaria_20260918_v4/fit2/polnaria_fit.json"
                                 ).read_text(encoding="utf-8"))["fitted"]["px_per_deg_colat"]
    else:
        mp = (PROJECT / "ChatGPT/physical_model/outputs" / a.gen / a.slug /
              f"intermediates/rf1/{a.slug}_rf1_masks.npz")
        z = np.load(mp, allow_pickle=False)
        land = z["land"]
        mnt = z["ranges"] | z["lone"]
        hill = z["foot"]
        t = json.loads((PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/"
                        "refit_drymatched_20260918" / a.slug / "candidate_transform.json"
                        ).read_text(encoding="utf-8"))
        px_per_deg = (1024 / 360.0) * 8.0 / t["nominal_scale"]

    rng, red, nr = red_ranges(REVIEW / CIRCLED[a.slug], land.shape)

    # --- assign mountain ink components to ranges by the 60/40 rule -------------------------
    mlab, mn = ndimage.label(mnt, structure=S8)
    marea = np.bincount(mlab.ravel(), minlength=mn + 1); marea[0] = 0
    inside_any = rng > 0
    n_in = np.bincount(mlab[inside_any], minlength=mn + 1)
    frac = np.divide(n_in, np.maximum(marea, 1), dtype=float)

    member = np.zeros(mn + 1, bool); lonely = np.zeros(mn + 1, bool); ambiguous = np.zeros(mn + 1, bool)
    member[1:] = frac[1:] >= MEMBER_IN
    lonely[1:] = frac[1:] < LONE_OUT
    ambiguous[1:] = ~member[1:] & ~lonely[1:]

    # which range each member belongs to: the one holding most of its ink
    owner = np.zeros(mn + 1, np.int32)
    for i in np.flatnonzero(member):
        vals = rng[mlab == i]
        vals = vals[vals > 0]
        if len(vals):
            owner[i] = np.bincount(vals).argmax()

    range_mnt = member[mlab] & (mnt)
    lone_mnt = lonely[mlab] & mnt
    amb_mnt = ambiguous[mlab] & mnt

    # --- characteristic stamp size, measured from unmerged lone stamps ----------------------
    lone_areas = marea[np.flatnonzero(lonely)]
    lone_areas = lone_areas[lone_areas > 200]
    measured_px = float(np.median(lone_areas)) if len(lone_areas) else float("nan")
    measured_km = (np.sqrt(measured_px) / px_per_deg * KM_PER_DEG) if measured_px == measured_px else float("nan")
    consensus_px = (CONSENSUS_STAMP_KM / KM_PER_DEG * px_per_deg) ** 2
    trusted = (len(lone_areas) >= MIN_LONE_SAMPLE and measured_km == measured_km
               and PLAUSIBLE_KM[0] <= measured_km <= PLAUSIBLE_KM[1])
    stamp_px = measured_px if trusted else consensus_px
    stamp_w = float(np.sqrt(stamp_px))
    stamp_src = "measured" if trusted else "consensus fallback"

    # --- per-range measurements -------------------------------------------------------------
    # Cropped to each range's bounding box. Running the distance transforms over the full
    # 7572x8192 frame cost 3m13s a sheet; cropping makes it seconds.
    #
    # Gap semantics follow the author exactly:
    #   valley = a gap ENCLOSED by mountain ink, not passing through to non-mountain ground.
    #            That is precisely fill_holes(ink) & ~ink, so it is computed, not guessed.
    #   pass   = a COMPLETE SEPARATION in stamps, i.e. the range's ink falls into two or more
    #            pieces. The gap width is the separation between the pieces, recovered by
    #            dilating until they merge (single-linkage): merging at radius k means the
    #            pieces were 2k apart. Wide separations are saddle passes, narrow ones ordinary.
    #
    # The generous margin of open ground the author left inside each hand-drawn circle is NOT a
    # gap in the range and is excluded by both tests -- an earlier version counted that margin
    # as a valley and reported 65 of them on LP.
    rows = []
    objs = ndimage.find_objects(rng)
    for rid in range(1, nr + 1):
        sl = objs[rid - 1]
        if sl is None:
            continue
        poly = rng[sl] == rid
        ink = poly & mnt[sl]
        if not ink.any():
            continue
        dt = ndimage.distance_transform_edt(ink)
        width_px = 2.0 * float(dt.max())

        valley_mask = ndimage.binary_fill_holes(ink) & ~ink
        vlab, vn = ndimage.label(valley_mask, structure=S8)
        varea = np.bincount(vlab.ravel(), minlength=vn + 1); varea[0] = 0
        # Very small ranges are genuine (author: "circling very small ranges, the stamps may be
        # getting fuzzed out even at 8k"). A floor fixed at a quarter-stamp erases them, so the
        # floor also scales to the range's own ink and never exceeds a quarter of it.
        floor = max(200.0, min(0.25 * stamp_px, 0.25 * float(ink.sum())))
        valleys = int((varea >= floor).sum())
        valley_px = int(varea[varea >= floor].sum())

        # complete separations, and the width of each
        ilab, icount = ndimage.label(ink, structure=S8)
        iarea = np.bincount(ilab.ravel(), minlength=icount + 1); iarea[0] = 0
        real = int((iarea >= floor).sum())
        gaps = []
        if real > 1:
            prev = real
            grown = ink.copy()
            for k in range(1, 61):
                grown = ndimage.binary_dilation(grown, S8)
                gl, gc = ndimage.label(grown, structure=S8)
                ga = np.bincount(gl.ravel(), minlength=gc + 1); ga[0] = 0
                cur = int((ga >= floor).sum())
                while cur < prev:
                    gaps.append(2 * k)           # merged at radius k -> separation 2k px
                    prev -= 1
                if prev <= 1:
                    break
        rows.append({
            "range_id": rid, "poly_px": int(poly.sum()), "mountain_px": int(ink.sum()),
            "fill_fraction": round(float(ink.sum()) / float(poly.sum()), 3),
            "width_px": round(width_px, 1),
            "width_in_stamps": round(width_px / stamp_w, 2),
            "est_stamp_count": round(float(ink.sum()) / stamp_px, 1),
            "ink_pieces": real,
            "hill_px_inside": int((poly & hill[sl] & ~ink).sum()),
            "valleys": valleys, "valley_px": valley_px,
            "passes": len(gaps),
            "pass_widths_px": sorted(gaps, reverse=True),
        })

    meta = {
        "producer": Path(__file__).name, "slug": a.slug, "generation": a.gen,
        "author_ruling": "R7 2026-09-18: ranges from author red circles; 60% in -> member, "
                         "<40% -> lone; complete separation -> pass (wide=saddle); enclosed gap "
                         "-> valley; hills inside a range stay hills; mountain stamps are "
                         "mountain in full, lower-slope colour is artistic only",
        "supersedes": "the LONE_PX area break used by the R3 extractor to split ranges from lone",
        "circled_sheet": CIRCLED[a.slug],
        "characteristic_stamp_px": round(stamp_px, 1),
        "characteristic_stamp_width_px": round(stamp_w, 1),
        "stamp_scale_source": stamp_src,
        "stamp_measured_px": round(measured_px, 1) if measured_px == measured_px else None,
        "stamp_measured_km": round(measured_km, 1) if measured_km == measured_km else None,
        "stamp_used_km": round(stamp_w / px_per_deg * KM_PER_DEG, 1),
        "lone_sample_size": int(len(lone_areas)),
        "native_px_per_deg": round(px_per_deg, 1),
        "counts": {
            "ranges_drawn": nr,
            "mountain_components": int(mn),
            "members": int(member.sum()), "lone": int(lonely.sum()),
            "ambiguous_40_to_60pct": int(ambiguous.sum()),
            "range_mountain_px": int(range_mnt.sum()), "lone_mountain_px": int(lone_mnt.sum()),
            "ambiguous_px": int(amb_mnt.sum()),
        },
        "ranges": rows,
        "note_ambiguous": "Components between 40% and 60% inside a circle are unruled. Left "
                          "unassigned and reported; they are NOT silently forced either way.",
        "status": "geometry proposal; no heights assigned; visual review required",
    }
    np.savez_compressed(a.output / f"{a.slug}_ranges.npz", range_id=rng, range_mnt=range_mnt,
                        lone_mnt=lone_mnt, amb_mnt=amb_mnt, owner=owner[mlab].astype(np.int32),
                        _meta=np.array(json.dumps(meta)))
    (a.output / f"{a.slug}_ranges.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    c = meta["counts"]
    print(f"{a.slug:16} ranges {c['ranges_drawn']:3d}  members {c['members']:4d}  lone {c['lone']:4d}"
          f"  amb {c['ambiguous_40_to_60pct']:3d}  stamp {meta['stamp_used_km']}km({stamp_src[:4]})"
          f"  passes {sum(r['passes'] for r in rows):3d}  valleys {sum(r['valleys'] for r in rows):3d}"
          f"  widths(stamps) {[round(r['width_in_stamps'],1) for r in rows if r['width_in_stamps']]}")


if __name__ == "__main__":
    main()
