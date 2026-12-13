"""Restore a water-surface profile on the complete native drawn discharge channel."""
import argparse
import json
import os
from pathlib import Path
import traceback

import numpy as np
from scipy import ndimage
from cearoi_metric_v1 import gc_km
from world_model.lp_drawn_channel_stages import stage_network
from world_model.lp_district_window import grid_window, INPUTS
from world_model.lp_terrain_bindings import checked_sha
from world_model.safe_io import file_identity, load_json
from trace import load
from probe import CONTACT_SHA, CONTACTS, PROFILES, HERE

def main(out):
    box,inside,cls,lake,trials,targets,transform=load()
    root=Path(os.environ['CEAROI_ROOT'])
    part=root/INPUTS['partition'][0]
    lake_ports=[(2043,6408),(2291,6644),(2291,6654)]
    sea_ports=[(2336,7136),(2341,7140)]
    def classification(p):
        y,x=p
        return [int(grid_window(part,b,[y,x,y+1,x+1])[0,0]) for b in ['cls','lake_id']]
    assert all(classification(p)==[2,2] for p in lake_ports)
    assert all(classification(p)[0]==0 for p in sea_ports)
    rim=ndimage.binary_dilation(inside)&~inside
    fresh=rim&(cls==2)
    sea=rim&(cls==0)
    assert inside.sum()==6235 and fresh.sum()==13 and sea.sum()==13 and np.all(lake[fresh]==2)
    assert not np.any(rim&(cls==1))
    assert np.array_equal(trials[0][:,:3],trials[1][:,:3])
    assert tuple(trials[0][0,:2])==lake_ports[-1] and tuple(trials[0][-1,:2])==sea_ports[0]
    pts=trials[0][:,:2].astype(int)
    native_pts=np.argwhere(inside)+box[:2]
    assert not {tuple(p) for p in pts}.intersection(tuple(p) for p in native_pts)
    grade=np.column_stack((trials[0][:,2]/trials[0][-1,2],trials[0][:,3]/35.))
    assert np.max(np.abs(grade[:,1]-trials[1][:,3]/105.))<1.e-14
    assert np.max(np.abs(grade[:,0]+grade[:,1]-1))<1.e-14
    def dist(a,b):
        return 1000*gc_km(*transform.latlon(*a.T),*transform.latlon(*b.T))
    result=stage_network(inside,fresh,sea,box[:2],dist,grade)
    out.mkdir(parents=True,exist_ok=True)
    net=out/'NETWORK.npz'
    np.savez_compressed(net,**result)
    target_idx={tuple(p):i for i,p in enumerate(result['native_yx'])}
    network_hash=file_identity(net)['sha256']
    facts=load_json(CONTACTS)['contacts']
    def rows_for(box):
        cells={tuple(r['contact_yx']) for r in facts if not r['outlet'] and r['marine_water_stage_m'] is None
               and box[0]<=r['plain_yx'][0]<box[2] and box[1]<=r['plain_yx'][1]<box[3]}
        rows=[]
        for cell in sorted(cells):
            i=target_idx[cell]
            fraction=float(result['stage_fraction'][i])
            rows.append(dict(native_yx=list(cell),stage_fraction=fraction,water_m_35=35*fraction,water_m_105=105*fraction,
                             receiver_yx=result['receiver_yx'][i].tolist(),terminal_ocean_yx=result['terminal_ocean_yx'][i].tolist(),
                             distance_to_sea_m=float(result['distance_to_sea_m'][i])))
        return rows
    rows=rows_for([2304,7104,2400,7200])
    nested=rows_for([2320,7120,2353,7153])
    assert len(rows)==55 and len(nested)==7 and all(r in rows for r in nested)
    summary=dict(schema='lp-drawn-channel-water-stage-v1',datum='planet_mean_sea_level_m',stage_formula='stage_fraction * lake_stage_m (marine surface fixed at 0 m)',
                 lake_stage_rule='R12-2: rebuilt mean plain shore-ring height minus 35 m',
                 published_grade_shape='Normalized chainage and stage of the marked northeastern lake second outlet, both trial heads',
                 network_sha256=network_hash,contacts_sha256=CONTACT_SHA,interpolator_sha256=file_identity(HERE.parents[1]/'lp_drawn_channel_stages.py')['sha256'],
                 channels=rows,nested_channels=nested,profile_inputs=dict(PROFILES),
                 native_channel_bbox=box,shore_contacts=13,lake_contacts=13,full_channel_cells=len(target_idx),
                 channel_declared_sources=['native lake_id 2 (registered mega-river lake-4)','class-3 drawn drain','native ocean 0 m'],
                 water_m_35_range=[min(r['water_m_35'] for r in rows),max(r['water_m_35'] for r in rows)],
                 water_m_105_range=[min(r['water_m_105'] for r in rows),max(r['water_m_105'] for r in rows)],
                 centre_course_m=float(result['centre_chainage_m'][-1]),marked_course_m=float(trials[0][-1,2]))
    (out/'STAGES.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);args,_=p.parse_known_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try: main(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
