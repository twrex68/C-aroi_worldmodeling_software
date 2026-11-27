"""Check constructed northern cargo-water samples against the partition used by the northern fjord tiles."""
import argparse
from pathlib import Path
import os
import json
import numpy as np
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity,resolve_asset
from world_model.lp_north_waterway import load_north
HERE=Path(__file__).resolve().parent;MODEL=HERE.parents[1]
def main(out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json');store=Path(policy['destination'])
    ident=load_json(MODEL/'obligations/records/out/LEDGER.json')['inputs']['partition']
    path=resolve_asset(root,ident['path']);assert file_identity(path)['sha256']==ident['sha256']
    with np.load(path) as z:cls,lake=z['cls'],z['lake_id']
    index=load_json(store/'restart/inland/index.json')
    groups={};outside=set()
    for name,r in index['reaches'].items():
        samples=0;candidate=0
        for part in r['chunks']:
            with np.load(store/part['file']) as z:
                if 'native_y' not in z.files:continue
                wet=z['wet'].astype(bool);y=np.floor(z['native_y'][wet]+.5).astype(int);x=np.floor(z['native_x'][wet]+.5).astype(int)
                samples+=len(y);dry=(cls[y,x]>=4)&(lake[y,x]==0)
                candidate+=int(dry.sum());outside.update(map(int,np.unique(y[dry]*8192+x[dry])))
        groups[name]=dict(wet_samples=samples,on_unprotected_partition=candidate)
    # Bound the full connected source-water patch too, including corrected small openings
    # that fall between actual cargo station samples.
    c=load_north(root)[0];y,x=np.where(c.source_wet);y+=c.origin[0];x+=c.origin[1]
    dry=(cls[y,x]>=4)&(lake[y,x]==0)
    cells=y[dry]*8192+x[dry];allcells=sorted(outside|set(map(int,cells)))
    out.mkdir(exist_ok=True,parents=True);np.savez_compressed(out/'cells.npz',checked_native_yx=np.array([divmod(i,8192) for i in allcells],dtype=np.int32).reshape(-1,2))
    doc=dict(reaches=groups,unique_fairway_cells_outside_base_fresh=len(outside),unique_full_source_cells_outside_base_fresh=len(np.unique(cells)),native_shape=list(cls.shape),full_candidate_count=len(allcells))
    (out/'CHECK.json').write_text(json.dumps(doc,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path);a,_=p.parse_known_args();main(a.out)
