"""builder patcher: l3_glacial_v9.py -> l3_glacial_v10.py (R146-3 ordered fix).

v9's --control npz contract keys dense centreline arrays by KIND ONLY ("trunk_centre_y"/"trib_centre_y" etc,
l3_glacial_v9.py lines ~378-381). This is silently unsafe the moment a control json lists more than one feature
of the same kind sharing one npz: every same-kind feature reads the SAME arrays -- the per-feature loop still
runs once per feature (each gets its own floor/report), but every trunk_valley in a multi-trunk control would be
carved along the FIRST trunk's centreline. The 9,406-run-strong per-feature harness never hit this because every
single run's control json had exactly one feature in it; it IS the barrier to running the whole control in one
invocation (R146-3's 100x architecture win: each run was paying the full native-pipeline fixed cost, ~fixed
regardless of control size).

v10 adds a per-FEATURE (fid-prefixed) npz key convention: "{id}__centre_y" / "{id}__centre_x" /
"{id}__centre_frac". A pair written this way is immune to the collision regardless of how many same-kind
features share the npz. OLD-STYLE pairs (single feature, old "{prefix}_centre_y" keys, i.e. every one of the
9,406 completed per-feature runs' own saved npz) still work UNCHANGED -- v10 falls back to the old per-kind key
only when the fid-keyed one is absent, and only when it is SAFE (at most one feature of that kind in the
control); otherwise it REFUSES rather than silently colliding (the exact failure mode this patch exists to
close). This is a strict superset of v9's contract: nothing about the design/receiving datum logic, the
width/depth interpolation, the sculpt-domain admission, the monotonicity pass, the U-trough profiler, or the
report schema is touched.

Asserted-unique str.replace edits only, same patcher discipline as make_glacial_v9.py (_s12_patchers/). Verifies
l3_glacial_v9.py's own installed sha256 before patching. Writes l3_glacial_v10.py to THIS workspace, not to
scripts/ -- promotion is the integrator's call.
"""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts\l3_glacial_v9.py")
DST = HERE / "l3_glacial_v10.py"
EXPECT_SHA256 = "384ffd33c19d6e98eb25af296a0e474ead7c93ea13a8bbe5a3fd3daa46720250"


def unique_replace(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise AssertionError(f"anchor {label!r} occurs {n} times (expected exactly 1)")
    return text.replace(old, new, 1)


def main():
    src_bytes = SRC.read_bytes()
    got = hashlib.sha256(src_bytes).hexdigest()
    if got != EXPECT_SHA256:
        raise AssertionError(f"l3_glacial_v9.py sha256 changed: got {got}, expected {EXPECT_SHA256} -- STOP, re-read before patching")
    text = src_bytes.decode("utf-8")

    # ---- edit 1: docstring header (prepended, same convention as v9's own patcher) ----
    v10_header = (
        'l3_glacial_v10.py (2026-10-09, builder cearoi-builder-sonnet5; R146-3 ordered fix) -- v9 + ONE change,\n'
        'the per-feature npz key contract. v9 keys a control pair\'s dense centreline arrays by KIND ONLY\n'
        '("trunk_centre_y"/"trunk_centre_x"/"trunk_centre_frac", or "trib_*"), so a control json listing more than\n'
        'one feature of the same kind sharing one npz silently gives EVERY same-kind feature the SAME centreline\n'
        '(latent since v5; never hit because every one of the 9,406 per-feature KT re-carve runs used a\n'
        'single-feature control). v10: each feature\'s dense arrays may instead be stored under FID-PREFIXED keys,\n'
        '"{id}__centre_y" / "{id}__centre_x" / "{id}__centre_frac" -- read in preference to the per-kind keys when\n'
        'present. The per-kind keys remain the FALLBACK, used exactly as v9 used them, but ONLY when safe (at most\n'
        'one feature of that kind in the whole control); if the fid-keyed arrays are absent AND more than one\n'
        'feature of that kind shares the control, v10 REFUSES (SystemExit) rather than silently colliding -- the\n'
        'exact v9 failure mode this patch exists to close, named explicitly in the error.\n'
        'NULL PROOFS (see null_proof_v10.py, run against this file): (i) an OLD-STYLE single-feature pair (the\n'
        'exact npz/json shape every one of the 9,406 completed per-feature runs used) produces byte-identical\n'
        'z/touched arrays AND an identical control_carve_report.json to the installed, unmodified v9, for the same\n'
        'inputs; (ii) a NEW-STYLE (fid-keyed) control with exactly ONE feature produces byte-identical output to\n'
        'the SAME feature run old-style. Nothing else -- datum logic, width/depth interpolation, sculpt-domain\n'
        'admission, the monotonicity pass, the U-trough profiler, the report schema -- is touched; v10\'s report\n'
        'schema string is UNCHANGED from v9\'s ("cearoi_s13_control_carve_report_v3"), since nothing in the report\n'
        'shape changed, only how the dense arrays are found.\n'
        'l3_glacial_v9.py (2026-10-06, builder_GV8; the coordinator\'s completion round on v8 -- flags 1/2/3 from the v8\n'
    )
    anchor1 = '"""\nl3_glacial_v9.py (2026-10-06, builder_GV8; the coordinator\'s completion round on v8 -- flags 1/2/3 from the v8\n'
    v10_header = '"""\n' + v10_header
    text = unique_replace(text, anchor1, v10_header, "docstring header")

    # ---- edit 2: precompute per-kind feature counts once, before the per-feature loop (cheap: O(n) once,
    # instead of an O(n) scan inside the fallback branch for every feature that needs it) ----
    anchor2 = (
        '        ctrl_extra_domain = np.zeros((H, W), bool)   # v9 item 2: additive-only control-domain admission, per receiving-datum feature\n'
        '        for feat in cdesign["features"]:\n'
    )
    new2 = (
        '        ctrl_extra_domain = np.zeros((H, W), bool)   # v9 item 2: additive-only control-domain admission, per receiving-datum feature\n'
        '        from collections import Counter as _Counter_v10   # v10: per-kind feature counts for the npz-key fallback safety check\n'
        '        _kind_counts_v10 = _Counter_v10(f_.get("kind") for f_ in cdesign["features"])\n'
        '        for feat in cdesign["features"]:\n'
    )
    text = unique_replace(text, anchor2, new2, "per-kind count precompute")

    # ---- edit 3: the npz key read itself -- fid-prefixed first, old per-kind key as a guarded fallback ----
    anchor3 = (
        '            fid = feat["id"]; prefix = KIND_TO_NPZ_PREFIX[kind]\n'
        '            cy = np.asarray(cdz[f"{prefix}_centre_y"], np.float64) - y0w\n'
        '            cx = np.asarray(cdz[f"{prefix}_centre_x"], np.float64) - x0w\n'
        '            cf = np.asarray(cdz[f"{prefix}_centre_frac"], np.float64)\n'
    )
    new3 = (
        '            fid = feat["id"]; prefix = KIND_TO_NPZ_PREFIX[kind]\n'
        '            _k_y, _k_x, _k_f = f"{fid}__centre_y", f"{fid}__centre_x", f"{fid}__centre_frac"   # v10: fid-prefixed keys\n'
        '            if _k_y in cdz.files:\n'
        '                cy = np.asarray(cdz[_k_y], np.float64) - y0w\n'
        '                cx = np.asarray(cdz[_k_x], np.float64) - x0w\n'
        '                cf = np.asarray(cdz[_k_f], np.float64)\n'
        '            else:\n'
        '                if _kind_counts_v10.get(kind, 0) > 1:\n'
        '                    raise SystemExit(f"REFUSED: feature {fid!r} (kind={kind!r}) has no fid-prefixed npz keys "\n'
        '                                     f"({_k_y!r}) and {_kind_counts_v10[kind]} features of this control share "\n'
        '                                     f"kind {kind!r} -- the old per-KIND npz keys (\'{prefix}_centre_y\') would "\n'
        '                                     f"silently give every one of them the SAME centreline (the v9 latent bug "\n'
        '                                     f"v10 exists to close). Write this control\'s npz with write_pair v3 "\n'
        '                                     f"(fid-prefixed keys) instead of the single-feature prefix-keyed form.")\n'
        '                cy = np.asarray(cdz[f"{prefix}_centre_y"], np.float64) - y0w   # v9 fallback: safe, <=1 feature of this kind\n'
        '                cx = np.asarray(cdz[f"{prefix}_centre_x"], np.float64) - x0w\n'
        '                cf = np.asarray(cdz[f"{prefix}_centre_frac"], np.float64)\n'
    )
    text = unique_replace(text, anchor3, new3, "fid-prefixed npz key read with guarded fallback")

    DST.write_text(text, encoding="utf-8", newline="\n")
    out_sha = hashlib.sha256(DST.read_bytes()).hexdigest()
    print("v9 sha256:", got)
    print("v10 sha256:", out_sha)
    print("v10 written to:", DST)


if __name__ == "__main__":
    main()
