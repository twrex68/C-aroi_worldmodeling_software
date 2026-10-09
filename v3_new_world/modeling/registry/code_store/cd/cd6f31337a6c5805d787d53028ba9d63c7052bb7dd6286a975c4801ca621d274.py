"""agent_H2 (copied from agent_H/dryplan.py, adapted to v33): the driver's own tile planning on a FULL sheet WITHOUT growing
(read-only; no output folder is written). The installed driver is imported as a module and run in-process with --workers 1;
its _tile_job is replaced by a stub that records the job and returns a dummy ledger row, so everything up to the tile list
(the setup, the region kinds, v21's uplift, v32's part 1, v33's isotropic plan and the per-tile signatures) is the driver's
own code; the run then fails at the tile read-back (no checkpoint was written) and nothing is saved.
python dryplan.py PRESET ISO WORKDIR [DRIVER] [extra driver args ...]   (WORKDIR: an empty scratch folder)"""
import json
import sys
from pathlib import Path

AG = Path(__file__).resolve().parent
SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCRIPTS)); sys.path.insert(0, str(AG))
import os  # noqa: E402

os.chdir(SCRIPTS)
from run_win import COMMON, PRESETS  # noqa: E402


def main():
    preset, iso, work = sys.argv[1], sys.argv[2], sys.argv[3]
    drv = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4].startswith("l3_") else "l3_mountain_lem_v33"
    extra = sys.argv[5:] if len(sys.argv) > 4 and sys.argv[4].startswith("l3_") else sys.argv[4:]
    slug, field, sheet = PRESETS[preset]
    import importlib
    D = importlib.import_module(drv)
    rows = []

    def stub(job):
        y0, y1, x0, x1 = job['bbox']; sig = job['sig']
        inv = job.get('iso33')
        rows.append(dict(tile=int(job['ti']), bbox=[int(y0), int(y1), int(x0), int(x1)], bbox_px=int((y1 - y0) * (x1 - x0)), own_px=int(job['own'].sum()),
                         n_steps=int(job.get('n_steps', 0)), no_stop=bool(job.get('no_stop', False)),
                         iso33=({k: inv[k] for k in ('fiso', 'axis', 'mode', 'native_hw', 'model_hw')} if inv else None),
                         suffixes=[k for k in ('|ps20:', '|rk25:', '|fd29:', '|sc31:', '|hh32:', '|iso33:') if k in sig]))
        return dict(tile=int(job['ti']), own_px=0, tile_px=0, steps=0, seconds=0.0)
    D._tile_job = stub
    out = AG / "dry_out_never_written" / f"{preset}_{iso}"
    common = [a if a != "4" else "1" for a in COMMON]          # --workers 1 (in-process)
    sys.argv = [drv + ".py", "--slug", slug, "--field", field, "--out", str(out), "--work", work, "--iso-mode", iso] + common + sheet + extra + ["--tag", "agentH2_dry"]
    try:
        D.main()
    except Exception as e:  # noqa: BLE001  (the read-back of the never-written checkpoints fails: expected)
        print("dry stop:", type(e).__name__, str(e)[:200], flush=True)
    print("DRY_TILES " + json.dumps(rows), flush=True)
    assert not out.exists(), "the dry run must not write an output folder"


if __name__ == "__main__":
    main()
