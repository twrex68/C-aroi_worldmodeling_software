"""Verify C-009 against the frozen wall referee, then issue its blind packets."""
import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np

ROUND = Path(__file__).resolve().parent
PREVIOUS = ROUND.parent / "c00810"


def reference_comparison(referee, report):
    comparison = []
    pack = referee.LOOP / "canyon_references"
    for panel in referee.verify.read(pack / "NEXT-ROUND.json")["panels"]:
        measurements = pack / panel["measurements"]
        reference = referee.verify.read(measurements)["reaches"][panel["reach"]]["summary"]
        rows = {}
        for metric, values in reference.items():
            rows[metric] = {"reference": values}
            for side, measures in report["measures"].items():
                keys = [metric + "." + q for q in ("p10", "p50", "p90")]
                rows[metric][side] = {
                    "n": measures.get(metric + ".n", 0),
                    "p10_p50_p90": [measures[key] for key in keys if key in measures],
                }
        comparison.append(dict(reach=panel["reach"], in_calibration=panel["in_calibration"],
                               source_sha256=referee.verify.digest(measurements), measures=rows))
    return dict(reaches=comparison,
                scope="Parent and candidate use the same two manufactured principal routes. "
                      "Earth reaches are reported individually. Yampa is comparison-only. "
                      "Section counts within one build do not establish repeatability across independent builds.")


def main(out):
    # The prior referee is a frozen measurement instrument. Its report and sheet
    # routines receive this round's input paths. No producer modules are loaded.
    spec = importlib.util.spec_from_file_location("c008_referee", PREVIOUS / "independent.py")
    referee = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(referee)
    referee.ROUND = ROUND
    referee.PARENT = PREVIOUS / "candidate_r2/out"
    candidates = sorted(ROUND.glob("candidate_r*/out/CLAIMS.json"))
    if len(candidates) != 1:
        raise ValueError(f"Need one submitted C-009 claim sheet, found {candidates}")
    referee.INCOMING = candidates[0].parent
    referee.report_saved(out)
    report = referee.verify.read(out / "VERIFY.json")
    claims = referee.verify.read(candidates[0])
    report["candidate"] = "C-009"
    report["checks"]["claim_identity"] = claims["candidate"] == "C-009"
    anchor = referee.verify.read(PREVIOUS / "verify_r1/out/CONTROLS.json")
    floor = anchor["protected_checks"]["wall_fine_detail"]["value"]
    controls = referee.verify.read(out / "CONTROLS.json")
    controls["protected_checks"]["original_fine_detail"] = {
        "kind": "minimum", "measure": "fine_detail_p90_m", "value": floor
    }
    report["protected_checks"] = controls["protected_checks"]
    referee.write(out / "CONTROLS.json", controls)
    report["controls_sha256"] = referee.verify.digest(out / "CONTROLS.json")
    failures = referee.verify.protection_failures(report, controls)
    report["unsupported"] = sorted(set(report["unsupported"] + failures))
    report["claims_supported"] = not report["unsupported"]
    with np.load(referee.PARENT / referee.CHECKPOINT, allow_pickle=False) as parent, \
            np.load(referee.INCOMING / referee.CHECKPOINT, allow_pickle=False) as candidate:
        for field in ("cover_m", "fixed", "outlets"):
            report["checks"][field + "_unchanged"] = np.array_equal(parent[field], candidate[field])
        p, c = (json.loads(str(checkpoint["benchmark_checkpoint"])) for checkpoint in (parent, candidate))
        report["checks"]["actual_rng_state_exact"] = p["wall_rng_state"] == c["wall_rng_state"]
    report["passed"] = all(report["checks"].values())
    m = report["measures"]
    report["summary"] = (
        f"Wall curvature {m['parent']['wall_curvature_m']:.3f} to {m['candidate']['wall_curvature_m']:.3f} m. "
        f"Fine relief p90 {m['parent']['fine_detail_p90_m']:.3f} to {m['candidate']['fine_detail_p90_m']:.3f} m "
        f"against the original {floor:.3f} m floor. Bench {m['parent']['longest_gentle_m']} to "
        f"{m['candidate']['longest_gentle_m']} m. Lost heads {report['lost_heads']}. "
        f"Fixed checks {report['passed']}. Unsupported {report['unsupported']}."
    )
    referee.write(out / "VERIFY.json", report)
    referee.write(out / "REFERENCE-COMPARISON.json", reference_comparison(referee, report))
    if report["passed"] and report["claims_supported"]:
        referee.make_sheets(out)
    print(report["summary"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for arg in ("root", "out", "work"):
        parser.add_argument("--" + arg, type=Path, required=True)
    args = parser.parse_args()
    from world_model.obligations import declared
    if not declared.record()["declaration"]["no_world_region"]:
        raise ValueError("Manufactured fixture scope is required")
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        main(args.out)
    except Exception:
        import traceback
        (args.out / "ERROR.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise


