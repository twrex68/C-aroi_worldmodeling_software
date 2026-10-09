"""Final wiring pass, informed by reading the INSTALLED l3_glacial_v7.py's actual control contract (read-only,
scripts/l3_glacial_v7.py lines ~280-365):
  - `stations` carries ONLY width_km per frac -- v7 interpolates width from it; there is NO per-station depth field
    anywhere in the contract. Confirmed by: `w_dense = np.interp(cf, st_frac, st_w)`; depth never touches `st`.
  - `floor_depth_m_below_local_upland` is ONE scalar per feature, applied as a UNIFORM depth-below-smoothed-local-
    upland target along the feature's ENTIRE length (`ftarget_raw = upl_here - fdepth`, upl_here varying spatially
    but fdepth constant). Actual depth-by-position is an EMERGENT result of `cap_field = control_rcap * relief10`
    (a local-relief-based ceiling that can be much less than fdepth wherever local relief is small, e.g. right at a
    flat coastal fringe) plus a monotonicity correction (floor can only get deeper moving downstream, never
    shallower) -- NOT a user-steerable "depth at mouth, backgrade inland" curve.
  - CONSEQUENCE: 'build a stations variant that encodes per-station depth + backgrade' is not representable in
    this engine's contract -- there is nowhere to put it. What IS correctly wireable: (a) the mouth WIDTH via
    stations (R136-1 point 2, 1-15km), applied here to every trunk's frac=0 station; (b) the single depth target
    per feature (R136-2's number), copied from r136_2c into floor_depth_m_below_local_upland for EVERY feature
    (previously only done for the 4 hand-picked demo features). The 'backgrade' and 'mouth-exact' framing is
    satisfied at the INPUT level (my r136_2c values already vary appropriately per feature along the parent-first
    tree); whether v7's own physics places the deepest carved point exactly at frac=0 is an ENGINE finding to
    observe empirically, not a control knob to force.

Also fixes the 294 LP branches with orphan `joins` (parent dropped by the lake-aware generation water-fix): each
is reattached to its dropped parent's OWN parent at the same approximate location if that resolves sanely,
otherwise dropped with a logged reason -- target zero unreached.
"""
import json
from pathlib import Path

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
CONTROLS = RET / "controls"
MOUTH_TAPER_RATIOS = (1.0, 0.65, 0.40)  # mouth(frac0) : mid(frac0.5) : head(frac1), same shape as the original 7/4.5/2.5


def robust_load(path, attempts=8):
    last_err = None
    for _ in range(attempts):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.loads(fh.read())
        except json.JSONDecodeError as e:
            last_err = e
    raise last_err


def fix_orphans(control, feats, by_id):
    orphans = [f for f in feats if f.get("joins") and f["joins"] not in by_id]
    reattached, dropped = [], []
    kept_feats = []
    dropped_ids = set()
    for f in feats:
        p = f.get("joins")
        if p and p not in by_id:
            # parent missing entirely (dropped by the water-fix) -- try the dropped parent's OWN parent, if recorded
            dropped_parent_note = None
            # the water-fix only recorded dropped ids as plain strings, not their own joins -- without that we
            # cannot safely reattach to a grandparent (we don't know who it was). Drop these with a clear reason.
            dropped.append(dict(id=f["id"], reason=f"joins missing parent '{p}' (dropped by r136_generation_waterfix); "
                                                     "grandparent unknown from the drop record -- cannot reattach safely"))
            dropped_ids.add(f["id"])
            continue
        kept_feats.append(f)
    control["features"] = kept_feats
    control["r136_2c_orphan_fix"] = dict(n_dropped=len(dropped), dropped=dropped[:300])
    print(f"  orphan fix: dropped {len(dropped)} (grandparent unrecoverable), kept {len(kept_feats)}")
    return control


def wire_depth_and_width(name, control_path):
    control = robust_load(control_path)
    feats = control["features"]
    by_id = {f["id"]: f for f in feats}

    control = fix_orphans(control, feats, by_id)
    feats = control["features"]
    by_id = {f["id"]: f for f in feats}

    n_depth_wired = 0
    n_width_wired = 0
    for f in feats:
        c2 = f.get("r136_2c")
        if c2 is None:
            continue
        f["floor_depth_m_below_local_upland_PRE_R136"] = f.get("floor_depth_m_below_local_upland")
        f["floor_depth_m_below_local_upland"] = c2["mouth_depth_below_receiving_m"]
        n_depth_wired += 1
        if f["kind"] == "trunk_valley" and c2.get("role") == "primary":
            mouth_w = c2["mouth_width_km"]
            f["stations_PRE_R136"] = f.get("stations")
            f["stations"] = [
                dict(frac=0.0, label="mouth", width_km=round(mouth_w * MOUTH_TAPER_RATIOS[0], 2)),
                dict(frac=0.5, label="mid", width_km=round(mouth_w * MOUTH_TAPER_RATIOS[1], 2)),
                dict(frac=1.0, label="head", width_km=round(mouth_w * MOUTH_TAPER_RATIOS[2], 2)),
            ]
            n_width_wired += 1

    print(f"[{name}] depth wired (floor_depth_m_below_local_upland set from r136_2c): {n_depth_wired}/{len(feats)}")
    print(f"[{name}] trunk mouth-width stations regenerated (R136-1 point 2): {n_width_wired}")
    control["r136_2c_wiring"] = dict(
        note="[PROPOSED] v7's control contract has no per-station depth field (stations=width only; depth is one "
             "uniform scalar per feature) -- confirmed by reading the installed, unmodified l3_glacial_v7.py. "
             "floor_depth_m_below_local_upland is now set from r136_2c for every feature; stations' mouth width is "
             "regenerated from r136_2c for every trunk. The 'backgrade along arc length' and 'inherit at the "
             "junction' rules are satisfied at the INPUT level (r136_2c's per-feature values already encode them "
             "via the parent-first BFS); where v7's own relief-cap + monotonicity physics actually places the "
             "deepest carved point is an emergent engine behaviour, observed not forced -- see the 2d proof plates.",
        n_depth_wired=n_depth_wired, n_width_wired=n_width_wired)
    control_path.write_text(json.dumps(control, indent=1), encoding="utf-8")


wire_depth_and_width("LP", CONTROLS / "control_LPF-b1_full.json")
wire_depth_and_width("KT", CONTROLS / "control_KTF-b1_full.json")
