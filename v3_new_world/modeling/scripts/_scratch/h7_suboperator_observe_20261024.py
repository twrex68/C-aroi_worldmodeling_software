# REUSE CHECK: Searched inventory, Stage D v52, erosion v6/v7 and H7 v4.
# Observe existing Python boundaries for one approved diagnostic; no kernel,
# erosion equation, producer, runner, or persistent engine import is replaced.
"""Hash-pinned, one-use observer for the approved five-step LP H7 window."""
import hashlib
import inspect
import json
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]
SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
import cearoi_erosion_v7 as ROUTING  # noqa: E402
import l3_mountain_lem_v52 as STAGE_D  # noqa: E402
EXPECTED = {
    "v3_new_world/modeling/scripts/cearoi_erosion_v6.py": "95dfa364bd96bc515627f611f47b3bb9ff8e58b03509bfeb7ee62a80b86d5ce1",
    "v3_new_world/modeling/scripts/cearoi_erosion_v7.py": "7378a9775ebddc2dea72410d3164f73f49e570eaef1cd172dd2fd3c1211b536b",
    "v3_new_world/modeling/scripts/l3_mountain_lem_v52.py": "2e458d58858b906efc1ee0ff68dbf4288a75983d2f8d3202d7e9a27458801d75",
    "v3_new_world/modeling/intermediates/rf1/uplift_field_20261024_lp_h7_crop_v34/lp_uplift_field.npz": "69b937953063eae9d46687d47991fd92d37b1b8b16926556e2e6ea49144e4478",
}
BASE = ROOT / "v3_new_world/modeling/intermediates/rf1"
FIELD = BASE / "uplift_field_20261024_lp_h7_crop_v34"
OUT = BASE / "mountain_lem_20261024_lp_h7_suboperator_v52"
WORK = BASE / "_work_mountain_lem_20261024_lp_h7_suboperator_v52"
TRACE = BASE / "h7_suboperator_trace_20261024_lp_g53_v1/trace.npz"
BOUNDARIES = {
    "ts = time.perf_counter()": "model_start",
    'zf = fill_epsilon(z64, seeds, p["eps"], dfac, wrap_x)': "post_uplift",
    "eroded_vol = (z_before - z64.ravel()) * cell_area": "post_incise",
    "diffuse_volume(z64, prot, gyy, gxy, gyx, gxx, cell_area, d_f, p[\"Sc\"], p[\"dt\"], n_sub, wrap_x)": "post_sediment",
    "at_ceiling = 0": "post_diffusion",
    "pits = local_minima(z64, wrap_x).astype(bool).ravel() & ~seeds_flat": "post_ceiling",
}
def main():
    for rel, expected in EXPECTED.items():
        with (ROOT / rel).open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != expected:
            raise SystemExit(f"REFUSED observer: changed source {rel}")
    if OUT.exists() or WORK.exists() or TRACE.parent.exists():
        raise SystemExit("REFUSED observer: generation/work/trace path exists")
    source, first = inspect.getsourcelines(ROUTING.E6.erode)
    stripped = [line.strip() for line in source]
    anchors = {}
    for statement, stage in BOUNDARIES.items():
        if stripped.count(statement) != 1:
            raise SystemExit(f"REFUSED observer: engine anchor changed: {stage}")
        anchors[first + stripped.index(statement)] = stage
    observations, calls = [], []

    def local_trace(frame, event, arg):
        if event == "line" and frame.f_lineno in anchors:
            stage = anchors[frame.f_lineno]
            step = int(frame.f_locals["si"]) + 1
            if stage != "model_start" or step == 1:
                observations.append((0 if stage == "model_start" else step, stage,
                                     np.array(frame.f_locals["z64"], dtype=np.float64, copy=True)))
        return local_trace

    def global_trace(frame, event, arg):
        if event == "call" and frame.f_code is ROUTING.E6.erode.__code__:
            calls.append(True)
            return local_trace
        return None

    argv = [str(SCRIPTS / "l3_mountain_lem_v52.py"), "--slug", "lp", "--field", str(FIELD),
            "--out", str(OUT), "--work", str(WORK), "--window", "1592", "4400", "192", "192",
            "--max-steps", "5", "--workers", "1", "--tag", "lp_h7_suboperator_v52_20261024",
            "--upland-mode", "transient", "--upl-t", "2:25,3:12", "--upland-steps", "300",
            "--family-rough", "--family-rough-v", "2", "--plateau-hill-ceiling", "--plateau-hill-base-fit",
            "--pass-saddles", "--lone-prominence", "--upland-u-headroom", "--upland-peak-fit",
            "--region-kinds", str(BASE / "rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json"),
            "--region-kind-set", "hill and valley:0.35:50,rolling:0.35:50,raised ridge and hill:0.55:35,canyon and hill:0.55:35",
            "--hill-headroom", "margin=150;sloc=30", "--fit-texture-preserve", "--ftp-guard",
            "--pit-trace-point", "F:1646:4542", "--pit-trace-point", "R:1658:4549"]
    prior = sys.argv
    sys.argv = argv
    sys.settrace(global_trace)
    try:
        STAGE_D.main()
    finally:
        sys.settrace(None)
        sys.argv = prior
    expected_order = [(0, "model_start")] + [(step, stage) for step in range(1, 6)
        for stage in ("post_uplift", "post_incise", "post_sediment", "post_diffusion", "post_ceiling")]
    if len(calls) != 1 or [(s, name) for s, name, _ in observations] != expected_order:
        raise SystemExit("REFUSED observer: incomplete or unordered engine capture")
    metadata = dict(source_sha256=EXPECTED, window_yxhw=[1592, 4400, 192, 192],
                    grid="isotropic Stage D engine, before native resampling", calls=len(calls))
    TRACE.parent.mkdir(parents=True)
    STAGE_D._publish_durable_v50(TRACE, lambda stream: np.savez_compressed(
        stream, z=np.stack([z for _, _, z in observations]),
        step=np.array([s for s, _, _ in observations], np.int16),
        stage=np.array([name for _, name, _ in observations]), metadata=json.dumps(metadata)))
    print("H7 suboperator observations:", len(observations), "->", TRACE, flush=True)
if __name__ == "__main__":
    main()
