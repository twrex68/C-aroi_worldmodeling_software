"""Read native planimetry around the accepted river mouth inside the gated window."""
import argparse
import json
import os
from pathlib import Path
import numpy as np
from world_model.obligations import declared
from world_model.lp_district_window import grid_window, INPUTS
from world_model.safe_io import load_json, file_identity

HERE=Path(__file__).resolve().parent
BOX=[2304,7104,2400,7200]
p=argparse.ArgumentParser()
p.add_argument('--out',type=Path,required=True)
args,_=p.parse_known_args()
root=Path(os.environ['CEAROI_ROOT'])
declared.require_inside('lp',BOX,root=root)
journal=HERE.parent/'pb27/check_r1/out/b24_74/journal'
record=load_json(journal/'commit-000001.json')
with np.load(journal/record['blob']['path'],allow_pickle=False) as z:
    plain=z['accepted_level_plain']
native=grid_window(root/INPUTS['partition'][0],'cls',BOX)
rows=[]
for i in range(len(plain)):
    chars=['p' if p else '~' if c==0 else 'C' if c==3 else '#' for p,c in zip(plain[i],native[i])]
    rows.append(f'{BOX[0]+i} '+''.join(chars))
args.out.mkdir(parents=True,exist_ok=True)
(args.out/'MAP.txt').write_text('columns start 7104\n'+'\n'.join(rows)+'\n',encoding='utf-8')
