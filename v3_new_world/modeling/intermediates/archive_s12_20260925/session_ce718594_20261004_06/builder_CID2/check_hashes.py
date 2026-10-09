"""Sanity check: confirm the LP / Arisca-Ulthwain partition files (land masks) have not changed since the
predecessor's draft build (run_report.json records their sha256). If they match, the land mask we split is
identical to the draft's and the only change is the split LINE, as the brief intends."""
import hashlib
import json
from pathlib import Path

ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
RF = ROOT / "v3_new_world" / "modeling" / "intermediates" / "rf1"
PRED = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_CID")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    report = json.loads((PRED / "run_report.json").read_text(encoding="utf-8"))
    targets = {
        "lp": RF / "partition_20261001_b1_cc_lp" / "lp_partition.npz",
        "arisca_ulthwain": RF / "partition_20261001_b1_cc_arisca_ulthwain" / "arisca_ulthwain_partition.npz",
    }
    for slug, path in targets.items():
        now_hash = sha256_file(path)
        prev_hash = report["sheets"][slug]["partition_sha256"]
        print(slug, path.name, "MATCH" if now_hash == prev_hash else "MISMATCH", now_hash, prev_hash)


if __name__ == "__main__":
    main()
