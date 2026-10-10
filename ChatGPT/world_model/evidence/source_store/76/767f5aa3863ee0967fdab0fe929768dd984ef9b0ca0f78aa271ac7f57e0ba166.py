"""Recheck saved small-lake evidence with independent Decimal arithmetic.

Fixture-specific acceptance checker; no production lake solver is imported.
The two periodic cases are explicitly synthetic linear ratings, not natural
lake calibrations. All current tested package/profile identities are checked.
"""
import argparse
from datetime import datetime, timezone
from decimal import Decimal, localcontext
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / "ChatGPT/world_model"
sys.path.insert(0, str(PACKAGE.parent))
from world_model.provenance import snapshot_source
from world_model.safe_io import file_identity, load_json, resolve_asset, write_new_json

ROLES = {"runoff":"inflow", "precipitation":"inflow", "source":"inflow", "evaporation":"outflow",
         "seepage":"outflow", "outlet":"outflow", "storage":"storage_change"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("fixtures", "report"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-tests", type=int, required=True)
    args = parser.parse_args()
    errors = []
    counts = dict(fixture_files=0, periodic_worlds=0, phases=0, terminal_cases=0, failure_diagnostics=0)
    def require(value, message):
        if not value:
            errors.append(message)
    def close(actual, expected, message, tolerance="1e-8"):
        require(abs(Decimal.from_float(float(actual)) - expected) <= Decimal(tolerance), message)
    fixture = load_json(args.fixtures)
    require(fixture["passed"] is True and fixture["tests_run"] == args.expected_tests > 0, "Fixture result/count differs")
    require(not any(fixture[k] for k in ("errors", "failures", "skipped", "changed_during_run", "supervision_errors")), "Fixture errors present")
    require(fixture["exit_code"] == 0 and fixture["process_tree_stopped"] is True and fixture["accounting"]["active_processes"] == 0, "Fixture process stop differs")
    require(fixture["accounting"]["sampled_peak_private_bytes"] <= fixture["limits"]["memory_bytes"] and fixture["total_seconds"] < fixture["limits"]["wall_seconds"], "Fixture measured limits failed")
    current_code = sorted(p.relative_to(PACKAGE).as_posix() for p in PACKAGE.rglob("*.py") if "source_store" not in p.parts)
    current_profiles = sorted(p.relative_to(PACKAGE).as_posix() for p in (PACKAGE/"profiles").glob("*.json"))
    require(current_code == sorted(r["path"] for r in fixture["code_identity"]), "Current code set differs from tested set")
    require(current_profiles == sorted(r["path"] for r in fixture["input_identity"]), "Current profile set differs from tested set")
    for row in fixture["code_identity"] + fixture["input_identity"]:
        expected = {k:row[k] for k in ("sha256", "bytes")}
        require(file_identity(resolve_asset(PACKAGE,row["path"])) == expected and file_identity(resolve_asset(PACKAGE,row["stored"])) == expected, "Tested source/profile identity differs: " + row["path"])
        counts["fixture_files"] += 1
    runner = fixture["runner_identity"]
    require(file_identity(ROOT/"ChatGPT/model_update_review_20261009/tools/run_portable_tests_v1.py") == {k:runner[k] for k in ("sha256","bytes")}, "Fixture launcher differs")
    require(file_identity(Path(runner["stored"])) == {k:runner[k] for k in ("sha256","bytes")}, "Saved fixture launcher differs")
    policy = load_json(PACKAGE/"profiles/bounded_host_policy_v1.json")
    require(fixture["limits"] == policy["limits"] and policy["automatic_retry"] is False, "Normal no-retry operating policy differs")
    observations = fixture["observations"]
    terminal = [r for r in observations if r.get("case") == "terminal_audit_counterexample"]
    require(len(terminal) == 1, "Terminal counterexample missing or duplicated")
    with localcontext() as ctx:
        ctx.prec = 60
        d = lambda value: Decimal.from_float(float(value))
        if len(terminal) == 1:
            result = terminal[0]["result"]
            expected_area = Decimal(100)/Decimal(22)
            close(result["wet_area_m2"], expected_area, "Terminal area differs from exact 100/22", "1e-14")
            band = result["bands"][0]
            require(len(result["bands"]) == 1 and [band[k] for k in ("area_m2","precipitation_m","evaporation_m","seepage_m","dry_runoff_m")] == [10,10,30,0,2], "Terminal fixture inputs differ")
            volumes = result["volumes_m3"]
            close(volumes["precipitation"], Decimal(10)*expected_area, "Terminal rain differs")
            close(volumes["evaporation"], Decimal(30)*expected_area, "Terminal evaporation differs")
            close(volumes["dry-runoff"], Decimal(2)*(Decimal(10)-expected_area), "Terminal dry-floor runoff differs")
            require(volumes["upstream"] == 80 and volumes["source"] == volumes["outlet"] == volumes["storage"] == 0, "Terminal explicit boundary/source differs")
            residual = sum(d(volumes[k]) for k in ("upstream","source","precipitation","dry-runoff")) - sum(d(volumes[k]) for k in ("evaporation","seepage","outlet","storage"))
            require(abs(residual) < Decimal("1e-10") and result["budget"]["passed"] is True and result["passed"] is True, "Terminal independently reconstructed budget failed")
            counts["terminal_cases"] += 1
        periodic = [r for r in observations if r.get("case") == "periodic_linear_lake"]
        require(len(periodic) == 2 and {r["world_profile"] for r in periodic} == {"cearoi_v1.json","example_world_v1.json"}, "Two-world periodic coverage differs")
        for case in periodic:
            result = case["result"]
            profile = load_json(PACKAGE/"profiles"/case["world_profile"])
            year = d(profile["planet"]["year_s"])
            require(result["world_id"] == profile["world_id"] and result["datum_id"] == profile["vertical_datum"] and d(result["period_s"]) == year, "World/datum/year differs")
            require(result["area_m2"] == 100 and result["bed_elevation_m"] == 123 and len(result["phases"]) == 3, "Synthetic geometry/phase count differs")
            require(result["forcing_inputs"] == case["inputs"] and result["rating"] == case["rating"] and result["limits"] == case["limits"] and result["phase_axis"]["edges_s"] == case["phase_edges_s"], "Exported reproducible inputs differ")
            require(result["rating"]["storage_m3"] == [0,10000] and result["rating"]["discharge_m3_s"][0] == 0, "Linear rating fixture differs")
            close(result["rating"]["discharge_m3_s"][-1], Decimal(10000)/year, "Synthetic rating slope differs", "1e-15")
            close(result["initial_storage_m3"], Decimal(1012), "Periodic state differs from analytical equilibrium", "2e-7")
            storage = d(result["initial_storage_m3"])
            outlet_sum = Decimal(0)
            n = result["substeps_per_phase"]
            require(type(n) is int and n == 4, "Synthetic substeps differ")
            totals = {key: Decimal(0) for key in ROLES if key != "storage"}
            for index, (row, forcing) in enumerate(zip(result["phases"],case["inputs"])):
                duration = d(case["phase_edges_s"][index+1]) - d(case["phase_edges_s"][index])
                require(row["phase"] == index and d(row["duration_s"]) == duration, "Phase boundary differs")
                close(row["storage_start_m3"],storage,"Saved start state differs")
                volumes = {"runoff":d(forcing["runoff_m3"]), "precipitation":d(forcing["precipitation_m"])*100,
                           "source":d(forcing["source_m3"]), "evaporation":d(forcing["evaporation_m"])*100,
                           "seepage":d(forcing["seepage_m3"])}
                net = sum(volumes[k]*(1 if ROLES[k] == "inflow" else -1) for k in volumes)
                phase_out = Decimal(0)
                for _ in range(n):
                    storage = (storage+net/n)/(1+duration/n/year)
                    phase_out += duration/n*storage/year
                volumes["outlet"] = phase_out
                volumes["storage"] = d(row["storage_end_m3"]) - d(row["storage_start_m3"])
                close(row["storage_end_m3"],storage,"Decimal end state differs")
                close(row["elevation_end_m"],Decimal(123)+storage/100,"Datum-linked level differs")
                close(row["discharge_mean_m3_s"],phase_out/duration,"Saved mean discharge differs", "1e-12")
                require(set(row["volumes_m3"]) == set(ROLES) and row["budget"]["passed"] is True, "Phase inventory/gate differs")
                for key,value in volumes.items():
                    close(row["volumes_m3"][key],value,"Independent phase counter differs: "+key)
                    if key != "storage": totals[key] += d(row["volumes_m3"][key])
                require(len(row["terms"]) == len(ROLES) and {t["term_id"] for t in row["terms"]} == set(ROLES), "Phase term set differs")
                for term in row["terms"]:
                    require(term["role"] == ROLES[term["term_id"]] and term["derivation"] == "independent" and term["volume_m3"] == row["volumes_m3"][term["term_id"]], "Independent term declaration differs")
                outlet_sum += phase_out
                counts["phases"] += 1
            annual = result["period_budget"]
            totals["storage"] = d(result["final_storage_m3"])-d(result["initial_storage_m3"])
            for key,value in totals.items(): close(annual["volumes_m3"][key],value,"Period counter differs: "+key)
            residual = sum(totals[k]*(1 if ROLES[k] == "inflow" else -1) for k in totals)
            require(abs(residual) <= Decimal("1e-8"), "Independently summed period budget failed")
            diagnostic = result["periodic_solve"]
            require(abs(totals["storage"]) <= d(diagnostic["state_bound_m3"]) and diagnostic["converged"] is True, "Periodic state bound failed")
            water = sum(totals[k]*(1 if ROLES[k] == "inflow" else -1) for k in totals if k != "storage")
            close(diagnostic["periodic_water_residual_m3"],water,"Periodic water residual differs")
            require(abs(water) <= d(diagnostic["periodic_water_bound_m3"]), "Periodic independent water bound failed")
            require(result["annual_outflow_rescaled"] is False and result["periodic_verified"] is True and result["author_accepted"] is False and result["passed"] is True, "Periodic scope or normalization differs")
            require(annual["budget"]["passed"] is True and diagnostic["steps_evaluated"] <= result["limits"]["max_total_steps"], "Period budget/work gate failed")
            counts["periodic_worlds"] += 1
    failures = [r for r in observations if r.get("case") == "periodic_nonconvergence_refusal"]
    require(len(failures) == 1 and failures[0]["diagnostic"]["passed"] is False and failures[0]["diagnostic"]["converged"] is False and failures[0]["diagnostic"]["iterations"] == 1, "Bounded nonconvergence refusal missing")
    counts["failure_diagnostics"] = len(failures)
    refinement = [r for r in observations if r.get("case") == "linear_timestep_refinement"]
    require(len(refinement) == 1 and all(math.isfinite(e) and e > 0 for e in refinement[0]["final_storage_errors_m3"]) and all(a>b for a,b in zip(refinement[0]["final_storage_errors_m3"],refinement[0]["final_storage_errors_m3"][1:])), "Timestep refinement evidence differs")
    receipt = dict(schema="small-lake-delivery-v1",written_utc=datetime.now(timezone.utc).isoformat(),passed=not errors,errors=errors,counts=counts,
                   fixtures=file_identity(args.fixtures),checker=snapshot_source(Path(__file__),PACKAGE/"evidence/source_store"),
                   scope="Independent analytical reconstruction of small synthetic operators; no natural-lake calibration, full catchment closure, production recovery or terrain adoption")
    write_new_json(args.report,receipt)
    print(dict(passed=receipt["passed"],errors=errors,counts=counts))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
