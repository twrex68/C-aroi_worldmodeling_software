"""Verify finite-footprint evidence with separate high-precision edge integrals.

No production cell-area or interval implementation is imported. This checker
verifies the exact small fixture coverage, not whole-sheet mask coverage.
"""
import argparse
from datetime import datetime, timezone
from decimal import Decimal, localcontext
from fractions import Fraction
import math
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[3]
PACKAGE=ROOT/"ChatGPT/world_model"
sys.path.insert(0,str(PACKAGE.parent))
from world_model.provenance import snapshot_source
from world_model.safe_io import file_identity,load_json,resolve_asset,write_new_json
from world_model.tests.area_oracles import DECIMAL_PI,geographic_boundary_area,polar_boundary_area


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("fixtures","report"):
        p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--expected-tests",type=int,required=True)
    args=p.parse_args()
    errors=[]
    counts=dict(fixture_files=0,oracle_cells=0,native_sheets=0,refused_padding_samples=0,whole_sphere_cells=0)
    def require(value,message):
        if not value: errors.append(message)
    fixture=load_json(args.fixtures)
    require(fixture["passed"] is True and fixture["tests_run"]==args.expected_tests>0,"Fixture result/count differs")
    require(not any(fixture[k] for k in ("errors","failures","skipped","changed_during_run","supervision_errors")),"Fixture errors/skips present")
    require(fixture["exit_code"]==0 and fixture["process_tree_stopped"] is True and fixture["accounting"]["active_processes"]==0,"Fixture process stop differs")
    policy=load_json(PACKAGE/"profiles/bounded_host_policy_v1.json")
    require(fixture["limits"]==policy["limits"] and fixture["total_seconds"]<fixture["limits"]["wall_seconds"] and fixture["accounting"]["sampled_peak_private_bytes"]<=fixture["limits"]["memory_bytes"],"Bounded policy/measurement differs")
    code=sorted(path.relative_to(PACKAGE).as_posix() for path in PACKAGE.rglob("*.py") if "source_store" not in path.parts)
    profiles=sorted(path.relative_to(PACKAGE).as_posix() for path in (PACKAGE/"profiles").glob("*.json"))
    require(code==sorted(r["path"] for r in fixture["code_identity"]) and profiles==sorted(r["path"] for r in fixture["input_identity"]),"Tested source/profile sets differ")
    for row in fixture["code_identity"]+fixture["input_identity"]:
        identity={k:row[k] for k in ("sha256","bytes")}
        require(file_identity(resolve_asset(PACKAGE,row["path"]))==identity and file_identity(resolve_asset(PACKAGE,row["stored"]))==identity,"Exact fixture identity differs: "+row["path"])
        counts["fixture_files"]+=1
    runner=fixture["runner_identity"]
    require(file_identity(ROOT/"ChatGPT/model_update_review_20261009/tools/run_portable_tests_v1.py")=={k:runner[k] for k in ("sha256","bytes")} and file_identity(Path(runner["stored"]))=={k:runner[k] for k in ("sha256","bytes")},"Fixture launcher current/saved identity differs")
    groups={}
    for row in fixture["observations"]:
        groups.setdefault(row["case"],[]).append(row)
    def one(name):
        require(len(groups.get(name,[]))==1,"Observation missing or duplicated: "+name)
        return groups[name][0]
    def enclose(row,expected):
        for key in ("area_m2","lower_bound_m2","upper_bound_m2","absolute_error_bound_m2","requested_bound_m2"):
            require(type(row[key]) in (int,float) and math.isfinite(row[key]),"Nonfinite area evidence")
        lo,hi,mid=map(Decimal.from_float,(row["lower_bound_m2"],row["upper_bound_m2"],row["area_m2"]))
        require(0<lo<=expected<=hi and lo<=mid<=hi,"Independent boundary oracle outside enclosure")
        require(abs(mid-expected)<=Decimal.from_float(row["absolute_error_bound_m2"]) and max(mid-lo,hi-mid)<=Decimal.from_float(row["absolute_error_bound_m2"]),"Understated enclosure error")
        require(row["absolute_error_bound_m2"]<=row["requested_bound_m2"] and row["passed"] is True,"Area error gate failed")
    with localcontext() as ctx:
        ctx.prec=80
        rotated=one("rotated_finite_cell_oracles")["samples"]
        polar=one("polar_finite_cell_oracles")["samples"]
        native=one("pinned_native_finite_cell_areas")
        require(len(rotated)==12 and len(polar)==5 and len(native["samples"])==24,"Oracle coverage differs")
        for family,rows in (("rotated",rotated),("polar",polar),("native",native["samples"])):
            for sample in rows:
                row=sample["result"]
                radius=sample["radius_m"]
                r,c=row["row"],row["column"]
                geometry=sample.get("geometry",sample)
                if family=="rotated" or geometry.get("kind")=="geographic":
                    expected=geographic_boundary_area(tuple(geometry["transform"]),geometry["cell_reference"],r,c,radius)
                else:
                    expected=polar_boundary_area(tuple(geometry["center_xy"]),geometry["px_per_deg_colat"],r,c,radius)
                require(Decimal(sample["oracle_area_m2"])==expected,"Saved oracle differs from independent recomputation")
                enclose(row,expected)
                require(row["radius_m"]==radius and 1<=row["series_terms"]<=32 and row["units"]=="m2","Area radius/units/work differs")
                requested=max(1e-5,1e-12*row["lower_bound_m2"])
                require(row["requested_bound_m2"]<=requested,"Area tolerance was enlarged")
                counts["oracle_cells"]+=1
        counts["native_sheets"]=len({r["slug"] for r in native["samples"]})
        require(counts["native_sheets"]==11,"All-sheet geometry coverage missing")
        require(native["refused_padding_cells"]==[{"slug":"kethara","cell":[0,8155],"reason":"area: geographic cell crosses a pole; clipping required"}],"Known padding refusal differs")
        counts["refused_padding_samples"]=len(native["refused_padding_cells"])
        sphere=one("whole_sphere_finite_cells")
        result=sphere["result"]
        expected=4*DECIMAL_PI*Decimal.from_float(sphere["radius_m"])**2
        require(Decimal(sphere["oracle_area_m2"])==expected and result["count"]==72,"Sphere oracle/count differs")
        enclose(result|{"area_m2":result["total_area_m2"]},expected)
        # Independently sum exact binary endpoint fractions, not the production aggregator.
        lo=sum(Fraction(row["lower_bound_m2"]) for row in result["cells"])
        hi=sum(Fraction(row["upper_bound_m2"]) for row in result["cells"])
        require(Fraction(result["lower_bound_m2"])<=lo and Fraction(result["upper_bound_m2"])>=hi,"Aggregate endpoint bounds failed")
        require(len({(row["row"],row["column"]) for row in result["cells"]})==72,"Sphere cells duplicated")
        counts["whole_sphere_cells"]=72
    windows=one("bounded_finite_area_windows")["cases"]
    require([(r["kind"],r["count"]) for r in windows]==[("geographic",15),("polar",256)] and all(0<r["seconds"]<fixture["limits"]["wall_seconds"] and r["maximum_series_terms"]<=32 for r in windows),"Small window cost/coverage differs")
    receipt=dict(schema="finite-cell-area-delivery-v1",written_utc=datetime.now(timezone.utc).isoformat(),passed=not errors,errors=errors,counts=counts,
                 fixtures=file_identity(args.fixtures),checker=snapshot_source(Path(__file__),PACKAGE/"evidence/source_store"),
                 scope="41 independently reconstructed selected footprints, sphere closure, explicit padding refusal and source/budget checks; no masked whole-sheet area, registration adoption or real water budget")
    write_new_json(args.report,receipt)
    print(dict(passed=receipt["passed"],errors=errors,counts=counts))
    return 0 if not errors else 1


if __name__=="__main__":
    raise SystemExit(main())
