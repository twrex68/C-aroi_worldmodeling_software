"""Fixtures for the no-default district loader (R32 / DT-01, DT-02).

t1: review purpose loads v7 kal_ushar and reports every pending contract.
t2: terrain purpose REFUSES v7 (contracts pending) - the DT-01 gate.
t3: a tampered report (invariant false) is refused for every purpose.
t4: classified-block-with-instance-zero corruption is refused (DT-02).
"""
import copy
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_districts_loader_v1 as L

SLUG = "kal_ushar"


def t1_review_loads_clean():
    r = L.load_districts(SLUG, purpose="review")
    assert r["district"].shape == r["instance"].shape
    assert r["pending"] == dict(instances=[], pairs=0), \
        "v10 chain: kal_ushar fully resolved"
    return f"review ok: {r['report']['n_instances']} instances, 0 pending"


def t2_terrain_refused_while_pending(tmpdir):
    """The DT-01 refusal must still fire for unresolved contracts: tamper
    a copy back to pending."""
    def mutate(rep, z):
        rep["instances"][0]["contract_status"] = "pending"
        rep["instances"][0]["physical_parameters"] = None
    g = _tampered(tmpdir, mutate)
    try:
        L.load_districts(SLUG, generation=g, purpose="terrain")
    except L.DistrictContractError as e:
        assert "pending" in str(e)
        return "terrain purpose refused for pending contracts (DT-01)"
    raise AssertionError("terrain purpose must refuse pending contracts")


def _tampered(tmpdir, mutate):
    src = L.GENERATIONS["v10"]
    gen = Path(tmpdir)
    rep = json.loads((src / f"{SLUG}_districts.json").read_text(
        encoding="utf-8"))
    z = dict(np.load(src / f"{SLUG}_districts.npz", allow_pickle=False))
    mutate(rep, z)
    np.savez_compressed(gen / f"{SLUG}_districts.npz", **z)
    (gen / f"{SLUG}_districts.json").write_text(json.dumps(rep),
                                                encoding="utf-8")
    L.GENERATIONS["tampered"] = gen
    return "tampered"


def t3_bad_invariant_refused(tmpdir):
    g = _tampered(tmpdir, lambda rep, z:
                  rep["invariants"].update(I1_every_classified_block_instanced
                                           =False))
    try:
        L.load_districts(SLUG, generation=g, purpose="review")
    except L.DistrictContractError as e:
        assert "invariants" in str(e)
        return "false invariant refused"
    raise AssertionError("false invariant must refuse")


def t4_instance_zero_refused(tmpdir):
    def mutate(rep, z):
        inst = z["instance"].copy()
        ys, xs = np.nonzero(z["district"] > 0)
        inst[ys[0], xs[0]] = 0
        z["instance"] = inst
    g = _tampered(tmpdir, mutate)
    try:
        L.load_districts(SLUG, generation=g, purpose="review")
    except L.DistrictContractError as e:
        assert "DT-02" in str(e)
        return "instance-zero corruption refused"
    raise AssertionError("instance zero on classified block must refuse")


def t5_contracts_doc_loads():
    cdoc = L.load_boundary_contracts()
    assert cdoc["n_contracts"] == len(cdoc["contracts"]) == 576
    assert cdoc["n_resolved"] == 576, "v4: ALL contracts resolved (R35-4)"
    assert all(c["status"] == "resolved" for c in cdoc["contracts"])
    return "contracts v4: 576/576 resolved"


def t7_v8_chain_serves_lp_and_falls_back():
    lp = L.load_districts("lp", purpose="review")
    assert "D04" not in lp["report"]["class_counts"], \
        "chain must serve LP from v9/v8 (E008 -> D02, R35-4)"
    rec = next(r for r in lp["records"]
               if r["district_instance_id"] == "LP-E008")
    assert rec["class_id"] == "D02" and "subducting" in rec["note"]
    ku = L.load_districts(SLUG, purpose="review")     # not sparse -> v7
    assert ku["report"]["n_instances"] == 22
    return "LP served from the sparse chain; kal_ushar falls back to v7"


def t8_terrain_gate_open_all_sheets():
    for s in ("lp", SLUG, "polnaria"):
        r = L.load_districts(s, purpose="terrain")     # must NOT raise
        assert all(x["contract_status"] == "resolved"
                   for x in r["records"]), s
    return "terrain gate OPEN on all sheets (v9/v10 resolution)"


def t6_freeze_mismatch_refused(tmpdir):
    src = L.GENERATIONS["v10"] / f"{SLUG}_districts.json"
    rel = str(src.relative_to(L.RF.parents[2]))
    fake = Path(tmpdir) / "freeze.json"
    fake.write_text(json.dumps(dict(files=dict(
        districts_v10={rel: "0" * 64}))), encoding="utf-8")
    old = L.FREEZE
    L.FREEZE = fake
    try:
        L.load_districts(SLUG, purpose="review")
    except L.DistrictContractError as e:
        assert "freeze" in str(e)
        return "post-freeze input drift refused"
    finally:
        L.FREEZE = old
    raise AssertionError("freeze mismatch must refuse")


if __name__ == "__main__":
    import tempfile
    results = [t1_review_loads_clean(),
               t5_contracts_doc_loads(),
               t7_v8_chain_serves_lp_and_falls_back(),
               t8_terrain_gate_open_all_sheets()]
    with tempfile.TemporaryDirectory() as td0:
        results.append(t2_terrain_refused_while_pending(td0))
    with tempfile.TemporaryDirectory() as td1:
        results.append(t3_bad_invariant_refused(td1))
    with tempfile.TemporaryDirectory() as td2:
        results.append(t4_instance_zero_refused(td2))
    with tempfile.TemporaryDirectory() as td3:
        results.append(t6_freeze_mismatch_refused(td3))
    for r in results:
        print("PASS:", r)
    print(f"ALL {len(results)} LOADER FIXTURES GREEN")
