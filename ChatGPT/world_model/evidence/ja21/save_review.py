"""Complete the single review sheet after the first worker lacked an output directory."""
import argparse
from pathlib import Path
import traceback

from render import render

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("root", "work", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False)
    try:
        render(args.out)
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf-8")
        raise
