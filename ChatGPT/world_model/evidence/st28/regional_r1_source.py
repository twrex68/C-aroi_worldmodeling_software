"""Retain absolute channel grades and verify the live district binding against the complete lake ring."""
import argparse
import csv
import json
import os
from pathlib import Path

import numpy as np
from world_model.lp_district_window import SCHEMA, execute_binding
from world_model.lp_drawn_channel_stages import (DATUM_SHA256, NETWORK, NETWORK_SHA256, REGIONAL_DATUM,
                    regional_lake_head_m, water_levels_from_ring)
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from publish import E,POLICY,save

def main(work,out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    work.mkdir(exist_ok=True,parents=True)
    source=REGIONAL_DATUM.with_name('REGIONAL_BASE.npz')
    stats=load_json(REGIONAL_DATUM)
    assert file_identity(source)==stats['artifact']
    head=regional_lake_head_m()
    with np.load(source,allow_pickle=False) as z:
        measured=water_levels_from_ring(np.array([1.]),z['ring_yx'],z['ring_terrain_m'])[0]
    assert abs(measured-head)<1e-11
    assert file_identity(NETWORK)['sha256']==NETWORK_SHA256
    with np.load(NETWORK,allow_pickle=False) as z:
        yx,receiver,frac=z['native_yx'],z['receiver_yx'],z['stage_fraction']
        marine=z['marine_contacts_yx']
    stations=E/'fh27/water_r1/out/HYDRAULIC_PROFILES.npz'
    assert file_identity(stations)==load_json(stations.with_name('WATER.json'))['payload']
    with np.load(stations,allow_pickle=False) as raw:
        sample=raw['station']
        offsets=raw['station_offsets']
        source_yx=raw['source_yx']
        receiver_yx=raw['receiver_yx']
    h=sample[:,3]*head
    levels={tuple(k):v for k,v in zip(yx,frac*head,strict=True)}
    terminals={tuple(k) for k in marine}
    assert len(levels)==6235 and np.all(h>=0)
    def read_level(k):
        if tuple(k) in terminals:
            return 0.
        return levels[tuple(k)]
    for k,r,(a,b) in zip(source_yx,receiver_yx,offsets,strict=True):
        assert h[a]==read_level(k) and h[b-1]==read_level(r) and np.all(np.diff(h[a:b])<0)
    for k,r in zip(yx,receiver,strict=True):
        assert levels[tuple(k)]>read_level(r)
    cut=work/'channel-levels-metres.csv'
    channel=stats['channels']
    assert len(channel)==55 and len({tuple(k['native_yx']) for k in channel})==55
    grades=load_json(E/'cg27/stages_r2/out/STAGES.json')['channels']
    lookup={tuple(v['native_yx']):v['distance_to_sea_m'] for v in grades}
    with cut.open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f)
        w.writerow(['native_row','native_col','water_surface_m_above_sea','receiver_row','receiver_col','receiver_water_surface_m','distance_to_sea_m','lake_head_fraction'])
        for item in channel:
            k=tuple(item['native_yx'])
            assert item['stage_m']==levels[k]
            w.writerow([*k,levels[k],*item['receiver_yx'],read_level(item['receiver_yx']),lookup[k],item['stage_fraction']])
    for name,box in [('block',[2304,7104,2400,7200]),('overlap',[2320,7120,2353,7153])]:
        job=work/name
        req={'schema':SCHEMA,'operation':'bind','native_bbox':box}
        state=execute_binding(req,root,job)
        assert execute_binding(req,root,job,resume=True)==state
        assert state['geography']['northeastern_drawn_drain']['absolute_lake_stage_m']==head
        receipt=load_json(job/'journal/commit-000001.json')
        with np.load(job/'journal'/receipt['blob']['path'],allow_pickle=False) as z:
            surface=z['northeastern_drawn_drain_water_surface_m']
            np.testing.assert_array_equal(surface,z['northeastern_drawn_drain_stage_fraction']*head)
        for (row,col),level in levels.items():
            if box[0]<=row<box[2] and box[1]<=col<box[3]:
                assert surface[row-box[0],col-box[1]]==level
    full=work/'absolute-channel-stations-50m.npz'
    np.savez_compressed(full,source_yx=source_yx,receiver_yx=receiver_yx,offsets=offsets,
                        chainage_m=sample[:,0],lat_deg=sample[:,1],lon_deg=sample[:,2],water_surface_m=h)
    whole=work/'absolute-channel-network.npz'
    np.savez_compressed(whole,native_yx=yx,receiver_yx=receiver,water_surface_m=frac*head,marine_contacts_yx=marine)
    paths={'drainage/northeastern-lake/regional-base.npz':source,
           'drainage/northeastern-lake/regional-datum.json':REGIONAL_DATUM,
           'water/24-74/channel-levels-metres.csv':cut,
           'water/24-74/absolute-channel-stations-50m.npz':full,
           'water/24-74/absolute-channel-network.npz':whole}
    files={k:(p,file_identity(p)) for k,p in paths.items()}
    summary=dict(lake_stage_m=head,lower_shore_plain_mean_m=stats['regional_plain_mean_m'],
                 source_ring_cells=stats['ring_cells'],native_channel_cells=len(yx),fifty_metre_stations=len(h),
                 requested_channel_cells=len(channel),min_requested_m=min(r['stage_m'] for r in channel),
                 max_requested_m=max(r['stage_m'] for r in channel),marine_m=0.,regional_datum_sha256=DATUM_SHA256,
                 scope='Regional terrain grade. Recompute after any change to the surrounding plain mean.')
    policy=load_json(POLICY)
    record=publish(Path(policy['destination']),'24-74-absolute-water-001',files,summary,policy,work)
    save(out,dict(status='PASS',**record,**summary))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('work','out'):
        p.add_argument('--'+key,type=Path,required=True)
    args,_=p.parse_known_args()
    try:
        main(args.work,args.out)
    except Exception:
        import traceback
        args.out.mkdir(exist_ok=True,parents=True)
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
