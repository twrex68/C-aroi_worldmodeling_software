"""Failure-closed H7 gate fixtures using synthetic arrays, not terrain output.

REUSE CHECK: tests the saved-surface c1_s13_lone_h7_v1 wrapper and its
imported v50 lone_checks; no duplicate terrain or depression implementation.
"""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy import ndimage

import c1_s13_lone_h7_v1 as gate
import l3_mountain_lem_v50 as lem
from s13_complete_v1 import sha256_file


def expect_value_error(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("expected a closed failure")


with TemporaryDirectory() as td:
    root = Path(td)
    part = root / "partition_toy"
    stage = root / "stage_toy"
    part.mkdir(); stage.mkdir()
    yy, xx = np.indices((41, 41))
    rr = np.hypot(yy - 20, xx - 20)
    cls = np.full((41, 41), 12, np.uint8)
    cls[rr <= 8] = 5
    z = (1000 + 300 * np.exp(-(rr / 6) ** 2)).astype(np.float32)
    z[20, 20] -= 250  # a closed, circular synthetic pit; physical identity unassigned
    domain = np.ones_like(cls, bool)
    cp = part / "toy_partition.npy"
    hp = root / "final.npy"
    dp = stage / "toy_lem_domain.npy"
    np.save(cp, cls); np.save(hp, z); np.save(dp, domain)
    lab, n = ndimage.label(cls == 5, lem.S8_)
    assert n == 1
    row = lem.lone_checks(z, z, cls, lab, 1, ndimage.find_objects(lab)[0], 2, 2.0, 2.0, dom=domain)
    assert not row["shape_ok_dom"] and not row["spike"]
    rp = stage / "report.json"
    rp.write_text(json.dumps({"slug": "toy", "window": [0, 0, 41, 41],
                              "partition": part.name, "field": "unused", "step_km": 2.0,
                              "lone_prominence_v19": {"all_rows": [row]}}), encoding="utf-8")

    def run(evidence=None):
        return gate.assess("toy", rp, cp, "cls", dp, hp, evidence)

    assert run()["counts"]["unresolved"] == 1
    hashes = {"stage_report_sha256": sha256_file(rp), "class_source_sha256": sha256_file(cp),
              "domain_sha256": sha256_file(dp), "heights_sha256": sha256_file(hp)}
    evidence = root / "evidence.json"
    record = {"schema": gate.EVIDENCE_SCHEMA, "slug": "toy", "inputs": hashes.copy(),
              "decisions": [{"lone": 1, "classification": "natural_verified",
                             "form": "volcanic_crater", "reviewer": "synthetic fixture only",
                             "evidence": [{"kind": kind, "source": f"fixture:{kind}",
                                           "observation": "test input"}
                                          for kind in ("geology", "drainage", "relief")]}]}
    evidence.write_text(json.dumps(record), encoding="utf-8")
    assert run(evidence)["shape_status"] == "screen_clear"
    assert run(evidence)["h7_acceptance_status"] == "not_assessed"
    record["inputs"]["heights_sha256"] = "wrong"
    evidence.write_text(json.dumps(record), encoding="utf-8")
    expect_value_error(lambda: run(evidence))
    record["inputs"] = hashes.copy()
    record["decisions"][0]["evidence"] = record["decisions"][0]["evidence"][:2]
    evidence.write_text(json.dumps(record), encoding="utf-8")
    expect_value_error(lambda: run(evidence))
    record["decisions"][0] = {"lone": 1, "classification": "artificial",
                               "reviewer": "synthetic fixture only", "evidence":
                               [{"kind": "relief", "source": "fixture", "observation": "pit"}]}
    evidence.write_text(json.dumps(record), encoding="utf-8")
    assert run(evidence)["counts"]["artificial"] == 1
    expect_value_error(lambda: gate.assess("toy", rp, cp, "source_cls", dp, hp))
    shallow = z.copy()
    shallow[20, 20] = shallow[20, 19] - 3.0  # artificial but below the legacy depth threshold
    np.save(hp, shallow)
    assert gate.assess("toy", rp, cp, "cls", dp, hp)["shape_status"] == "screen_clear"
    assert gate.assess("toy", rp, cp, "cls", dp, hp)["h7_acceptance_status"] == "not_assessed"
    part0 = root / "partition_empty"
    stage0 = root / "stage_empty"
    part0.mkdir(); stage0.mkdir()
    cp0 = part0 / "empty_partition.npy"
    dp0 = stage0 / "empty_lem_domain.npy"
    rp0 = stage0 / "report.json"
    np.save(cp0, np.full_like(cls, 12)); np.save(dp0, domain)
    rp0.write_text(json.dumps({"slug": "toy", "window": [0, 0, 41, 41],
                               "partition": part0.name, "field": "unused", "step_km": 2.0,
                               "lone_prominence_v19": {"all_rows": []}}), encoding="utf-8")
    assert gate.assess("toy", rp0, cp0, "cls", dp0, hp)["shape_status"] == "inapplicable"
print("H7 saved-file gate fixtures passed: unresolved, cited natural, stale pin, missing evidence, artificial, shallow artificial screen-only, wrong class source, zero-lone inapplicable")
