"""agent_E scratch: unit tests of v25's region_kinds_setup outside the model run.
1. LP (v6 field, full sheet): the table mapping == the derived (file-order) mapping; defaults -> no non-default cell.
2. ET (v5 field, a window over ET-3): the province-kind blend (ET-RC11/18/29/36 'raised plateau' inside the 'raised ridge
   and hill' region) with a non-default ridge-and-hill setting; the signature and the reach mask."""
import json
import sys
import types
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MOD = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling")
sys.path.insert(0, str(MOD / "scripts"))
sys.path.insert(0, str(HERE / "v25"))
import l3_mountain_lem_v25 as D  # noqa: E402

RF = MOD / "intermediates" / "rf1"
BIND = RF / "rough_region_bindings_20260926_v2" / "rough_region_bindings_all_v2.json"
T_my = {1: 35.0, 2: 25.0, 3: 12.0, 4: 25.0}


def run(slug, fld, win, kind_set, table_override=None):
    F = np.load(RF / fld / f"{slug}_uplift_field.npz")
    tab = json.loads((RF / fld / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
    if table_override is not None:
        tab = table_override(tab)
    y0, x0, h, w = win
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    ug = F["upl_group"][sw]; ut = F["upl_type"][sw]
    UM = ut > 0
    a = types.SimpleNamespace(region_kinds=str(BIND), region_kind_set=kind_set)
    return D.region_kinds_setup(a, slug, tab, ug, ut, UM, T_my, 60.0, 2.0, y0, x0), ug, ut


# 1. LP: table mapping vs derived mapping, defaults
(q0, T, RC, nd, aff, sig, rep), ug, ut = run("lp", "uplift_field_20260926_v6_lp", (0, 0, 7572, 8192), "")
print("LP table mapping:", [(r["region"], r["group"], r["kind"], r["px"]) for r in rep["regions"]], "non-default", rep["px_non_default"], "sig", repr(sig))
assert rep["px_non_default"] == 0 and sig == "" and aff is None
assert np.all(q0 == np.float32(0.75)) and np.all(T == np.float32(25.0))


def drop16(t):
    t = json.loads(json.dumps(t)); t["uplands_v9"].pop("regions_v16"); return t


(q0b, Tb, RCb, ndb, affb, sigb, repb), _, _ = run("lp", "uplift_field_20260926_v6_lp", (0, 0, 7572, 8192), "hill and valley:0.45:40", drop16)
print("LP derived mapping:", [(r["region"], r["group"], r["kind"], r["px"]) for r in repb["regions"]], repb["mapping"])
assert [(r["region"], r["group"]) for r in repb["regions"]] == [(r["region"], r["group"]) for r in rep["regions"]], "mapping differs"
print("LP hill and valley 0.45/40: non-default px", repb["px_non_default"], "sig", sigb, "reach", repb["signature_reach_px"], "aff px", int(affb.sum()))
hv = RCb & np.isin(ug, [r["group"] for r in repb["regions"] if r["kind"] == "hill and valley"])
assert np.all(q0b[hv] == np.float32(0.45)) and np.all(Tb[hv] == np.float32(40.0))
assert np.all(q0b[RCb & ~hv] == np.float32(0.75))
assert np.all(q0b[~RCb] == np.float32(0.75)) and np.all(Tb[~RCb] == np.float32(25.0))
# the v15 lone clusters (10000+) are untouched
lc = (ut == 2) & (ug >= 10000) & (ug < 40000)
print("LP v15 lone-cluster px", int(lc.sum()), "all default:", bool(np.all(q0b[lc] == np.float32(0.75)) and np.all(Tb[lc] == np.float32(25.0))))

# 2. ET-3 province kinds (ET v5 field; the v2 bindings give ET-3 the same province kinds)
(q0e, Te, RCe, nde, affe, sige, repe), uge, ute = run("ela_tarem", "uplift_field_20260926_v5_ela_tarem", (3164, 2950, 1898, 1072), "raised ridge and hill:0.55:35")
r3 = [r for r in repe["regions"] if r["region"] == "ET-3"][0]
print("ET-3:", json.dumps({k: r3[k] for k in r3 if k != "province_kinds"}))
print("ET-3 province kinds:", r3.get("province_kinds"))
print("ET sig:", sige)
m3 = RCe & (uge == r3["group"])
print("ET-3 cells", int(m3.sum()), "q0 hist:", np.histogram(q0e[m3], bins=[0.5, 0.551, 0.6, 0.65, 0.7, 0.749, 0.76])[0].tolist(),
      "T hist:", np.histogram(Te[m3], bins=[24.9, 25.1, 28, 31, 34, 34.9, 35.1])[0].tolist())
np.savez_compressed(HERE / "test_et3_blend.npz", q0=q0e, T=Te, RC=RCe, ug=uge)
