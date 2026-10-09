"""agent_F: the v20 proof (ii). P = v20 with the plain share; V17 = the v17 run (tracked field); C = v19 (or v20 S=0) with the
contract. (a) on every plain-kept body's cells, P == V17 on every array; (b) elsewhere P == C on every array (the other
islands and the mainland unchanged by the plain share); (c) the plain-kept table.

    python plain_proof.py --slug ela_tarem --part <partition dir> --p <v20 S field> --v17 <v17 field> --c <v19 field> --json out.json
"""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy import ndimage


def neq(x, y):
    if np.issubdtype(x.dtype, np.floating):
        return ~((x == y) | (np.isnan(x) & np.isnan(y)))
    return x != y


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True); ap.add_argument("--part", required=True)
    ap.add_argument("--p", required=True); ap.add_argument("--v17", required=True); ap.add_argument("--c", required=True); ap.add_argument("--json", required=True)
    a = ap.parse_args()
    Pf = np.load(Path(a.p) / f"{a.slug}_uplift_field.npz"); V = np.load(Path(a.v17) / f"{a.slug}_uplift_field.npz"); C = np.load(Path(a.c) / f"{a.slug}_uplift_field.npz")
    t = json.loads((Path(a.p) / f"{a.slug}_uplift_table.json").read_text(encoding="utf-8"))["uplands_v9"]["island_contract_v18"]
    pk = t.get("plain_kept") or {}
    bodies = [e["body"] for e in pk.get("list", [])]
    P = np.load(Path(a.part) / f"{a.slug}_partition.npz")
    land = ~np.isin(P["cls"], (0, 1, 2, 3)) & (P["lake_id"] == 0)
    lab, _ = ndimage.label(land, np.ones((3, 3), bool))
    mk = np.isin(lab, bodies)
    out = dict(plain_bodies=len(bodies), plain_cells=int(mk.sum()), vs_v17_on_plain={}, vs_contract_elsewhere={})
    for k in V.files:
        out["vs_v17_on_plain"][k] = int((neq(Pf[k], V[k]) & mk).sum())
        out["vs_contract_elsewhere"][k] = int((neq(Pf[k], C[k]) & ~mk).sum())
    out["plain_bit_identical_to_v17"] = all(v == 0 for v in out["vs_v17_on_plain"].values())
    out["elsewhere_bit_identical_to_contract_run"] = all(v == 0 for v in out["vs_contract_elsewhere"].values())
    out["plain_kept"] = {k: v for k, v in pk.items() if k != "list"}
    out["list"] = pk.get("list", [])
    out["contract_texture_count"] = t.get("texture_count"); out["contract_built"] = t.get("built"); out["contract_bodies"] = t.get("contract_bodies")
    Path(a.json).write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k not in ("list", "plain_kept")}, indent=1))
    print("plain_kept:", {k: v for k, v in out["plain_kept"].items() if k != "not_in_pool"})
    for e in out["list"]:
        print("  ", e)


if __name__ == "__main__":
    main()
