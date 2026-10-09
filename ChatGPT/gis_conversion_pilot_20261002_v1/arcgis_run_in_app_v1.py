"""Run the preserved pilot reader checks in ArcGIS Pro's Python window."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import runpy
import sys
import traceback

import arcpy


def main():
    root = Path(__file__).resolve().parent
    work = root / "arcgis_pro_20261003_v1"
    harness = root / "arcgis_validate_v1.py"
    session_file = work / "IN_APP_SESSION_V1.json"
    report = work / "ARCGIS_ENGINE_VALIDATION.json"
    if report.exists() or (work / "ENGINE_PROGRESS.json").exists():
        raise FileExistsError("Existing validation evidence found; preserve it before a versioned rerun.")

    # CURRENT is available only within ArcGIS Pro; fail before reserving a run otherwise.
    project = arcpy.mp.ArcGISProject("CURRENT")
    session = {
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "execution_mode": "inside_arcgis_pro",
        "python_executable": sys.executable,
        "product_info": arcpy.ProductInfo(),
        "install": arcpy.GetInstallInfo(),
        "harness": str(harness),
        "harness_sha256": hashlib.sha256(harness.read_bytes()).hexdigest(),
        "status": "running",
        "visual_checks": "not_run",
    }
    del project
    with session_file.open("x", encoding="utf-8") as handle:
        json.dump(session, handle, indent=2)
    try:
        # The old harness changes these settings; restore the user's values on exit.
        with arcpy.EnvManager(
            overwriteOutput=False,
            addOutputsToMap=False,
            workspace=str(work),
            scratchWorkspace=str(work),
            resamplingMethod="NEAREST",
        ):
            runpy.run_path(str(harness), run_name="__main__")
        session["status"] = "completed"
        session["engine_checks_passed"] = json.loads(
            report.read_text(encoding="utf-8")
        )["all_engine_checks_passed"]
    except BaseException:
        session["status"] = "failed"
        session["traceback"] = traceback.format_exc()
        raise
    finally:
        session["finished_utc"] = datetime.now(timezone.utc).isoformat()
        session_file.write_text(json.dumps(session, indent=2), encoding="utf-8")
        print("ArcGIS pilot session record:", session_file)


if __name__ == "__main__":
    main()
