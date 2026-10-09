"""agent_H: the driver's own tile planning on a FULL sheet WITHOUT growing (read-only; no output folder is written).
The installed driver is imported as a module and run in-process with --workers 1; its _tile_job is replaced by a stub
that raises before the first tile would grow, so everything up to the tile list (the setup, the region kinds, v21's
uplift, v32's part 1 and the per-tile signatures, the 'v32 tiles' / 'tiles to run' prints) is the driver's own code.
python dryplan.py PRESET WORKDIR [extra driver args ...]   (WORKDIR: an empty scratch folder, or a copy of checkpoints)"""
import sys
from pathlib import Path

AG = Path(__file__).resolve().parent
SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCRIPTS)); sys.path.insert(0, str(AG))
import os  # noqa: E402

os.chdir(SCRIPTS)
from run_win import COMMON, PRESETS  # noqa: E402  (run_win's module body needs argv: guarded below)


class DryStop(Exception):
    pass


def main():
    preset, work = sys.argv[1], sys.argv[2]
    extra = sys.argv[3:]
    slug, field, sheet = PRESETS[preset]
    drv = "l3_mountain_lem_v32"
    import importlib
    D = importlib.import_module(drv)

    rows = []

    def stub(job):
        y0, y1, x0, x1 = job['bbox']; sig = job['sig']
        rows.append(dict(tile=int(job['ti']), bbox=[int(y0), int(y1), int(x0), int(x1)], bbox_px=int((y1 - y0) * (x1 - x0)), own_px=int(job['own'].sum()),
                         suffixes=[k for k in ('|ps20:', '|rk25:', '|fd29:', '|sc31:', '|hh32:') if k in sig]))
        return dict(tile=int(job['ti']), own_px=0, tile_px=0, steps=0, seconds=0.0)
    D._tile_job = stub
    out = AG / "dry_out_never_written" / f"{preset}"
    common = [a if a != "4" else "1" for a in COMMON]          # --workers 1 (in-process)
    sys.argv = [drv + ".py", "--slug", slug, "--field", field, "--out", str(out), "--work", work] + common + sheet + extra + ["--tag", "agentH_dry"]
    try:
        D.main()
    except (DryStop, FileNotFoundError) as e:
        print("dry stop:", type(e).__name__, str(e)[:200], flush=True)
    import json
    print("DRY_TILES " + json.dumps(rows), flush=True)
    for suf in ('|ps20:', '|rk25:', '|fd29:', '|sc31:', '|hh32:'):
        r_ = [r for r in rows if suf in r['suffixes']]
        print(f"suffix {suf} tiles {len(r_)} of {len(rows)}: bbox px {sum(r['bbox_px'] for r in r_)} of {sum(r['bbox_px'] for r in rows)}, own px {sum(r['own_px'] for r in r_)} of {sum(r['own_px'] for r in rows)}; tiles {[r['tile'] for r in r_]}", flush=True)
    assert not out.exists(), "the dry run must not write an output folder"


if __name__ == "__main__":
    main()
