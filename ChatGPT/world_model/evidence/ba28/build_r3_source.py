import argparse
import json
import os
from pathlib import Path
import traceback
from world_model.lp_inland_bank import execute

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    try:
        args=Path(os.environ['CEAROI_ROOT']),a.out/'terrain'
        state=execute(*args)
        assert state==execute(*args,resume=True)
        (a.out/'BUILD.json').write_text(json.dumps(state,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
