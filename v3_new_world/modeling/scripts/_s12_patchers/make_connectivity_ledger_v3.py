"""make_connectivity_ledger_v3.py -- patcher (Agent N2, 2026-10-01): c1_connectivity_ledger_v2.py -> v3.

    python make_connectivity_ledger_v3.py [--check] [--src <scripts dir>] [--out <dir>]

v3 = v2 plus:
  * --fjord-mouth <fjord_mouth gen> (repeatable; R116-4): the mouth records go to ledger.fjord_mouths and to
    bathymetry_interface.fjord_mouth_sills (the geometry the bathymetry stage's sill contract needs: id, width, centreline
    lat/lon, the threshold crest and cells with their former land heights, the fjord / sea points, the length, the
    bearing), and "lp_fjord_mouth_sills" joins protected_contracts -- all only when a mouth generation is given;
  * a STRICT connectivity per fjord record, connected_to_main_ocean_4conn (the fjord's 4-connected water component holds
    the sheet's largest 4-connected ocean component), and the gate fjords_connected_main_ocean.
NULL PATH (no --fjord-mouth): ledger.json equals v2's except `producer` and the ADDITIVE keys
(fjords.*.connected_to_main_ocean_4conn, gates.fjords_connected_main_ocean). Anchors asserted; the source sha256 must equal
the installed v2's.
"""
import argparse
import hashlib
from pathlib import Path

SRC_NAME = "c1_connectivity_ledger_v2.py"
SRC_SHA = "abc5527d39492e79c440119912318467ebe8d1542aa462cb83520f063db07a74"
OUT_NAME = "c1_connectivity_ledger_v3.py"
SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")

PATCHES = [
    ('#!/usr/bin/env python3\n"""c1_connectivity_ledger_v2.py -- the CONNECTIVITY LEDGER v2',
     '#!/usr/bin/env python3\n"""c1_connectivity_ledger_v3.py -- v2 + the R116-4 fjord mouths (--fjord-mouth: ledger.fjord_mouths and\n'
     'bathymetry_interface.fjord_mouth_sills, the sill-contract geometry) + a strict per-fjord connectivity\n'
     '(connected_to_main_ocean_4conn; gate fjords_connected_main_ocean). Null path (no --fjord-mouth): v2\'s ledger plus the\n'
     'additive strict keys (Agent N2, 2026-10-01).\n\n'
     'c1_connectivity_ledger_v2.py -- the CONNECTIVITY LEDGER v2'),
    ('    ap.add_argument("--clip-coast", action="append", default=[])\n',
     '    ap.add_argument("--clip-coast", action="append", default=[])\n'
     '    ap.add_argument("--fjord-mouth", action="append", default=[], help="fjord_mouth generation(s) (R116-4)")\n'),
    ('            oc = (s.cls == 0) & ~s.land\n            recs = []\n',
     '            oc = (s.cls == 0) & ~s.land\n'
     '            ol_, _ = ndimage.label(oc, S4)\n'
     '            osz_ = np.bincount(ol_.ravel())\n'
     '            osz_[0] = 0\n'
     '            main_oc = ol_ == int(np.argmax(osz_))\n'
     '            del ol_\n'
     '            wl4, _ = ndimage.label(np.isin(s.cls, (0, 1)) & ~s.land, S4)    # the strict test: 4-connected water\n'
     '            main_w = int(wl4[main_oc][0]) if main_oc.any() else -1\n'
     '            recs = []\n'),
    ('                                 mouth_cells=int(mouth.sum()),\n',
     '                                 mouth_cells=int(mouth.sum()),\n'
     '                                 connected_to_main_ocean_4conn=bool(main_w in set(np.unique(wl4[m]).tolist())),\n'),
    ('    led = dict(producer=Path(__file__).name, date=str(date.today()), manifest=Path(a.manifest).name, stitch65=s65.name,\n',
     '    mouths = []\n'
     '    for mdir in a.fjord_mouth:\n'
     '        r = json.loads((Path(mdir) / "report.json").read_text(encoding="utf-8"))\n'
     '        for m_ in r["mouths"]:\n'
     '            th = m_["threshold"]\n'
     '            mouths.append(dict(generation=Path(mdir).name, slug=r["slug"], id=m_["id"], authority="R116-4 (ADQ-181 a)",\n'
     '                               width_km=m_["width_km"], width_status=m_.get("width_status"),\n'
     '                               fjord_body_km2=m_["fjord_body_km2"], length_through_land_km=m_["length_through_land_km"],\n'
     '                               bearing_fjord_to_sea_deg=m_["bearing_fjord_to_sea_deg"], centreline_latlon=m_["centreline_latlon"],\n'
     '                               threshold=dict(crest_latlon=th["crest_latlon"], crest_former_land_m=th["crest_former_land_m"],\n'
     '                                              realized_width_km=th["realized_width_km"],\n'
     '                                              cells=[dict(lat=c["lat"], lon=c["lon"], former_land_m=c["former_land_m"]) for c in th["cells"]]),\n'
     '                               fjord_point=m_["fjord_point"], sea_point=m_["sea_point"], channel_cells=m_["channel_cells"],\n'
     '                               sill_contract_note=m_["sill_contract_note"]))\n'
     '    led = dict(producer=Path(__file__).name, date=str(date.today()), manifest=Path(a.manifest).name, stitch65=s65.name,\n'),
    ('                 fjords_connected=all(r["connected_to_ocean"] for v in fjords.values() for r in v))\n',
     '                 fjords_connected=all(r["connected_to_ocean"] for v in fjords.values() for r in v),\n'
     '                 fjords_connected_main_ocean=all(r["connected_to_main_ocean_4conn"] for v in fjords.values() for r in v))\n'
     '    if mouths:\n'
     '        led["fjord_mouths"] = mouths\n'
     '        led["bathymetry_interface"]["fjord_mouth_sills"] = dict(\n'
     '            rule="R116-4: the bathymetry stage gives each mouth a submerged sill (Worker B1 designs the contract); the "\n'
     '                 "threshold cells mark the former land sill crest across the channel; the channel is fjord water at 0 m "\n'
     '                 "in the base stitch (no bed)", mouths=[m_["id"] for m_ in mouths])\n'
     '        led["bathymetry_interface"]["protected_contracts"] = led["bathymetry_interface"]["protected_contracts"] + ["lp_fjord_mouth_sills"]\n'),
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
