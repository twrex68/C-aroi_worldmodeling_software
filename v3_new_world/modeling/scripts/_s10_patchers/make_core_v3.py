from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")


def patch(src, dst, reps):
    s = (D / src).read_text(encoding="utf-8")
    for a, b in reps:
        assert s.count(a) == 1, (src, s.count(a), a[:70])
        s = s.replace(a, b)
    (D / dst).write_text(s, encoding="utf-8")
    print("wrote", dst)


# ---------------- thermal core v3 = v2 + freeze/purpose/tag ----------------
patch("c1_l4_thermal_core_v2.py", "c1_l4_thermal_core_v3.py", [
    ('Run:  python c1_l4_thermal_core_v2.py\n"""',
     'v3 (R66-6, D08) = v2 + --freeze / --purpose / --tag, so the experiment\n'
     'chain reads its own psi through an _exp_ freeze. Defaults reproduce v2.\n\n'
     'Run:  python c1_l4_thermal_core_v3.py --tag base\n"""'),
    ('import json\nimport math\n', 'import argparse\nimport json\nimport math\n'),
    ('GEN = RF / "l4_thermal_core_20260922_v2"\n', ''),
    ('def main():\n    if GEN.exists():',
     'def main():\n    ap = argparse.ArgumentParser()\n'
     '    ap.add_argument("--tag", required=True)\n'
     '    ap.add_argument("--freeze", default=None)\n'
     '    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])\n'
     '    a = ap.parse_args()\n'
     '    FZ = Path(a.freeze) if a.freeze else None\n'
     '    GEN = RF / f"l4_thermal_core_20260922_v3_{a.tag}"\n'
     '    if GEN.exists():'),
    ('oc, oc_meta = CL.load("ocean_psi", purpose="solve",',
     'oc, oc_meta = CL.load("ocean_psi", purpose=a.purpose, freeze_path=FZ,'),
    ('w, w_meta = CL.load("winds", purpose="solve",',
     'w, w_meta = CL.load("winds", purpose=a.purpose, freeze_path=FZ,'),
    ('producer="c1_l4_thermal_core_v2.py"', 'producer="c1_l4_thermal_core_v3.py", tag=a.tag'),
    ('input_graph=CL.provenance()), indent=1)', 'input_graph=CL.provenance(FZ)), indent=1)'),
])

# ---------------- coupling v2 = v1 + --core / --freeze / --purpose ---------
patch("c1_l4_ocean_ebm_couple_v1.py", "c1_l4_ocean_ebm_couple_v2.py", [
    ('Run:  python c1_l4_ocean_ebm_couple_v1.py --b-sea 15 --tag bsea15\n"""',
     'v2 (R66-6, D08) = v1 + --core / --freeze / --purpose, so each experiment\n'
     'arm couples its OWN core and psi. Defaults reproduce v1.\n\n'
     'Run:  python c1_l4_ocean_ebm_couple_v2.py --b-sea 15 --tag X --core <npz> --freeze <json>\n"""'),
    ('    ap.add_argument("--d-mid", type=float, default=D_MID_TUNE)\n',
     '    ap.add_argument("--d-mid", type=float, default=D_MID_TUNE)\n'
     '    ap.add_argument("--core", default=str(CORE))\n'
     '    ap.add_argument("--freeze", default=None)\n'
     '    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])\n'),
    ('    GEN = RF / f"l4_ocean_ebm_couple_20260922_v1_{a.tag}"',
     '    FZ = Path(a.freeze) if a.freeze else None\n'
     '    CORE_P = Path(a.core)\n'
     '    GEN = RF / f"l4_ocean_ebm_couple_20260922_v2_{a.tag}"'),
    ('    core = np.load(CORE)\n', '    core = np.load(CORE_P)\n'),
    ('oc, oc_meta = CL.load("ocean_psi", purpose="solve", expect_keys=["land", "H_m"])',
     'oc, oc_meta = CL.load("ocean_psi", purpose=a.purpose, freeze_path=FZ,\n'
     '                          expect_keys=["land", "H_m"])'),
    ('producer="c1_l4_ocean_ebm_couple_v1.py"', 'producer="c1_l4_ocean_ebm_couple_v2.py", core=str(CORE_P)'),
    ('input_graph=CL.provenance()), indent=1, default=float)',
     'input_graph=CL.provenance(FZ)), indent=1, default=float)'),
    ('    if D_MID == D_MID_TUNE and reg > 1e-3:',
     '    if D_MID == D_MID_TUNE and CORE_P == CORE and reg > 1e-3:'),
])
