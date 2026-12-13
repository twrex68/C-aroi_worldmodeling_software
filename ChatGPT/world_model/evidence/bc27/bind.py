"""Export precise search footprints of the two checked plain-to-coast corridors."""
import argparse
import json
import os
from pathlib import Path
import sys

import numpy as np
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json
from check import panel

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'mr27'))
from current_inputs import verify_inputs


def run(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    verify_inputs()
    original=HERE/'extend_r1/out/EXTENDED.json'
    proof=load_json(HERE/'final_r1/out/READBACK.json')
    assert proof['status']=='PASS' and proof['source']==file_identity(original)['sha256']
    records={}
    for check in proof['cases']:
        row,=[r for r in load_json(original)['cases'] if r['basin']==check['basin'] and r['status']=='PASS']
        state,fields=panel(original.parent/row['full_folder'])
        a,b,c,d=state['system_bbox']
        cells=np.isfinite(fields['drainage_elevation_m'])
        padded=np.pad(cells,((0,0),(1,1)))
        starts=np.argwhere(~padded[:,:-1] & padded[:,1:])
        stops=np.argwhere(padded[:,:-1] & ~padded[:,1:])
        np.testing.assert_array_equal(starts[:,0],stops[:,0])
        boxes=[[a+int(y),b+int(x),a+int(y)+1,b+int(end)] for (y,x), (_,end) in zip(starts,stops)]
        rebuilt=np.zeros_like(cells)
        for y0,x0,y1,x1 in boxes:
            rebuilt[y0-a:y1-a,x0-b:x1-b]=True
        np.testing.assert_array_equal(rebuilt,cells)
        assert int(cells.sum())==check['finite_corridor_cells']
        records[row['obligation']]=dict(basin=row['basin'], native_cells=int(cells.sum()),
            locator=dict(type='bboxes',yxyx_list=boxes,
                note='Checked native trial corridor for place lookups. Final channel width and the 50 m course remain open.'))
    (args.out/'CANDIDATE_LOCATORS.json').write_text(json.dumps(dict(corridors=records,
        readback_sha256=file_identity(HERE/'final_r1/out/READBACK.json')['sha256']),indent=1)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):
        p.add_argument('--'+k,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    run(args)
