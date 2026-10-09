"""Districts v9 — LP instance-contract RESOLUTION (R37-2; closes DT-01 for
the pilot sheet). Sparse generation (LP only; loader chain v9 -> v8 -> v7).

Every LP instance record gets its contract fields FILLED from the carried
R36/R37 recipe and the frozen Phase-3/4 products:
  physical_parameters  the carried A2 recipe entry for its class (K,
                       fabric amplitude/wavelength, engine D/dt/steps) -
                       R36 tables, recorded verbatim;
  structure            its OP-STRUCT fabric row (theta/coherence/source)
                       + the opstruct generation reference;
  boundary_contract    the resolved contracts-v4 ids of every pair it
                       touches;
  validation           the R37-2 pilot gate suite (named gates);
  contract_status      "resolved".
Rasters are byte-carried from v8. The DT-01 loader gate for LP then opens
by RESOLUTION; other sheets stay pending until their own pilot stage.
"""
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import l3_detail_round2_v1 as R2

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
V8 = RF / "districts_20260920_v8"
OUT = RF / "districts_20260920_v9"
SLUG = "lp"
CODE_OF = {"D01": 1, "D04": 2, "D05": 3, "D07": 4, "D08": 5, "D09": 6,
           "D13": 7, "D15": 8, "D16": 9, "D02": 10, "D03": 11, "D11": 12,
           "D12": 13, "D14": 14, "D17": 15, "D06": 16}
GATES = ["protection bit-exact", "crest envelopes enforced (V1; lone "
         "stamps no-lift)", "lake levels/rings + drawn channels untouched",
         "required connections hold on the final bed (engine v4 DT-04)",
         "F5 band gains per class; quiet controls stay quiet",
         "network outlet-connectivity", "R25-2 diff plates -> author"]


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    OUT.mkdir(exist_ok=True)
    if (OUT / f"{SLUG}_districts.json").exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    rep = json.loads((V8 / f"{SLUG}_districts.json").read_text(
        encoding="utf-8"))
    z = dict(np.load(V8 / f"{SLUG}_districts.npz", allow_pickle=False))
    struct = json.loads((RF / f"opstruct_20260920_v1/{SLUG}_struct.json")
                        .read_text(encoding="utf-8"))
    fab_by_id = {a["id"]: a for a in struct["instance_fabric"]}
    contracts = json.loads((RF / "boundary_contracts_20260920_v4.json")
                           .read_text(encoding="utf-8"))
    pairs_of = {}
    for c in contracts["contracts"]:
        if c["sheet"] != SLUG:
            continue
        for side in (c["a"], c["b"]):
            pairs_of.setdefault(side, []).append(c["contract_id"])
    n = 0
    for r in rep["instances"]:
        code = CODE_OF[r["class_id"]]
        r["physical_parameters"] = dict(
            recipe="A2 (R36/R37 carried: fabric seed -> engine v4)",
            K=R2.K2[code], fabric_amp_m=R2.AMP2[code],
            fabric_wavelength_km=8.0, engine_D=2.0e-3, engine_dt=2.0e4,
            engine_steps=R2.N_STEPS["default"])
        fb = fab_by_id.get(r["district_instance_id"])
        r["structure"] = dict(
            source="opstruct_20260920_v1 (R34-2)",
            fabric=(fb if fb else "transferred field (see opstruct npz)"))
        r["boundary_contract"] = dict(
            generation="boundary_contracts_20260920_v4 (576/576 resolved)",
            contract_ids=sorted(pairs_of.get(r["district_instance_id"],
                                             [])))
        r["validation"] = dict(suite="R37-2 pilot gates", gates=GATES)
        r["contract_status"] = "resolved"
        n += 1
    rep["producer"] = Path(__file__).name
    rep["date"] = str(date.today())
    rep["authority"] += " || v9: R37-2 instance contracts RESOLVED from " \
        "the carried recipe + opstruct + contracts v4 (LP only)"
    rep["provenance"]["districts_v8_json"] = dict(
        path="rf1/districts_20260920_v8/lp_districts.json",
        sha256=sha256_file(V8 / f"{SLUG}_districts.json"))
    rep["provenance"]["opstruct_lp"] = dict(
        path="rf1/opstruct_20260920_v1/lp_struct.json",
        sha256=sha256_file(RF / "opstruct_20260920_v1/lp_struct.json"))
    rep["provenance"]["contracts_v4"] = dict(
        path="rf1/boundary_contracts_20260920_v4.json",
        sha256=sha256_file(RF / "boundary_contracts_20260920_v4.json"))
    np.savez_compressed(OUT / f"{SLUG}_districts.npz", **z)
    (OUT / f"{SLUG}_districts.json").write_text(json.dumps(rep, indent=1),
                                                encoding="utf-8")
    (OUT / "_NOTE.txt").write_text(
        "districts v9 = LP only (R37-2 contract resolution). Loader chain "
        "v9 -> v8 -> v7.", encoding="utf-8")
    print(f"DISTRICTS_V9_OK: {n} LP instances contract-RESOLVED")


if __name__ == "__main__":
    main()
