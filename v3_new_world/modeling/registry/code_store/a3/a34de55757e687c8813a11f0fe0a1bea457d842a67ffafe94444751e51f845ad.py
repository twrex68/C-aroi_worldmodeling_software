"""agent_A2 scratch: the final v20c (A6, domain-only shape gate) against draft 3 (superseded_d3/): surfaces bit-exact? report
differences other than the new A6 keys?"""
import json
from pathlib import Path

import numpy as np

from null_check import diff_keys, strip

NEW = {"crater_dom_m", "moat_dom_m", "shape_ok_dom", "held_dep_px", "held_dep_over_limit_px", "held_deepest_yx", "held_deepest_m",
       "held_deepest_cls", "held_depressions", "shape_gate_measure"}


def drop(o):
    if isinstance(o, dict):
        return {k: drop(v) for k, v in o.items() if k not in NEW and k != "shape_split_v22"}
    if isinstance(o, list):
        return [drop(v) for v in o]
    return o


for w in ("W1", "W2", "W3"):
    a = Path("superseded_d3") / w / "v20c_lp"; b = Path(w) / "v20c_lp"
    eq = {n: bool(np.array_equal(np.load(a / f"ela_tarem_{n}.npy"), np.load(b / f"ela_tarem_{n}.npy"))) for n in ("lem", "lem_raw", "lem_start", "lem_domain")}
    ra = drop(strip(json.loads((a / "report.json").read_text(encoding="utf-8"))))
    rb = drop(strip(json.loads((b / "report.json").read_text(encoding="utf-8"))))
    old_split = "shape_split_v22" in (a / "report.json").read_text(encoding="utf-8")
    d = diff_keys(ra, rb)
    print(f"{w}: arrays vs draft 3 {eq}; report differences beyond the new keys (and the dropped shape_split_v22, present in draft 3: {old_split}): {d if d else 'none'}")
