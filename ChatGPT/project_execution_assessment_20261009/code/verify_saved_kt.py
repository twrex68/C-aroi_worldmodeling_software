"""Read-only checks of saved KT evidence; no terrain generation or production edits."""
import hashlib
import json
from pathlib import Path

import numpy as np


PROJECT = Path(__file__).resolve().parents[3]
ASSESSMENT = Path(__file__).resolve().parents[1]
RUN = PROJECT / "v3_new_world/modeling/intermediates/_work_s13_kt_recarve/v10_full_run"
SCRIPTS = PROJECT / "v3_new_world/modeling/scripts"


def sha256(file):
    digest = hashlib.sha256()
    with file.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    report = json.loads((RUN / "report.json").read_text(encoding="utf-8"))
    elevation = np.load(RUN / "kal_torith_glacial.npy", mmap_mode="r")
    candidates = [
        (name, station)
        for name, station in report["v7"]["stations"].items()
        if station["floor_final_dense_m"] < 0 and station["pre_carve_z_m"] > 5
    ]
    samples = []
    for name, station in candidates[:5]:
        samples.append(dict(
            station=name,
            dense_floor_before_pixel_clamp_m=station["floor_final_dense_m"],
            imposed_pixel_floor_m=station["imposed_floor_px_m"],
            final_saved_elevation_m=float(elevation[station["y_local"], station["x_local"]]),
            pre_carve_elevation_m=station["pre_carve_z_m"],
        ))
    files = [
        RUN / "report.json", RUN / "kal_torith_glacial.npy",
        SCRIPTS / "l3_glacial_v10.py",
        SCRIPTS / "c1_s12_medium_chain_v3.py",
        SCRIPTS / "l3_fjord_extension_v1.py",
        SCRIPTS / "_s13_carve/VALIDATION_FULL_RUN_RESULT.json",
        SCRIPTS / "_s13_carve/validate_full_run.py",
        SCRIPTS / "_s13_carve/kt_exhaustive_carve_harness.py",
    ]
    result = dict(
        scope="Saved-array and source inspection only; no solver rerun or final whole-world acceptance.",
        producer=report["producer"], inputs=report["inputs"], window=report["window"],
        array_shape=list(elevation.shape), feature_count=len(report["v7"]["features"]),
        engine_gates=report["gates"], engine_all_green=report["all_green"],
        reported_engine_seconds=report["seconds"],
        negative_dense_floor_at_baseline_land_station_count=len(candidates),
        candidate_stations_with_final_below_sea=sum(
            float(elevation[s["y_local"], s["x_local"]]) < 0 for _, s in candidates
        ),
        samples=samples,
        interpretation="The saved glacial elevation does not realize these negative dense floors. "
                       "The later fjord-opening stage has a separate bed field; end-to-end acceptance "
                       "requires proving the authored controls survive into that field and final water mask.",
        input_sha256={str(file.relative_to(PROJECT)).replace("\\", "/"): sha256(file) for file in files},
    )
    evidence = ASSESSMENT / "evidence/saved_kt_checks.json"
    evidence.parent.mkdir(parents=True, exist_ok=True)
    if evidence.exists():
        raise SystemExit("REFUSED: evidence already exists; preserve it and select a new version.")
    evidence.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "input_sha256"}, indent=2))


if __name__ == "__main__":
    main()
