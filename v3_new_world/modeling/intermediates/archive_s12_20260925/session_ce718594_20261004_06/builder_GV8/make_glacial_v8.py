"""builder_GV8 patcher: l3_glacial_v7.py -> l3_glacial_v8.py (R136-2 receiving-level datum mode, Finding B fix).

Asserted-unique str.replace edits only (patcher discipline). Verifies the installed v7's sha256 before patching,
then verifies every anchor string occurs EXACTLY ONCE in the source before replacing it, so a future v7 edit that
shifts this code would fail loudly here rather than silently patch the wrong place.

Run: python make_glacial_v8.py
Writes: l3_glacial_v8.py (sibling of this script) and prints the before/after sha256.
"""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts\l3_glacial_v7.py")
DST = HERE / "l3_glacial_v8.py"
EXPECT_SHA256 = "de8cd11c1315cb6d2907058aad660be202696ec4d518858eccc1f5cc0d521584"


def unique_replace(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise AssertionError(f"anchor {label!r} occurs {n} times (expected exactly 1)")
    return text.replace(old, new, 1)


def main():
    src_bytes = SRC.read_bytes()
    got = hashlib.sha256(src_bytes).hexdigest()
    if got != EXPECT_SHA256:
        raise AssertionError(f"l3_glacial_v7.py sha256 changed: got {got}, expected {EXPECT_SHA256} -- STOP, re-read before patching")
    # the installed source is CRLF; normalize to LF for anchor matching (sha256 above is checked on the RAW bytes,
    # so this normalization cannot hide an unexpected source change) -- v8 is written out LF-only, a new file.
    text = src_bytes.decode("utf-8").replace("\r\n", "\n")

    # ---- edit 1: docstring header -- prepend the v8 description above v7's own (newest-on-top convention) ----
    anchor1 = (
        '"""\n'
        'l3_glacial_v7.py (2026-10-04, builder_G7; S13 plan r2 Sec4.1c -- the ONE fix round on v6\'s three gaps) -- v5 + one\n'
    )
    v8_header = (
        '"""\n'
        'l3_glacial_v8.py (2026-10-05, builder_GV8; R136-2 datum fix, builder_RET Finding B) -- v7 + one opt-in per-feature\n'
        'control field: a feature with "datum": "receiving" and a numeric "receiving_level_m" now targets its floor\n'
        'ABSOLUTE: ftarget = receiving_level_m - floor_depth_m_below_local_upland (the SAME scalar depth v7 always read;\n'
        'only the datum it is read FROM changes -- constant per feature, as v7\'s own scalar already was), instead of\n'
        'v7\'s local_upland_D (a 30 km gaussian on zD) - fdepth. R136-2 (the author, 2026-10-05): "a feature meets its\n'
        'receiving water AT that water\'s level at the junction" -- sea 0.0 m, a lake\'s sampled surface for lake-draining,\n'
        'a channel\'s local stepped level for channel-bank. v7\'s smoothed-upland datum is equivalent near low-relief sea\n'
        'coasts but puts a lake-draining target ABOVE ground in a mountain-ringed basin (LP_trunk_771: the author\'s own\n'
        '84.5 m lake level minus its 119.7 m design depth = -35.2 m, never approached by v7 -- builder_RET\'s Finding B).\n'
        'Every other v7 mechanism is UNCHANGED: the relief cap (control_rcap x relief10 -- engine physics, builder_RET\'s\n'
        'Finding A, NOT touched or weakened here), the pointwise-min combine with the native trunk, the per-feature\n'
        'monotone running minimum, width stations, the elementwise z=min(...) combine. A feature with no "datum" key\n'
        '(or "datum": "design") reads EXACTLY as v7 did -- per-station depth (backgrading along the reach) stays OUT\n'
        'OF SCOPE, matching v7\'s existing one-scalar-per-feature contract (R136-2\'s 5 m per 8-15 km backgrade is not\n'
        'implemented here; flagged for the author/integrator, not invented). Per-feature receiving-datum use is\n'
        'recorded in control_carve_report.json\'s new, ADDITIVE "datum_summary" key, present only when at least one\n'
        'feature in the run actually used "datum": "receiving" -- every other key of the schema v2 report is produced\n'
        'by code paths byte-identical to v7\'s. NULL PATHS (both proven bit-exact on a real window, not assumed):\n'
        '(1) --control given, no feature has a "datum" field -- byte-identical z/touched arrays AND byte-identical\n'
        'report.json/control_carve_report.json to v7 (datum_summary never added, because it is never populated);\n'
        '(2) no --control at all -- v7/v5 bit-exact (this patch touches nothing outside the `if a.control:` block).\n'
        'Divides are still not handled here (Stage C\'s z_target matter, per the plan).\n'
        'l3_glacial_v7.py (2026-10-04, builder_G7; S13 plan r2 Sec4.1c -- the ONE fix round on v6\'s three gaps) -- v5 + one\n'
    )
    text = unique_replace(text, anchor1, v8_header, "docstring header")

    # ---- edit 2: datum_summary accumulator, initialized empty so an unused-datum run adds no new report key ----
    anchor2 = (
        '        feats_seen = []\n'
        '        feat_reports = {}\n'
        '        for feat in cdesign["features"]:\n'
    )
    new2 = (
        '        feats_seen = []\n'
        '        feat_reports = {}\n'
        '        datum_summary = {}   # v8: only ever populated for datum=\'receiving\' features -- stays {} (and is\n'
        '                             # therefore omitted below) on every v7-equivalent run, for report byte-exactness\n'
        '        for feat in cdesign["features"]:\n'
    )
    text = unique_replace(text, anchor2, new2, "datum_summary init")

    # ---- edit 3: the datum-aware floor target (the actual Finding B fix) ----
    anchor3 = (
        '            upl_here = local_upland_D[iy_, ix_]\n'
        '            zD_here = zD[iy_, ix_]\n'
        '            ftarget_raw = upl_here - fdepth\n'
        '            deep_raw = np.maximum(zD_here - ftarget_raw, 0.0)                     # only ever lowers (per dense point)\n'
    )
    new3 = (
        '            upl_here = local_upland_D[iy_, ix_]\n'
        '            zD_here = zD[iy_, ix_]\n'
        '            datum_mode = feat.get("datum", "design")                     # v8: [PROPOSED] per-feature receiving-level datum (R136-2)\n'
        '            if datum_mode == "receiving":\n'
        '                if "receiving_level_m" not in feat:\n'
        '                    raise SystemExit(f"REFUSED: feature {fid!r} has datum=\'receiving\' but no receiving_level_m")\n'
        '                receiving_level_m = float(feat["receiving_level_m"])\n'
        '                ftarget_raw = np.full(n_dense, receiving_level_m - fdepth, np.float64)   # v8: ABSOLUTE target, constant per feature\n'
        '                datum_summary[fid] = dict(mode="receiving", receiving_level_m=receiving_level_m, design_floor_depth_m=fdepth,\n'
        '                                           ftarget_m=round(float(receiving_level_m - fdepth), 1))\n'
        '            elif datum_mode == "design":\n'
        '                receiving_level_m = None\n'
        '                ftarget_raw = upl_here - fdepth                          # v7 behaviour, byte-for-byte unchanged (per dense point, local upland)\n'
        '            else:\n'
        '                raise SystemExit(f"REFUSED: feature {fid!r} has unknown datum={datum_mode!r} (only \'design\'/\'receiving\' are built)")\n'
        '            deep_raw = np.maximum(zD_here - ftarget_raw, 0.0)                     # only ever lowers (per dense point)\n'
    )
    text = unique_replace(text, anchor3, new3, "datum-aware ftarget_raw")

    # ---- edit 4: expose datum_summary in the report, but ONLY when non-empty (keeps the null-path JSON identical) ----
    anchor4 = (
        '            relief_cap_bind_px_approx=int(cap_bind_px_approx.sum()),\n'
        '            by_feature=feat_reports,\n'
        '        )\n'
    )
    new4 = (
        '            relief_cap_bind_px_approx=int(cap_bind_px_approx.sum()),\n'
        '            by_feature=feat_reports,\n'
        '        )\n'
        '        if datum_summary:          # v8: additive-only -- omitted entirely when no feature used receiving datum\n'
        '            v7ctrl["datum_summary"] = datum_summary\n'
    )
    text = unique_replace(text, anchor4, new4, "datum_summary exposure")

    DST.write_text(text, encoding="utf-8", newline="\n")
    out_sha = hashlib.sha256(DST.read_bytes()).hexdigest()
    print("v7 sha256:", got)
    print("v8 sha256:", out_sha)
    print("v8 written to:", DST)


if __name__ == "__main__":
    main()
