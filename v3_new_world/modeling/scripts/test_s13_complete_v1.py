"""
test_s13_complete_v1.py -- proof cases a..h for s13_complete_v1 (Cëaroi S13 W0.5 proof 4).

Pure scratch proof: every scratch product lives under ./_scratch (removed and
recreated each run). No project file is touched. Run with: python test_s13_complete_v1.py
Every case prints PASS/FAIL and its reason list; a summary table prints at the end.
"""
import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s13_complete_v1 as sc

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / "_scratch"

RESULTS = []  # (case_id, description, passed: bool, reasons/notes: list[str])


def record(case_id, desc, passed, notes):
    RESULTS.append((case_id, desc, passed, list(notes)))
    tag = "PASS" if passed else "FAIL"
    print(f"[{tag}] {case_id}: {desc}")
    for n in notes:
        print(f"       - {n}")


def fresh_dir(name):
    d = SCRATCH / name
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    return d


def make_npy(path, seed):
    rng = np.random.default_rng(seed)
    np.save(path, rng.random((8, 8), dtype=np.float64))


def make_json(path, payload):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f)


# --------------------------------------------------------------------------- case a
def case_a():
    d = fresh_dir("a_empty")
    ok, reasons = sc.stage_reusable(d)
    passed = (ok is False) and len(reasons) >= 1
    record("a", "empty output directory (no COMPLETE.json) -> not reusable", passed, reasons)


# --------------------------------------------------------------------------- case b
def case_b():
    d = fresh_dir("b_partial")
    out1, out2, out3 = d / "out1.npy", d / "out2.npy", d / "out3.json"
    make_npy(out1, 1)
    make_npy(out2, 2)
    make_json(out3, {"k": 1})
    output_hashes = {n.name: sc.sha256_file(n) for n in (out1, out2, out3)}
    sc.write_complete(
        d, generation_id="gen_b", status="COMPLETE",
        input_hashes={}, code_hashes={}, parameters={}, seeds=1,
        output_hashes=output_hashes, shapes={}, completed_stages=["stageX"],
        dependency_bundle={}, acceptance_state="REVIEW_PENDING",
        gates={"g1": True},
    )
    out2.unlink()  # delete one named output -> partial result
    ok, reasons = sc.stage_reusable(d)
    names_a_reason_mentions_out2 = any("out2.npy" in r for r in reasons)
    passed = (ok is False) and names_a_reason_mentions_out2
    record("b", "partial result (one of 3 named outputs deleted) -> not reusable, names the file",
           passed, reasons)


# --------------------------------------------------------------------------- case c
def case_c():
    d = fresh_dir("c_stale_input")
    inp = d / "input1.txt"
    inp.write_text("version 1", encoding="utf-8")
    h_at_write = sc.sha256_file(inp)
    sc.write_complete(
        d, generation_id="gen_c", status="COMPLETE",
        input_hashes={"input1": h_at_write}, code_hashes={}, parameters={}, seeds=1,
        output_hashes={}, shapes={}, completed_stages=["stageX"],
        dependency_bundle={}, acceptance_state="REVIEW_PENDING",
        gates={"g1": True},
    )
    inp.write_text("version 2 -- changed after COMPLETE.json was written", encoding="utf-8")
    h_now = sc.sha256_file(inp)
    ok, reasons = sc.stage_reusable(d, current_input_hashes={"input1": h_now}, current_code_hashes={})
    passed = (ok is False) and any("input1" in r and "stale" in r for r in reasons)
    record("c", "stale input hash (input changed after COMPLETE was written) -> not reusable",
           passed, reasons)


# --------------------------------------------------------------------------- case d
def case_d():
    d = fresh_dir("d_red_gate")
    sc.write_complete(
        d, generation_id="gen_d", status="COMPLETE",
        input_hashes={}, code_hashes={}, parameters={}, seeds=1,
        output_hashes={}, shapes={}, completed_stages=["stageX"],
        dependency_bundle={}, acceptance_state="REVIEW_PENDING",
        gates={"g1": True, "g2": False},
    )
    reusable, reasons_r = sc.stage_reusable(d)
    ok, reasons_v = sc.validate_complete(d, {}, {})
    # "promotable" has no dedicated API in this proof; a record only validate_complete
    # (and therefore stage_reusable) accepts as ok is the one this chain would promote.
    # Both must agree it is red.
    passed = (reusable is False) and (ok is False) and any("g2" in r for r in reasons_v)
    record("d", "red gate (gates={'g2': False}) -> not reusable AND not promotable (ok=False)",
           passed, reasons_v)


# --------------------------------------------------------------------------- case e
def case_e():
    d = fresh_dir("e_green")
    inp = d / "input1.txt"
    inp.write_text("stable input", encoding="utf-8")
    h_in = sc.sha256_file(inp)
    code = d / "producer_vX.py"
    code.write_text("# stand-in for a producer script\n", encoding="utf-8")
    h_code = sc.sha256_file(code)
    out1 = d / "out1.npy"
    make_npy(out1, 42)
    sc.write_complete(
        d, generation_id="gen_e", status="COMPLETE",
        input_hashes={"input1": h_in}, code_hashes={"producer": h_code},
        parameters={"p": 1}, seeds=42,
        output_hashes={"out1.npy": sc.sha256_file(out1)}, shapes={"out1.npy": [8, 8]},
        completed_stages=["stageX"], dependency_bundle={}, acceptance_state="REVIEW_PENDING",
        gates={"g1": True, "g2": True},
    )
    ok, reasons = sc.stage_reusable(d, current_input_hashes={"input1": h_in},
                                     current_code_hashes={"producer": h_code})
    passed = (ok is True) and (reasons == [])
    record("e", "green record, nothing changed -> reusable", passed, reasons)


# --------------------------------------------------------------------------- case f
def case_f():
    # f1: .tmp present, no COMPLETE.json (crash mid-write)
    d1 = fresh_dir("f1_tmp_only")
    (d1 / (sc.COMPLETE_NAME + sc.TMP_SUFFIX)).write_text('{"status": "CO', encoding="utf-8")
    ok1, reasons1 = sc.stage_reusable(d1)
    passed1 = (ok1 is False) and any("tmp" in r for r in reasons1)
    record("f1", "crash sim: COMPLETE.json.tmp present, no COMPLETE.json -> not reusable",
           passed1, reasons1)

    # f2: COMPLETE.json truncated mid-file (garbage half-JSON) -> no exception escapes
    d2 = fresh_dir("f2_truncated")
    (d2 / sc.COMPLETE_NAME).write_text('{"schema": "cearoi_complete_v1", "status": "COMP',
                                        encoding="utf-8")
    exc = None
    try:
        ok2, reasons2 = sc.stage_reusable(d2)
    except Exception as e:  # noqa: BLE001 -- proving none escapes
        exc = e
        ok2, reasons2 = None, [f"EXCEPTION ESCAPED: {e.__class__.__name__}: {e}"]
    passed2 = (exc is None) and (ok2 is False) and any("corrupt" in r or "unreadable" in r for r in reasons2)
    record("f2", "crash sim: COMPLETE.json truncated mid-file -> not reusable, no exception",
           passed2, reasons2)

    record("f", "(f1 + f2 combined)", passed1 and passed2, [])


# --------------------------------------------------------------------------- case g
def case_g():
    cases = [
        ("elevation", "g_elev"),
        ("water_mask", "g_water"),
        ("vector_ledger", "g_ledger"),
    ]
    all_passed = True
    for member_name, dirname in cases:
        d = fresh_dir(dirname)
        elevation = d / "elevation.npy"
        water_mask = d / "water_mask.npy"
        vector_ledger = d / "vector_ledger.json"
        controls = d / "controls.json"
        make_npy(elevation, 10)
        make_npy(water_mask, 11)
        make_json(vector_ledger, {"features": [1, 2, 3]})
        make_json(controls, {"knob": "a"})
        bundle = {
            "elevation": elevation, "water_mask": water_mask,
            "vector_ledger": vector_ledger, "controls": controls,
        }
        sc.acceptance_stub(d, bundle)

        state0, changed0 = sc.validate_acceptance(d)
        sanity_passed = (state0 == "VALID") and (changed0 == [])

        # edit exactly the one targeted member
        if member_name == "elevation":
            make_npy(elevation, 999)
        elif member_name == "water_mask":
            make_npy(water_mask, 999)
        else:
            make_json(vector_ledger, {"features": [9, 9, 9, 9]})

        state1, changed1 = sc.validate_acceptance(d)
        edit_passed = (state1 == "INVALIDATED") and (changed1 == [member_name])
        passed = sanity_passed and edit_passed
        all_passed = all_passed and passed
        record(f"g[{member_name}]",
               f"acceptance invalidation: editing only '{member_name}' -> INVALIDATED naming exactly it",
               passed, [f"pre-edit: {state0} {changed0}", f"post-edit: {state1} {changed1}"])
    record("g", "(three single-member-edit sub-cases combined)", all_passed, [])


# --------------------------------------------------------------------------- case h
def case_h():
    d = fresh_dir("h_moved_stub")
    make_json(d / sc.MOVED_NAME, {"moved_to": "F:/cold_archive/some_generation", "note": "cold-moved"})

    # The CURRENT chain v3 behaviour, for contrast (c1_s12_medium_chain_v3.py step(),
    # line: `if Path(HERE / out).exists(): print(...); return True` -- 5 lines):
    out = d
    done_under_v3_logic = Path(out).exists()
    if done_under_v3_logic:
        v3_verdict = "SKIP (treated as already done)"
    else:
        v3_verdict = "run"

    reusable, reasons = sc.stage_reusable(d)
    passed = (reusable is False) and (reasons == ["moved"]) and (done_under_v3_logic is True)
    record("h", "location-stub (dir holds only MOVED_TO_F.json) -> stage_reusable=False reason 'moved'; "
                f"chain v3's bare Path(out).exists() would say: {v3_verdict} (WRONG)",
           passed, reasons)


def case_i():
    for label, schema, outputs, gates, needle in (
        ("schema", "unknown-schema", True, True, "schema"),
        ("outputs", sc.SCHEMA_COMPLETE, False, True, "output hashes"),
        ("gates", sc.SCHEMA_COMPLETE, True, False, "completion gates"),
    ):
        d = fresh_dir("i_" + label)
        payload = d / "result.npy"
        make_npy(payload, 7)
        sc.write_complete(
            d, schema=schema, generation_id="gen_i", status="COMPLETE",
            input_hashes={}, code_hashes={}, parameters={}, seeds=7,
            output_hashes={"result.npy": sc.sha256_file(payload)} if outputs else {},
            shapes={}, completed_stages=["stageX"], dependency_bundle={},
            acceptance_state="REVIEW_PENDING", gates={"output_integrity": True} if gates else {},
        )
        ok, reasons = sc.stage_reusable(d)
        record("i_" + label, "malformed completion cannot be reused",
               ok is False and any(needle in reason for reason in reasons), reasons)


def main():
    t0 = time.perf_counter()
    if SCRATCH.exists():
        shutil.rmtree(SCRATCH)
    SCRATCH.mkdir(parents=True)

    case_a()
    case_b()
    case_c()
    case_d()
    case_e()
    case_f()
    case_g()
    case_h()
    case_i()

    elapsed = time.perf_counter() - t0

    print("\n=== SUMMARY ===")
    for case_id, desc, passed, reasons in RESULTS:
        tag = "PASS" if passed else "FAIL"
        print(f"{tag:5s} {case_id:12s} {desc}")
    total = len(RESULTS)
    n_pass = sum(1 for *_, p, _ in RESULTS if p)
    print(f"\n{n_pass}/{total} sub-checks PASS. Elapsed: {elapsed:.4f}s")
    if n_pass != total:
        sys.exit(1)


if __name__ == "__main__":
    main()
