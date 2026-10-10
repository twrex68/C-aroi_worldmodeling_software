"""Explicit sequential dump list; pause after the first for result inspection."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("debugger", "cache", "out-dir"):
        parser.add_argument("--" + option, required=True, type=Path)
    parser.add_argument("--dump", required=True, action="append", type=Path)
    args = parser.parse_args()
    if len(args.dump) > 5 or len(set(args.dump)) != len(args.dump):
        parser.error("At most five distinct explicitly supplied dumps")
    args.out_dir.mkdir(parents=True, exist_ok=False)
    script = Path(__file__).with_name("run_dump_analysis_v1.py")
    completed = []
    for index, dump in enumerate(args.dump):
        out = args.out_dir / (dump.stem + "_v1")
        argv = [sys.executable, "-I", str(script), "--debugger", str(args.debugger),
                "--dump", str(dump), "--cache", str(args.cache), "--out-dir", str(out)]
        # The child's WindowsJob owns the debugger; this wait cannot exceed its
        # 600-second budget plus setup/grace. No automatic retry on failure.
        with (args.out_dir / (dump.stem + "_launcher.txt")).open("xb") as log:
            result = subprocess.run(argv, stdout=log, stderr=subprocess.STDOUT,
                                    timeout=660, creationflags=0x08000000)
        completed.append({"dump": str(dump), "exit_code": result.returncode,
                          "result": str(out / "result.json")})
        if result.returncode:
            break
        if index == 0 and len(args.dump) > 1:
            with (args.out_dir / "first_ready.json").open("x", encoding="utf-8") as stream:
                json.dump(completed[0], stream)
            deadline = time.monotonic() + 180
            signal = args.out_dir / "continue_after_first.json"
            while not signal.exists() and time.monotonic() < deadline:
                time.sleep(0.25)
            if not signal.exists() or signal.stat().st_size > 128 or json.loads(signal.read_text(encoding="utf-8")) != {"continue": True}:
                break
    with (args.out_dir / "batch_result.json").open("x", encoding="utf-8") as stream:
        json.dump({"requested": [str(p) for p in args.dump], "attempted": completed,
                   "all_commands_completed": len(completed) == len(args.dump)
                       and all(row["exit_code"] == 0 for row in completed)}, stream, indent=2)


if __name__ == "__main__":
    main()
