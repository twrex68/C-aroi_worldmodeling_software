"""L3 canonical pixel partition, v1 — the Phase B.1/B.2 pilot repair (S6 plan).

Builds ONE exhaustive, mutually exclusive classification of every native pixel, with the
geometry the height stage must consume instead of re-deriving. It repairs, with executable
invariants, the two verified P1 defects the S5 audit found in the height pass:

  F01 / 4.1  Range members were clipped at the circle (`circle_polygon & range_mnt`), so
             2.18% of range pixels (LP: 69,340) received no mountain treatment. Here range
             evidence is grouped by the range stage's whole-member `owner` raster over each
             component's full extent. The circle is membership evidence, not a physical clip.
  F02 / 4.2  `gaps = (rid>0) & ~mnt & land` lowered authored hills and the generous circle
             margins as passes. Here hills stay hills (R7-5), margins become a protected
             MARGIN class (R7-4), and only real enclosed gaps (valleys) and measured
             separations (pass corridors) carry gap semantics.
  F02 / 4.3  Pass/valley geometry was measured then discarded. Here valley interiors and
             pass corridors are PERSISTED as label rasters plus a corridor table
             (range, piece pair, separation px, throat point).

Also persisted (heals part of 4.6 for the pilot): the final land mask after the R13 fjord
override, sealed lake body IDs with their R16-3 names, and override provenance.

Classes (uint8): 0 ocean · 1 fjord_open(R13) · 2 lake(R12) · 3 channel(drawn drain) ·
4 range_mountain · 5 lone_mountain(incl. R10 ambiguous) · 6 hill(R3/R4/R7-5) ·
7 pass_authored(R15-8) · 8 valley(R7-4) · 9 pass_corridor(measured separation) ·
10 rift · 11 margin(inside circle, protected) · 12 plain.

Assignment is by explicit priority (water, mountains, channel, hill, authored pass, valley,
corridor, rift, margin, plain); the invariant suite asserts coverage and the healed defects,
and the run REFUSES to write outputs if any invariant fails.
"""
import argparse, json
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
RANGES = PROJECT / "v3_new_world/modeling/intermediates/rf1/ranges_20260918_v3"
GEN = "inner_foothills_v4_20260918_01"
OUT = PROJECT / "v3_new_world/modeling/intermediates/rf1/partition_20260920_v3"
# v2: small enclosed land-mask pinholes (<2,000 px) are filled on every sheet — the
# bluish crevice shading between dense stamps read as "water" in extraction, rendering
# as sea-blue specks inside mountains (author-spotted). Large enclosed water (the Palan
# Sea and friends) is untouched: real interior seas stay sea.
# v3 (2026-09-20): overrides read ONLY from partition_overrides_v1.json (S7-06/B.6 —
# filename-existence discovery removed); LP rift replaced by the ADQ-9 full-basin
# re-extraction (R16-2, 540,404 px vs the 162,636 px core; confirm plate published).
# v4 (2026-09-20, R33-2/ADQ-18): new override kind "land_clip" — pixels REMOVED from
# the land mask before anything else (Polnaria graticule labels/parallels/dashes,
# 28,148 px; detection + verification plate: c1_polnaria_graticule_clip_v1.py).
# A packed entry ("packed": true) stores the mask via np.packbits + `shape`.

S8 = np.ones((3, 3), bool)
CORRIDOR_SLACK_PX = 6          # corridor = pixels within this of the minimal crossing path
SEP_MAX_PX = 120               # separations beyond this are not passes (matches range stage's 2*60)
LAKE_SILL_PX = 3               # R12 land sill where freshwater annotation ran to the shore
CLS = {"ocean": 0, "fjord": 1, "lake": 2, "channel": 3, "range": 4, "lone": 5,
       "hill": 6, "pass_authored": 7, "valley": 8, "pass_corridor": 9, "rift": 10,
       "margin": 11, "plain": 12}
LP_LAKE_NAMES = ["Carrand Sea system (Carrand/Wuran/Osul, R15-2/R16-3)", "Huira Lasa",
                 "Lake Saral", "Lake Lantyr", "Dainbalu Lake"]


class _PolnariaFields:
    """Adapter: Polnaria has no resolved_fields.npz; masks come from its own extraction
    (R6). No lakes/drain/passes/rift annotations exist on that sheet.

    Land repair (2026-09-19, author-verified): the v5 land mask carries speckle HOLES where
    the background test bit dark crag/snow ink inside ordinary inland stamps, and the
    "mountain" mask carries the disc-rim/page ring (40,440 px, half-thickness <=3 px vs
    real stamps' 5-14). Measured, then confirmed on the art: no stamp actually overlaps
    the coast. Fix: fill interior land holes; downstream evidence is clipped to this land,
    which drops the rim ring and re-grounds the speckles. No coastline changes."""

    def __init__(self):
        m = np.load(PROJECT / "v3_new_world/modeling/intermediates/rf1/"
                    "polnaria_20260918_v5/polnaria_rf1_masks.npz", allow_pickle=False)
        land = ndimage.binary_fill_holes(m["land"])
        z = np.zeros_like(land)
        self._d = {"land": land, "hill": m["hill"] & land, "inner_foothills": z,
                   "lakes": z, "drain": z, "passes": z, "rift": z}
        self.files = list(self._d)

    def __getitem__(self, k):
        return self._d[k]


def load(slug):
    z = np.load(RANGES / f"{slug}_ranges.npz", allow_pickle=False)
    meta = json.loads(str(z["_meta"]))
    if slug == "polnaria":
        rf = _PolnariaFields()
    else:
        rf = np.load(PROJECT / "ChatGPT/physical_model/outputs" / GEN / slug /
                     "resolved_fields.npz", allow_pickle=False)
    # v3: overrides come ONLY from the explicit declaration file (S7-06/B.6 repair —
    # no filename-existence discovery). Each entry carries its authority.
    rf1 = PROJECT / "v3_new_world/modeling/intermediates/rf1"
    decl = json.loads((rf1 / "partition_overrides_v1.json").read_text(encoding="utf-8"))
    fjord = None
    rift_ov = None
    land_clip = None
    applied = []
    for ent in decl["overrides"].get(slug, []):
        with np.load(rf1 / ent["path"], allow_pickle=False) as o:
            if ent["kind"] == "fjord":
                fjord = o[ent["key"]]
            elif ent["kind"] == "rift":
                rift_ov = o[ent["key"]]
            elif ent["kind"] == "land_clip":            # v4 (R33-2/ADQ-18)
                if ent.get("packed"):
                    hh, ww = (int(v) for v in o["shape"])
                    land_clip = np.unpackbits(
                        o[ent["key"]], count=hh * ww).astype(bool) \
                        .reshape(hh, ww)
                else:
                    land_clip = o[ent["key"]].astype(bool)
        applied.append({k: ent[k] for k in ("kind", "path", "authority")})
    return z, meta, rf, fjord, rift_ov, land_clip, applied


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    ap.add_argument("--out", default=None,
                    help="new generation directory (required to rerun: existing "
                         "generations are immutable)")
    a = ap.parse_args()
    slug = a.slug
    out = Path(a.out) if a.out else OUT
    # S7-06 immutability guard (R25-1): published generations are frozen. Refuse to
    # overwrite; a rerun must name a NEW generation directory via --out.
    hit = [str(p) for p in (out / f"{slug}_partition.npz",
                            out / f"{slug}_partition.json") if p.exists()]
    if hit:
        raise SystemExit("REFUSED (S7-06 guard): outputs already exist and generations "
                         "are immutable — pass --out <new dir>:\n  " + "\n  ".join(hit))
    out.mkdir(parents=True, exist_ok=True)

    z, meta, rf, fjord, rift_ov, land_clip, overrides_applied = load(slug)
    rid = z["range_id"]                      # circle polygons (membership evidence)
    owner = z["owner"]                       # whole-member ownership raster (range stage)
    range_mnt = z["range_mnt"]
    lone_mnt = z["lone_mnt"] | z["amb_mnt"]  # R10: ambiguous -> lone
    land0 = rf["land"]
    if land_clip is not None:                # v4 (R33-2): furniture is not land
        land0 = land0 & ~land_clip
    if slug == "polnaria":
        # author-verified artifact cleanup (see _PolnariaFields): rim/page ring and
        # stroke fragments are not mountain evidence; speckles re-grounded by land fill.
        range_mnt = range_mnt & land0
        lone_mnt = lone_mnt & land0
    lakes0 = rf["lakes"]
    drain = rf["drain"] if "drain" in rf.files else np.zeros_like(land0)
    hill = rf["hill"] | rf["inner_foothills"]
    passes_auth = rf["passes"]
    rift = rf["rift"]
    if rift_ov is not None:                  # v3: ADQ-9 full basin (R16-2, R25-3)
        rift = rift_ov

    # --- land-mask pinhole fill (v2): small enclosed holes are art shading, not sea ------
    holes = ndimage.binary_fill_holes(land0) & ~land0
    if holes.any():
        hl, hn = ndimage.label(holes, S8)
        ha = np.bincount(hl.ravel(), minlength=hn + 1)
        small = ha < 2000
        small[0] = False
        land0 = land0 | small[hl]

    # --- water first: R13 fjords open, R12 lakes sealed from the sea -----------------------
    fj = fjord if fjord is not None else np.zeros_like(land0)
    land = land0 & ~fj
    lakes = lakes0 & ~fj & land
    ocean = ~land
    sill = lakes & ndimage.binary_dilation(ocean, S8, LAKE_SILL_PX)
    lakes_sealed = lakes & ~sill             # sill pixels return to land classes below

    H, W = land.shape
    cls = np.full((H, W), CLS["ocean"], np.uint8)
    cls[fj] = CLS["fjord"]
    unclaimed = land.copy()

    def claim(mask, code):
        m = mask & unclaimed
        cls[m] = code
        unclaimed[m] = False
        return int(m.sum())

    n_lake = claim(lakes_sealed, CLS["lake"])
    n_range = claim(range_mnt, CLS["range"])
    n_lone = claim(lone_mnt, CLS["lone"])
    n_chan = claim(drain, CLS["channel"])
    n_hill = claim(hill, CLS["hill"])
    n_pauth = claim(passes_auth, CLS["pass_authored"])

    # --- valleys + pass corridors per OWNER component, full bbox (never circle-clipped) ----
    stamp_px = float(meta["characteristic_stamp_px"])
    valley_id = np.zeros((H, W), np.int16)
    corridor_id = np.zeros((H, W), np.int16)
    corridor_rows = []
    v_count = 0
    c_count = 0
    for r in range(1, int(owner.max()) + 1):
        ink_full = (owner == r) & range_mnt
        if not ink_full.any():
            continue
        ys, xs = np.nonzero(ink_full)
        pad = SEP_MAX_PX + 8
        y0, y1 = max(0, ys.min() - pad), min(H, ys.max() + pad + 1)
        x0, x1 = max(0, xs.min() - pad), min(W, xs.max() + pad + 1)
        sl = (slice(y0, y1), slice(x0, x1))
        ink = ink_full[sl]
        floor = max(200.0, min(0.25 * stamp_px, 0.25 * float(ink.sum())))

        # valleys: enclosed gaps in the WHOLE member ink (R7-4)
        vm = ndimage.binary_fill_holes(ink) & ~ink
        vl, vn = ndimage.label(vm, S8)
        va = np.bincount(vl.ravel(), minlength=vn + 1); va[0] = 0
        for vi in np.flatnonzero(va >= floor):
            m = np.zeros((H, W), bool)
            m[sl] = vl == vi
            got = claim(m, CLS["valley"])
            if got:
                v_count += 1
                valley_id[(cls == CLS["valley"]) & m] = v_count

        # pass corridors: measured separations between real ink pieces (R7-4)
        il, ic = ndimage.label(ink, S8)
        ia = np.bincount(il.ravel(), minlength=ic + 1); ia[0] = 0
        pieces = np.flatnonzero(ia >= floor)
        if len(pieces) >= 2:
            dts = {p: ndimage.distance_transform_edt(il != p).astype(np.float32)
                   for p in pieces}
            for i in range(len(pieces)):
                for j in range(i + 1, len(pieces)):
                    s = dts[pieces[i]] + dts[pieces[j]]
                    smin = float(s.min())
                    if smin > SEP_MAX_PX:
                        continue
                    corr = (s <= smin + CORRIDOR_SLACK_PX) & ~ink
                    m = np.zeros((H, W), bool)
                    m[sl] = corr
                    got = claim(m, CLS["pass_corridor"])
                    if got:
                        c_count += 1
                        corridor_id[(cls == CLS["pass_corridor"]) & m] = c_count
                        ty, tx = np.unravel_index(np.argmin(s), s.shape)
                        corridor_rows.append({
                            "corridor_id": c_count, "range_id": r,
                            "pieces": [int(pieces[i]), int(pieces[j])],
                            "separation_px": round(smin, 1), "pixels": got,
                            "throat_yx": [int(ty + y0), int(tx + x0)],
                            "wide_saddle": bool(smin >= 0.5 * np.sqrt(stamp_px))})

    n_rift = claim(rift, CLS["rift"])
    n_margin = claim(rid > 0, CLS["margin"])
    n_plain = claim(np.ones_like(land), CLS["plain"])

    # --- lake bodies: stable size-ordered IDs with R16-3 names -----------------------------
    llab, ln = ndimage.label(lakes_sealed, S8)
    la = np.bincount(llab.ravel(), minlength=ln + 1); la[0] = 0
    order = np.argsort(-la)[:np.count_nonzero(la)]
    lake_id = np.zeros((H, W), np.int16)
    lake_rows = []
    for k, li in enumerate(order, start=1):
        if la[li] == 0:
            break
        lake_id[llab == li] = k
        row = {"lake_id": k, "pixels": int(la[li])}
        if slug == "lp" and k <= len(LP_LAKE_NAMES):
            row["name"] = LP_LAKE_NAMES[k - 1]
        lake_rows.append(row)

    # --- invariant suite: the run refuses to publish if any of these fail ------------------
    inv = {}
    mnt_evidence = range_mnt | lone_mnt
    inv["I1_full_coverage"] = bool(not unclaimed.any())
    inv["I2_range_coverage"] = bool(int((cls == CLS["range"]).sum())
                                    == int((range_mnt & land).sum()))
    inv["I2_lone_coverage"] = bool(int((cls == CLS["lone"]).sum())
                                   == int((lone_mnt & land & ~range_mnt).sum()))
    healed = int((range_mnt & (rid == 0) & land).sum())
    inv["I3_healed_clip_px"] = healed
    inv["I3_healed_all_range_class"] = bool(
        np.all(cls[range_mnt & (rid == 0) & land] == CLS["range"]))
    hills_in_circles = hill & (rid > 0) & ~mnt_evidence & ~lakes_sealed & land & ~drain \
        & ~passes_auth
    inv["I4_hills_stay_hills"] = bool(
        np.all(cls[hills_in_circles] == CLS["hill"]))
    inv["I4_hills_in_circles_px"] = int(hills_in_circles.sum())
    water = (cls == CLS["ocean"]) | (cls == CLS["fjord"])
    inv["I5_zero_lake_sea_contact"] = bool(
        not (ndimage.binary_dilation(water, S8) & (cls == CLS["lake"])).any())
    inv["I6_fjord_px"] = int(fj.sum())
    inv["I6_fjord_all_open"] = bool(np.all(cls[fj] == CLS["fjord"]))
    inv["I7_gaps_off_ink"] = bool(
        not np.any(((cls == CLS["valley"]) | (cls == CLS["pass_corridor"]))
                   & mnt_evidence))
    inv["evidence_off_land_px"] = int((mnt_evidence & ~land0).sum())
    failures = [k for k, v in inv.items() if isinstance(v, bool) and not v]

    counts = {name: int((cls == code).sum()) for name, code in CLS.items()}
    report = {
        "producer": Path(__file__).name, "slug": slug, "date": str(date.today()),
        "authority": "R7 (whole stamps, circles=membership, hills stay hills, "
                     "separations=passes, enclosed gaps=valleys); R10 (ambiguous->lone); "
                     "R12 (lake seal); R13 (fjord override, provenance persisted); "
                     "R15-8 (authored passes); S6 plan B.1/B.2; audit F01/F02 repairs",
        "inputs": {"ranges_npz": str(RANGES / f"{slug}_ranges.npz"),
                   "resolved_fields": f"ChatGPT/physical_model/outputs/{GEN}/{slug}/"
                                      "resolved_fields.npz",
                   "overrides_applied": overrides_applied},
        "class_px": counts, "lake_bodies": lake_rows,
        "valleys": v_count, "pass_corridors": corridor_rows,
        "lake_sill_restored_px": int(sill.sum()),
        "invariants": inv, "invariant_failures": failures,
        "note_healed": f"{healed} range-member pixels outside every circle now carry range "
                       "treatment (audit F01 measured 69,340 on LP)",
    }
    print(json.dumps({k: report[k] for k in
                      ("class_px", "valleys", "lake_sill_restored_px", "invariants")},
                     indent=1))
    if failures:
        print("INVARIANT FAILURES:", failures, "— NOT writing outputs")
        raise SystemExit(2)

    np.savez_compressed(
        out / f"{slug}_partition.npz", cls=cls, valley_id=valley_id,
        corridor_id=corridor_id, lake_id=lake_id, land_final=land,
        _meta=np.array(json.dumps(report)))
    (out / f"{slug}_partition.json").write_text(json.dumps(report, indent=2),
                                               encoding="utf-8")
    print(f"PARTITION_OK {slug} -> {out}")


if __name__ == "__main__":
    main()
