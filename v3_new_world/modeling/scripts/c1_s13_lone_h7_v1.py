#!/usr/bin/env python3
"""Independent saved-surface H7 shape assessment; never edits elevation.

REUSE CHECK (24 October 2026): searched code_inventory.csv, generation
registry, scripts and current LP handoffs for lone shape, depression and moat.
Closest assets: l3_mountain_lem_v50.lone_checks computes the existing depth
screen and is imported here; it cannot inspect a later final surface without
rerunning Stage D. c1_s13_moat_check_v1/lib_moat_v1 check H13 exterior stamp
rings under proposed settings, not all H7 lone footprints. The final-surface
c1_terrain_routing_qa_v4 checks basin drainage, not lone identity or H7 shape,
and its whole hydrology pass is unnecessary for a bounded shape assessment.
This small QA command adds the missing saved-file evidence decision, not a
second terrain producer or a replacement depth algorithm.

R100-5 and the author's 24 October rulings: reject artificial forms; accept
unlabelled natural forms only with converging evidence; unresolved is a hold.
The report is a SHAPE assessment only. One-summit, height and prominence are
separate H7 conditions. Zero lones means inapplicable, never green.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

import l3_mountain_lem_v50 as LEM
from s13_complete_v1 import _atomic_write_json, sha256_file

SCHEMA = "cearoi_h7_saved_shape_v1"
EVIDENCE_SCHEMA = "cearoi_h7_converging_evidence_v1"
FORMS = {"cirque", "true_sink", "volcanic_crater", "natural_valley"}
EVIDENCE_KINDS = {"geology", "snowline", "drainage", "relief", "author_control"}


def _class_array(path, key, window):
    src = np.load(path)
    if isinstance(src, np.lib.npyio.NpzFile):
        arr = src[key]
        src.close()
    else:
        arr = src
    y, x, h, w = window
    if arr.shape == (h, w):
        return np.asarray(arr)
    if arr.ndim != 2 or y + h > arr.shape[0] or x + w > arr.shape[1]:
        raise ValueError("class source cannot cover the saved Stage D window")
    return np.asarray(arr[y:y+h, x:x+w])


def _evidence_records(path, hashes, slug):
    if path is None:
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema") != EVIDENCE_SCHEMA or data.get("slug") != slug:
        raise ValueError("wrong evidence schema or sheet")
    if data.get("inputs") != hashes:
        raise ValueError("evidence is not pinned to these saved inputs")
    rows = data.get("decisions")
    if not isinstance(rows, list):
        raise ValueError("evidence decisions must be a list")
    out = {}
    for row in rows:
        i = row.get("lone")
        if not isinstance(i, int) or i < 1 or i in out:
            raise ValueError("invalid or repeated lone ID in evidence")
        state = row.get("classification")
        if state not in {"natural_verified", "artificial"}:
            raise ValueError("evidence classification must be natural_verified or artificial")
        if not str(row.get("reviewer", "")).strip():
            raise ValueError("evidence decision has no reviewer")
        ev = row.get("evidence")
        if not isinstance(ev, list) or not ev:
            raise ValueError("evidence decision has no citations")
        kinds = set()
        for item in ev:
            if not isinstance(item, dict) or item.get("kind") not in EVIDENCE_KINDS:
                raise ValueError("unknown evidence kind")
            if not str(item.get("source", "")).strip() or not str(item.get("observation", "")).strip():
                raise ValueError("evidence needs a source and observation")
            kinds.add(item["kind"])
        if state == "natural_verified":
            form = row.get("form")
            if form not in FORMS or "relief" not in kinds or "drainage" not in kinds:
                raise ValueError("natural form needs type, relief and drainage evidence")
            if form == "cirque" and not ({"snowline", "author_control"} & kinds):
                raise ValueError("cirque needs snowline or author control")
            if form in {"true_sink", "volcanic_crater"} and not ({"geology", "author_control"} & kinds):
                raise ValueError("sink or volcanic crater needs geology or author control")
            if len(kinds) < 3:
                raise ValueError("natural form needs three independent evidence kinds")
        out[i] = row
    return out


def assess(slug, stage_report, class_source, class_key, domain_path, heights_path, evidence_path=None):
    saved = json.loads(stage_report.read_text(encoding="utf-8"))
    if saved.get("slug") != slug or not isinstance(saved.get("window"), list):
        raise ValueError("Stage D report sheet/window mismatch")
    window = [int(v) for v in saved["window"]]
    if len(window) != 4 or min(window[:2]) < 0 or min(window[2:]) <= 0:
        raise ValueError("invalid Stage D window")
    y0, x0, h, w = window
    expected_parent = saved.get("field") if class_key == "source_cls" else saved.get("partition") if class_key == "cls" else None
    if not expected_parent or class_source.parent.name != Path(expected_parent).name:
        raise ValueError("class source does not match the Stage D field/partition")
    if domain_path.parent != stage_report.parent:
        raise ValueError("domain is not from the Stage D report directory")
    z = np.load(heights_path)
    dom = np.load(domain_path)
    if z.shape != (h, w) or dom.shape != (h, w) or dom.dtype != np.bool_:
        raise ValueError("saved final heights/domain shape or dtype mismatch")
    cls = _class_array(class_source, class_key, window)
    if cls.shape != (h, w):
        raise ValueError("class shape mismatch")
    if not np.isfinite(z[cls == 5]).all():
        raise ValueError("nonfinite final lone heights")
    rows = saved.get("lone_prominence_v19", {}).get("all_rows")
    if not isinstance(rows, list):
        raise ValueError("Stage D report has no all-lones rows")
    by_id = {r.get("lone"): r for r in rows}
    if len(by_id) != len(rows):
        raise ValueError("repeated Stage D lone ID")
    hashes = {"stage_report_sha256": sha256_file(stage_report),
              "class_source_sha256": sha256_file(class_source),
              "domain_sha256": sha256_file(domain_path),
              "heights_sha256": sha256_file(heights_path)}
    decisions = _evidence_records(evidence_path, hashes, slug)
    lab, n = ndimage.label(cls == 5, LEM.S8_)
    if set(by_id) != set(range(1, n + 1)) or not set(decisions).issubset(by_id):
        raise ValueError("saved lone identities do not match class components")
    # lone_checks uses dyk/dxk only for prominence and equivalent-radius values.
    # This report intentionally discards those fields: the closed-depth/spike
    # screen is cell/height based, and a scalar step cannot represent a sheet's
    # anisotropic physical geometry for any later morphology assessment.
    step = float(saved["step_km"])
    out = []
    counts = {k: 0 for k in ("clear", "speck_exempt", "natural_verified", "artificial", "unresolved")}
    for i, sll in enumerate(ndimage.find_objects(lab), 1):
        ck = LEM.lone_checks(z, z, cls, lab, i, sll, 2, step, step, dom=dom)
        old = by_id[i]
        if ck["px"] != old["px"]:
            raise ValueError(f"lone {i} footprint size changed")
        sy, sx = int(old["y"]) - y0, int(old["x"]) - x0
        if not (0 <= sy < h and 0 <= sx < w and lab[sy, sx] == i):
            raise ValueError(f"lone {i} Stage D summit is outside its saved footprint")
        decision = decisions.get(i)
        if ck["px"] < LEM.LONE_SMALL_PX:
            state = "speck_exempt"
        elif ck["spike"]:
            state = "artificial"
        elif ck["shape_ok_dom"]:
            state = "clear"
        elif decision is None:
            state = "unresolved"
        else:
            state = decision["classification"]
        if decision and state in {"clear", "speck_exempt"}:
            raise ValueError(f"lone {i} has unnecessary or inapplicable evidence decision")
        if decision and ck["spike"] and decision["classification"] != "artificial":
            raise ValueError(f"lone {i} has forbidden single-cell spike")
        counts[state] += 1
        out.append({"lone": i, "global_summit_yx": [y0 + ck["y"], x0 + ck["x"]],
                    "px": ck["px"], "screen": {k: ck[k] for k in
                    ("spike", "spike_m", "crater_dom_m", "moat_dom_m", "shape_ok_dom")},
                    "state": state, "form": decision.get("form") if decision else None,
                    "evidence": decision.get("evidence") if decision else None})
    # A clear depth screen is not proof that no shallower artificial form exists;
    # the H7 morphology/reference review has not yet been qualified.
    status = "inapplicable" if n == 0 else "screen_clear" if counts["artificial"] == counts["unresolved"] == 0 else "hold"
    return {"schema": SCHEMA, "slug": slug, "window": window, "inputs": hashes,
            "evidence_sha256": sha256_file(evidence_path) if evidence_path else None,
            "shape_status": status, "h7_acceptance_status": "not_assessed",
            "scope": "final-surface Stage D domain depth/spike screen only",
            "height_and_prominence_status": "not_assessed", "counts": counts, "lones": out}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--stage-report", type=Path, required=True)
    ap.add_argument("--class-source", type=Path, required=True)
    ap.add_argument("--class-key", default="cls")
    ap.add_argument("--domain", type=Path, required=True)
    ap.add_argument("--heights", type=Path, required=True)
    ap.add_argument("--evidence", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    if a.out.exists():
        raise SystemExit(f"REFUSED: output exists: {a.out}")
    result = assess(a.slug, a.stage_report, a.class_source, a.class_key,
                    a.domain, a.heights, a.evidence)
    _atomic_write_json(a.out / "report.json", result)
    print(json.dumps({"shape_status": result["shape_status"], "counts": result["counts"],
                      "report": str(a.out / "report.json")}, sort_keys=True))


if __name__ == "__main__":
    main()
