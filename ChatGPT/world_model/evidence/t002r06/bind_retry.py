"""Create the fresh owner output folder before exclusive NPZ creation."""
import argparse
from pathlib import Path
import traceback

from world_model.evidence.t002r06.bind import run

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ('root','work','out'):
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=False)
    try:
        run(args.root,args.out)
    except Exception:
        (args.out/'ERROR.txt').write_text(traceback.format_exc(),encoding='utf8')
        raise
