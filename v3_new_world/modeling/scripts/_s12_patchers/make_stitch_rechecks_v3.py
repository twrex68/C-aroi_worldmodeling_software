"""make_stitch_rechecks_v3.py -- patcher (Agent N2, 2026-10-01): c1_stitch_rechecks_v2.py -> v3.

    python make_stitch_rechecks_v3.py [--check] [--src <scripts dir>] [--out <dir>]

v3 = v2 plus the R116-4 fjord mouths on the MASTER: for every ledger fjord_mouths record (c1_connectivity_ledger_v3
--fjord-mouth), the master window spanning its fjord point and sea point (+64 px) is labelled (f_ocean >= 0.5,
4-connected); the mouth is OPEN ON THE MASTER when both points carry the same label (None when the window is not fully
covered: a partial index). With --require-fjords-connected the hydrology gate also requires the ledger gates
fjords_connected and fjords_connected_main_ocean and every mouth open on the master.
NULL PATH (no --require-fjords-connected, a ledger without fjord_mouths): integrity_report.json equals v2's except
`producer`. Anchors asserted; the source sha256 must equal the installed v2's.
"""
import argparse
import hashlib
from pathlib import Path

SRC_NAME = "c1_stitch_rechecks_v2.py"
SRC_SHA = "c779217512eb4f252715ce1ac12993616e5112001a33fdf39e49aba01a64b384"
OUT_NAME = "c1_stitch_rechecks_v3.py"
SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")

PATCHES = [
    ('#!/usr/bin/env python3\n"""c1_stitch_rechecks_v2.py -- the Stage I base-stitch RECHECKS',
     '#!/usr/bin/env python3\n"""c1_stitch_rechecks_v3.py -- v2 + the R116-4 fjord mouths checked on the master (fjord point and sea point\n'
     'in one 4-connected f_ocean >= 0.5 component); --require-fjords-connected puts them and the ledger\'s fjord gates into the\n'
     'hydrology gate. Null path (no flag, no mouths in the ledger): v2\'s report (Agent N2, 2026-10-01).\n\n'
     'c1_stitch_rechecks_v2.py -- the Stage I base-stitch RECHECKS'),
    ('    ap.add_argument("--proof", action="append", default=[], help="proof / replay report JSONs to cite (tile independence)")\n',
     '    ap.add_argument("--proof", action="append", default=[], help="proof / replay report JSONs to cite (tile independence)")\n'
     '    ap.add_argument("--require-fjords-connected", action="store_true", help="R116-4: the hydrology gate requires the fjords open")\n'),
    ('    G["hydrology_passages"] = dict(pass_=_all(bool(led["gates"]["lakes_one_level"] and led["gates"]["lakes_no_sea_contact"]), bay_ok,\n'
     '                                              None if minith_gap_km is None else bool(minith_gap_km > 0)),\n',
     '    # R116-4: each fjord mouth open on the master (fjord point and sea point in one 4-connected f_ocean >= 0.5 component)\n'
     '    fm_master = {}\n'
     '    for m_ in led.get("fjord_mouths", []):\n'
     '        fp_, sp_ = m_.get("fjord_point"), m_.get("sea_point")\n'
     '        if not fp_ or not sp_:\n'
     '            fm_master[m_["id"]] = None\n'
     '            continue\n'
     '        yF, xF = gidx("master", fp_["lat"], fp_["lon"])\n'
     '        yS, xS = gidx("master", sp_["lat"], sp_["lon"])\n'
     '        y0_, y1_ = max(0, min(yF, yS) - 64), min(gm["H"], max(yF, yS) + 65)\n'
     '        x0_, x1_ = min(xF, xS) - 64, max(xF, xS) + 65\n'
     '        wm_ = master_window(a.master, y0_, y1_, x0_, x1_, ["f_ocean"])\n'
     '        if wm_["f_ocean"] is None or not wm_["_full"]:\n'
     '            fm_master[m_["id"]] = None\n'
     '            continue\n'
     '        lab_, _ = ndimage.label(wm_["f_ocean"] >= 0.5, ndimage.generate_binary_structure(2, 1))\n'
     '        lf_, ls_ = int(lab_[yF - y0_, xF - x0_]), int(lab_[yS - y0_, xS - x0_])\n'
     '        fm_master[m_["id"]] = bool(lf_ > 0 and lf_ == ls_)\n'
     '    fj_conds = []\n'
     '    if a.require_fjords_connected:\n'
     '        fj_conds = [bool(led["gates"].get("fjords_connected")), bool(led["gates"].get("fjords_connected_main_ocean")),\n'
     '                    bool(fm_master)] + list(fm_master.values())\n'
     '    G["hydrology_passages"] = dict(pass_=_all(bool(led["gates"]["lakes_one_level"] and led["gates"]["lakes_no_sea_contact"]), bay_ok,\n'
     '                                              None if minith_gap_km is None else bool(minith_gap_km > 0), *fj_conds),\n'),
    ('                                   titha_bay_open_on_master=bay_ok)\n',
     '                                   titha_bay_open_on_master=bay_ok)\n'
     '    if fm_master or a.require_fjords_connected:\n'
     '        G["hydrology_passages"]["fjord_mouths_open_on_master"] = fm_master\n'
     '        G["hydrology_passages"]["fjords_required_connected"] = bool(a.require_fjords_connected)\n'),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--src", default=str(SCRIPTS))
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "producers"))
    a = ap.parse_args()
    src = Path(a.src) / SRC_NAME
    raw = src.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if sha != SRC_SHA:
        raise SystemExit(f"REFUSED: {src} sha256 {sha} != the installed v2 {SRC_SHA}")
    s = raw.decode("utf-8")
    for i, (old, new) in enumerate(PATCHES):
        n = s.count(old)
        print(f"anchor {i}: {n} occurrence(s)")
        if n != 1:
            raise SystemExit(f"REFUSED: anchor {i} occurs {n} times (must be exactly once)")
        s = s.replace(old, new)
    if a.check:
        print("CHECK_OK (nothing written)")
        return
    out = Path(a.out) / OUT_NAME
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.write_bytes(s.encode("utf-8"))
    print(f"WROTE {out} sha256 {hashlib.sha256(s.encode('utf-8')).hexdigest()}")


if __name__ == "__main__":
    main()
