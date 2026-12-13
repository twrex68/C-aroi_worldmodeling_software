"""Build the complete parent and width controls immediately, before resolved seaward extensions."""
import os
from pathlib import Path
import traceback
from world_model.obligations import declared
from build import BOUNDS,parse,run

if __name__=='__main__':
    args=parse()
    declared.require_inside('lp',BOUNDS,root=Path(os.environ['CEAROI_ROOT']))
    try:run(args,final=False)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
