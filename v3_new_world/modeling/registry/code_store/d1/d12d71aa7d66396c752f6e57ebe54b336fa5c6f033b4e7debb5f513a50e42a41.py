"""Districts v10 — instance-contract resolution for the TEN remaining
sheets (R38-1; exactly the v9 fill, sheet by sheet). Sparse generation;
loader chain v10 -> v9 -> v8 -> v7. Every instance gets the carried A2
recipe entry for its class, its OP-STRUCT fabric row, its contracts-v4
pair ids and the R37-2 gate suite; rasters byte-carried from the chain.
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
from l3_districts_v9_v1 import CODE_OF, GATES, sha256_file

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
V7 = RF / "districts_20260920_v7"
OUT = RF / "districts_20260920_v10"
SLUGS = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith",
         "kal_ushar", "karas_guran", "kethara", "maris", "polnaria",
         "sironia"]


def main():
    OUT.mkdir(exist_ok=True)
    contracts = json.loads((RF / "boundary_contracts_20260920_v4.json")
                           .read_text(encoding="utf-8"))
    total = 0
    for slug in SLUGS:
        if (OUT / f"{slug}_districts.json").exists():
            raise SystemExit("REFUSED (S7-06 guard): output exists")
        rep = json.loads((V7 / f"{slug}_districts.json").read_text(
            encoding="utf-8"))
        z = dict(np.load(V7 / f"{slug}_districts.npz", allow_pickle=False))
        struct = json.loads(
            (RF / f"opstruct_20260920_v1/{slug}_struct.json").read_text(
                encoding="utf-8"))
        fab_by_id = {a["id"]: a for a in struct["instance_fabric"]}
        pairs_of = {}
        for c in contracts["contracts"]:
            if c["sheet"] != slug:
                continue
            for side in (c["a"], c["b"]):
                pairs_of.setdefault(side, []).append(c["contract_id"])
        for r in rep["instances"]:
            code = CODE_OF[r["class_id"]]
            r["physical_parameters"] = dict(
                recipe="A2 (R36/R37 carried)", K=R2.K2[code],
                fabric_amp_m=R2.AMP2[code], fabric_wavelength_km=8.0,
                engine_D=2.0e-3, engine_dt=2.0e4,
                engine_steps=R2.N_STEPS["default"])
            fb = fab_by_id.get(r["district_instance_id"])
            r["structure"] = dict(
                source="opstruct_20260920_v1 (R34-2)",
                fabric=(fb if fb else "transferred field (opstruct npz)"))
            r["boundary_contract"] = dict(
                generation="boundary_contracts_20260920_v4",
                contract_ids=sorted(pairs_of.get(
                    r["district_instance_id"], [])))
            r["validation"] = dict(suite="R37-2 pilot gates", gates=GATES)
            r["contract_status"] = "resolved"
            total += 1
        rep["producer"] = Path(__file__).name
        rep["date"] = str(date.today())
        rep["authority"] += " || v10: R38-1 instance contracts RESOLVED " \
            "(ten-sheet rollout; v9 pattern)"
        rep["provenance"]["districts_v7_json"] = dict(
            path=f"rf1/districts_20260920_v7/{slug}_districts.json",
            sha256=sha256_file(V7 / f"{slug}_districts.json"))
        np.savez_compressed(OUT / f"{slug}_districts.npz", **z)
        (OUT / f"{slug}_districts.json").write_text(
            json.dumps(rep, indent=1), encoding="utf-8")
        print(f"V10 {slug}: {rep['n_instances']} instances resolved")
    (OUT / "_NOTE.txt").write_text(
        "districts v10 = the ten non-LP sheets (R38-1 contract "
        "resolution). Loader chain v10 -> v9 -> v8 -> v7.",
        encoding="utf-8")
    print(f"DISTRICTS_V10_OK: {total} instances resolved on {len(SLUGS)} "
          "sheets")


if __name__ == "__main__":
    main()
