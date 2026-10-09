"""Check this review's source snapshots, local links and analytic evidence."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import re

OUT = Path(__file__).resolve().parents[1]

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    manifest = json.loads((OUT/"evidence/source_manifest.json").read_text(encoding="utf-8"))
    checks = []
    for row in manifest["files"]:
        snap = OUT / row["snapshot"]
        checks.append({"check": "snapshot_sha256", "file": row["snapshot"],
                       "pass": sha(snap) == row["sha256"]})
        source = Path(row["source"])
        checks.append({"check": "source_unchanged_since_snapshot", "file": row["source"],
                       "pass": source.exists() and sha(source) == row["sha256"]})
    for path in OUT.glob("*.md"):
        body = path.read_text(encoding="utf-8")
        checks.append({"check": "no_unexpanded_paths", "file": path.name,
                       "pass": "@ROOT@" not in body and "@OUT@" not in body})
        for target in re.findall(r"\]\(<([^>]+)>\)", body):
            local = Path(re.sub(r":\d+$", "", target))
            checks.append({"check": "local_link", "file": path.name, "target": target,
                           "pass": local.exists()})
    probes = json.loads((OUT/"evidence/analytic_probes.json").read_text())
    inventory = json.loads((OUT/"evidence/inventory_reconciliation.json").read_text())
    checks.extend([
        {"check": "pre_raise_300_to_15_at_q095", "pass": next(x for x in probes["pre_raise"] if x["q"] == .95)["surviving_cut_m"] == 15},
        {"check": "mountain_floor_counterexample", "pass": probes["mountain_enclosed_plain_floor"]["H3_floor_share_test_selects"] is False},
        {"check": "lake_seed_counterexample", "pass": probes["mountain_enclosed_plain_floor"]["depressed_cells_with_unverified_lake_seed_at_centre"] == 0},
        {"check": "inventory_count_reconciliation", "pass": inventory["datasets"]["m2"]["small_deep_count_from_csv"] == 1086
         and inventory["m2_small_deep_with_any_baseline_overlap"] == 237
         and inventory["m2_small_deep_without_baseline_overlap"] == 849},
    ])
    report = {"checked_utc": datetime.now(timezone.utc).isoformat(),
              "status": "PASS" if all(c["pass"] for c in checks) else "FAIL",
              "checks_count": len(checks), "checks": checks,
              "limits": "Source/link/evidence validation only; not a production terrain or hydrology acceptance."}
    (OUT/"evidence/package_validation.json").write_text(json.dumps(report, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    files = [{"path": str(p.relative_to(OUT)), "bytes": p.stat().st_size, "sha256": sha(p)}
             for p in sorted(OUT.rglob("*")) if p.is_file() and p.name != "DELIVERY_MANIFEST.json"]
    delivery = {"created_utc": report["checked_utc"], "files": files,
                "scope": "S13 review package only. Production paths and prior audit package unchanged."}
    (OUT/"DELIVERY_MANIFEST.json").write_text(json.dumps(delivery, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "checks": len(checks), "files": len(files),
                      "failed": [c for c in checks if not c["pass"]]}, indent=2))
    if report["status"] != "PASS":
        raise SystemExit(1)

if __name__ == "__main__":
    main()

