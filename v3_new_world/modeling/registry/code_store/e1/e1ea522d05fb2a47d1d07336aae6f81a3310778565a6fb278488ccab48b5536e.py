"""Polnaria graticule-furniture clip mask (R33-2 / ADQ-18, DT-02).

Detects the source map's graticule furniture in the Polnaria LAND mask —
latitude labels (70/75/80°S glyphs), dotted parallels, dashed meridians —
and emits a clip mask for the partition's declared-override mechanism
(`partition_overrides_v1.json`, kind "land_clip").

Conservative by construction: candidates are ONLY the v7 coverage
components with NO land adjacency (`assigned_instance` null — real coastal
slivers are assigned and untouchable). A candidate is furniture when:
  (a) THIN: half-thickness <= 3 px (the ADQ-12 measured bound for line/rim
      work vs real stamps' 5-14 px) — dotted parallels, meridian dashes; or
  (b) GLYPH: its centroid sits within +/-1.5 deg colatitude of a 5-degree
      graticule ring AND it is glyph-sized (<= 6,000 px) AND at least one
      OTHER candidate shares that ring within a 600-px cluster radius
      (label text comes in glyph groups; a lone real islet near a parallel
      does not).
Everything else stays land. Verification plate: the clip outlined on the
source art, published for the author.

Outputs (new generation, guarded):
  rf1/polnaria_graticule_clip_20260920_v1.npz   (key `clip`, native bool)
  rf1/polnaria_graticule_clip_20260920_v1.json  (per-component table)
  Review/overlays and ai output/polnaria_graticule_clip_plate.png
"""
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_native_geom_v1 as G

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
V7 = RF / "districts_20260920_v7"
POLN_FIT = RF / "polnaria_20260918_v4/fit2/polnaria_fit.json"
SRC = PROJECT / "Review/Cearoi reference images/Polnaria V2 with hills.png"
OUT_NPZ = RF / "polnaria_graticule_clip_20260920_v1.npz"
OUT_JSON = RF / "polnaria_graticule_clip_20260920_v1.json"
PUB = PROJECT / "Review/overlays and ai output"
S8 = np.ones((3, 3), bool)

THIN_HALF_T = 3.0          # ADQ-12 measured bound
RING_TOL_DEG = 1.5
GLYPH_MAX_PX = 6000
CLUSTER_R_PX = 600


def main():
    if OUT_NPZ.exists() or OUT_JSON.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    cz = np.load(V7 / "polnaria_coverage.npz", allow_pickle=False)
    Hn, Wn = (int(v) for v in cz["shape"])
    uncovered = np.unpackbits(cz["uncovered"], count=Hn * Wn).astype(bool) \
        .reshape(Hn, Wn)
    comps = json.loads((V7 / "polnaria_coverage_components.json")
                       .read_text(encoding="utf-8"))["components"]
    az = G.PolnariaAzeq.from_json(POLN_FIT)

    lab_u, n_u = ndimage.label(uncovered, S8)
    # centroids per component id (matches the components file: same labeling)
    idx = np.arange(1, n_u + 1)
    cy = ndimage.center_of_mass(uncovered, lab_u, idx)
    cent = {i: c for i, c in zip(idx, cy)}

    cands = []
    for c in comps:
        if c["assigned_instance"] is not None:
            continue
        i = c["component"]
        y, x = cent[i]
        colat = float(az.colat_deg(y, x))
        ring = 5.0 * round(colat / 5.0)
        ring_d = abs(colat - ring)
        cands.append(dict(component=i, n_px=c["n_px"], y=y, x=x,
                          half_t=c["half_thickness_px"], colat=colat,
                          ring=ring, ring_d=ring_d,
                          bbox=c["bbox_native"]))

    # glyph clustering: same ring (within tol), within CLUSTER_R of another
    for a in cands:
        a["thin"] = a["half_t"] <= THIN_HALF_T
        a["on_ring"] = a["ring_d"] <= RING_TOL_DEG and a["n_px"] <= GLYPH_MAX_PX
    for a in cands:
        a["clustered"] = False
        if not a["on_ring"]:
            continue
        for b in cands:
            if b is a or not b["on_ring"] or b["ring"] != a["ring"]:
                continue
            if np.hypot(a["y"] - b["y"], a["x"] - b["x"]) <= CLUSTER_R_PX:
                a["clustered"] = True
                break
    clip_ids = [a["component"] for a in cands
                if a["thin"] or (a["on_ring"] and a["clustered"])]
    clip = np.isin(lab_u, np.asarray(clip_ids, np.int32))
    keep = [a for a in cands if a["component"] not in set(clip_ids)]

    np.savez_compressed(OUT_NPZ, clip=np.packbits(clip, axis=None),
                        shape=np.array([Hn, Wn]),
                        _meta=np.array(json.dumps(dict(
                            producer=Path(__file__).name,
                            authority="R33-2 (ADQ-18)", packed=True))))
    OUT_JSON.write_text(json.dumps(dict(
        producer=Path(__file__).name, date=str(date.today()),
        authority="R33-2 (ADQ-18 approved fix); ADQ-12 thinness precedent",
        rules=dict(thin_half_t=THIN_HALF_T, ring_tol_deg=RING_TOL_DEG,
                   glyph_max_px=GLYPH_MAX_PX, cluster_r_px=CLUSTER_R_PX,
                   candidates="v7-unassigned components only"),
        n_candidates=len(cands), n_clipped=len(clip_ids),
        clipped_px=int(clip.sum()),
        kept_as_land=[dict(component=a["component"], n_px=a["n_px"],
                           colat=round(a["colat"], 2),
                           half_t=a["half_t"], bbox=a["bbox"])
                      for a in keep],
        clipped=[dict(component=a["component"], n_px=a["n_px"],
                      colat=round(a["colat"], 2), ring=a["ring"],
                      ring_d=round(a["ring_d"], 3), half_t=a["half_t"],
                      why=("thin" if a["thin"] else "glyph-on-ring"),
                      bbox=a["bbox"])
                 for a in cands if a["component"] in set(clip_ids)]),
        indent=1), encoding="utf-8")

    # ---- verification plate: clip outlined on the source art (downscaled 2x) ---
    Image.MAX_IMAGE_PIXELS = None
    src = Image.open(SRC).convert("RGB").resize((Wn // 2, Hn // 2))
    arr = np.array(src)
    small = clip.reshape(Hn // 2, 2, Wn // 2, 2).any(axis=(1, 3))
    edge = ndimage.binary_dilation(small, S8, 2) & ~small
    arr[small] = (255, 0, 0)
    arr[edge] = (255, 140, 0)
    keep_mask = np.isin(lab_u, np.asarray([a["component"] for a in keep],
                                          np.int32)) if keep else \
        np.zeros((Hn, Wn), bool)
    ksmall = keep_mask.reshape(Hn // 2, 2, Wn // 2, 2).any(axis=(1, 3))
    arr[ndimage.binary_dilation(ksmall, S8, 2)] = (0, 180, 0)
    img = Image.fromarray(arr)
    dr = ImageDraw.Draw(img)
    dr.rectangle([8, 8, 700, 76], fill=(248, 246, 240))
    dr.text((16, 14), "POLNARIA graticule clip (R33-2/ADQ-18): red=clipped "
            "furniture, orange=halo,", fill=(0, 0, 0))
    dr.text((16, 34), f"green=KEPT as land ({len(keep)} components). "
            f"Clipped {len(clip_ids)} components, {int(clip.sum()):,} px.",
            fill=(0, 0, 0))
    dr.text((16, 54), "Candidates were v7-UNASSIGNED components only; "
            "coastal slivers untouched.", fill=(0, 0, 0))
    img.save(PUB / "polnaria_graticule_clip_plate.png")
    print(f"CLIP_OK: {len(clip_ids)}/{len(cands)} unassigned components "
          f"clipped ({int(clip.sum()):,} px); {len(keep)} kept as land")
    for a in keep[:10]:
        print(f"  KEPT n_px={a['n_px']:>6} colat={a['colat']:6.2f} "
              f"half_t={a['half_t']:5.1f} bbox={a['bbox']}")


if __name__ == "__main__":
    main()
