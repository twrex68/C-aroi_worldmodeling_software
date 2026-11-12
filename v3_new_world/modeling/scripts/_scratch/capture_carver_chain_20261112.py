"""Capture existing chain stdout and errors inside its owned output directory."""
import contextlib
from pathlib import Path
import runpy
import sys
import traceback

target, *args=sys.argv[1:]
out=Path(args[args.index('--out')+1]);out.mkdir(parents=True,exist_ok=False)
sys.argv=[target]+args
with (out/'CHAIN.log').open('x',encoding='utf-8') as log, contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
    try: runpy.run_path(target,run_name='__main__')
    except BaseException:
        traceback.print_exc();raise
