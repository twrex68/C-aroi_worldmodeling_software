#!/usr/bin/env python3
"""
test_climate_loader_v1.py  --  F08 fixture suite.

A loader whose refusals are never exercised is a loader nobody has checked.
Each fixture here makes the loader FAIL on purpose, because the value of F08
is entirely in what it refuses.

Run:  python test_climate_loader_v1.py
"""

import json
import shutil
import tempfile
from pathlib import Path

import numpy as np

import cearoi_climate_loader_v1 as L

PROJECT = Path(__file__).resolve().parents[3]
results = {}


def check(name, fn, want_error=True, match=None):
    try:
        fn()
        ok = not want_error
        detail = "loaded" if ok else "LOADED WHEN IT SHOULD HAVE REFUSED"
    except L.ClimateInputError as e:
        ok = want_error and (match is None or match.lower() in str(e).lower())
        detail = f"refused: {str(e).splitlines()[0][:80]}"
    except Exception as e:
        ok = False
        detail = f"WRONG EXCEPTION {type(e).__name__}: {e}"
    results[name] = ok
    print(f"  {'PASS' if ok else 'FAIL'}  {name}\n        {detail}")


def run():
    print("=" * 74)
    print("F08: the climate input graph refuses at ingest")
    print("=" * 74)

    print("\n-- it loads what it should --")
    check("bed loads for solve", lambda: L.load("bed", purpose="solve"),
          want_error=False)
    check("winds load for solve", lambda: L.load("winds", purpose="solve"),
          want_error=False)

    print("\n-- it refuses what it should --")
    check("unknown input has NO default",
          lambda: L.load("l4_ocean_v13", purpose="solve"),
          match="no defaults")
    check("candidate status may not feed a solve",
          lambda: L.load("solver_l4", purpose="solve"),
          match="may not feed")
    check("...but review may see it",
          lambda: L.load("solver_l4", purpose="review"), want_error=False)
    check("B_SEA is contested and will not be handed out",
          lambda: L.constant("B_SEA"), match="unresolved")
    check("L4SRC is forbidden outright",
          lambda: L.constant("L4SRC"), match="forbidden")
    check("an undeclared constant is refused, not defaulted",
          lambda: L.constant("SOME_UNDECLARED_THING"), match="not declared")
    check("a consumer's expected key is checked",
          lambda: L.load("winds", purpose="solve",
                         expect_keys=["psi_full"]),
          match="expected")

    print("\n-- the one that matters: a STALE input --")
    doc, _ = L.load_freeze()
    tmp = Path(tempfile.mkdtemp())
    try:
        fake = json.loads(json.dumps(doc))
        for e in fake["entries"]:
            if e["name"] == "bed":
                e["sha256"] = "0" * 64        # pretend the bed changed
        fp = tmp / "fake_freeze.json"
        fp.write_text(json.dumps(fake), encoding="utf-8")
        check("a changed input is a REFUSAL, not a warning",
              lambda: L.load("bed", purpose="solve", freeze_path=fp),
              match="stale")
        check("a missing freeze is a refusal",
              lambda: L.load("bed", freeze_path=tmp / "nope.json"),
              match="no climate-stage freeze")
        # R66-6: the experiment purpose
        exp = json.loads(json.dumps(doc))
        exp["id"] = "fixture_exp_ridge"
        for e in exp["entries"]:
            if e["name"] == "bed":
                e["status"] = "experiment"
        fe = tmp / "fixture_exp_ridge.json"
        fe.write_text(json.dumps(exp), encoding="utf-8")
        check("an 'experiment' input is REFUSED for a solve",
              lambda: L.load("bed", purpose="solve", freeze_path=fe),
              match="may not feed")
        check("...and admitted for an experiment from an _exp_ freeze",
              lambda: L.load("bed", purpose="experiment", freeze_path=fe),
              want_error=False)
        check("purpose='experiment' on a PRODUCTION freeze is refused",
              lambda: L.load("bed", purpose="experiment"),
              match="requires an experiment freeze")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("\n-- the provenance block a producer must embed --")
    prov = L.provenance()
    print(f"  freeze {prov['freeze_id']} sha {prov['freeze_sha256'][:16]}...")
    for k, v in prov["inputs"].items():
        print(f"    {k:20s} {v['version']:14s} {v['status']:10s} "
              f"{v['sha256'][:12]}")
    results["provenance_block"] = len(prov["inputs"]) >= 9

    print("\n" + "=" * 74)
    bad = [k for k, v in results.items() if not v]
    for k, v in results.items():
        print(f"  {'PASS' if v else 'FAIL'}  {k}")
    print("=" * 74)
    print("ALL GREEN" if not bad else f"FAILURES: {bad}")
    return results


if __name__ == "__main__":
    run()
