"""Qualify the southeastern P7 bay and build P11's regional hill-country outlet."""
import argparse
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from scipy import ndimage
from cearoi_metric_v1 import gc_km
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_district_window import INPUTS, grid_window
from world_model.lp_river_meanders import TRANSFORM, TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json, resolve_asset

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'mr27'))
from current_inputs import verify_inputs


def qualify_receivers(args,data):
    ledger='v3_new_world/modeling/intermediates/rf1/basin_routing_20261004_v1/basin_routing_final.json'
    plate='Review/overlays and ai output/S13_routing/lp_r127_routing_plate.png'
    files={ledger:'288b1928e82e15414092a2aef282f14fe431e1aa1082e559c8f33b593bc3800e',
           plate:'4786e5b6bad0459dff149e6d68055eec0685c7da89923185fca42452b6d6d90c',
           'AUTHOR_RULINGS_2026-10-04_R127.md':'d15d393c7c1355d43f660efaad14028800306b7ef8b0a2cf0fde301895ed6002',
           'AUTHOR_RULINGS_2026-10-04_R128.md':'2714ccbff6d16e2fa53495447ba511858f0c6573f331caa62870dd627b9fadaf'}
    for rel,digest in files.items():
        checked_sha(resolve_asset(data,rel),digest)
    row=load_json(resolve_asset(data,ledger))['continents']['lp|2|Palantine']['basins']['P7']
    terminal=row['terminal']
    assert row['ruling_status']=='author_confirmed_R128' and terminal['kind']=='bay' and terminal['compass']=='SE'
    y,x=terminal['point']['native_y'],terminal['point']['native_x']
    box=[y-160,x-650,y+801,x+700]
    declared.require_inside('lp',box,root=data)
    part=resolve_asset(data,INPUTS['partition'][0])
    checked_sha(part,INPUTS['partition'][1])
    water=(grid_window(part,'cls',box)==0)&(grid_window(part,'lake_id',box)==0)
    codes,_=ndimage.label(water)
    local=np.array([y,x])-box[:2]
    offs=np.argwhere(water)-local
    best=np.argmin(np.square(offs).sum(axis=1))
    seed=local+offs[best]
    connected=codes==codes[tuple(seed)]
    assert np.linalg.norm(offs[best])<=2. and connected[-1].any()
    tr_path=resolve_asset(data,TRANSFORM)
    checked_sha(tr_path,TRANSFORM_SHA)
    tr=NativeTransform.from_json(tr_path)
    sections=[]
    centre=seed[1]
    for offset in (0,25,50,100,150,200,300,400,600,800):
        yy=local[0]+offset
        xs=np.flatnonzero(connected[yy])
        assert len(xs)
        spans=np.split(xs,np.flatnonzero(np.diff(xs)>1)+1)
        span=min(spans,key=lambda a:float(np.abs(a-centre).min()))
        west,east=map(int,span[[0,-1]]+box[1])
        dist=gc_km(*tr.latlon(y+offset,west),*tr.latlon(y+offset,east))
        sections.append(dict(y=y+offset,west_x=west,east_x=east,wet_centre_span_km=float(dist),
                             closed_within_readback=bool(span[0]>0 and span[-1]<water.shape[1]-1)))
        centre=.5*(span[0]+span[-1])
    sources=grid_window(part,'cls',[y-1,x-1,y+2,x+2])
    proof=dict(status='CONFIRMED_REGIONAL_BAY', basin='P7', ruling_status=row['ruling_status'],
               source_files=files, plate_reading='The P7 arrow on the R128 verification plate terminates '
               'on the western inner shore of the northern arm of the large southeastern embayment.',
               ledger_binding=terminal,nearest_native_ocean_yx=(seed+box[:2]).tolist(),
               ledger_3x3_partition_classes=sources.tolist(),verified_connected_to_south=True,sections=sections,
               scope='Regional receiving-bay identity and native ocean contact. Fine estuary shape '
                     'and the drainage grade from the mountain basin await terrain.')
    (args.out/'BAY.json').write_text(json.dumps(proof,indent=2)+'\n',encoding='utf-8')
    old=load_json(HERE/'build_r1/out/0f/journal/commit-000001.json')
    with np.load(HERE/'build_r1/out/0f/journal'/old['blob']['path'],allow_pickle=False) as src:
        route=src['raw_route_yx']
        box=old['state']['system_bbox']
    cls=grid_window(part,'cls',box)
    yx=tuple((route-box[:2]).T)
    samples=[]
    for r in (14,16,18,20):
        frac=ndimage.uniform_filter(np.isin(cls,[4,5]).astype(float),size=2*r+1,mode='nearest')[yx]
        samples.append(dict(radius_px=r, source_mountain_share=float(frac[0]),
                            max_share=float(frac.max()), stations_above_035=int((frac>=.35).sum())))
    (args.out/'SOURCE.json').write_text(json.dumps(samples,indent=2)+'\n',encoding='utf-8')


def hills(args,data):
    from world_model.district_carver import execute
    from world_model.lp_rough_valley import SCHEMA
    source=load_json(HERE/'build_r1/out/0f/journal/commit-000001.json')['state']
    joins=load_json(HERE/'extend_r1/out/EXTENDED.json')['prior_corridor_screen']['P11']['receiving_lake']
    assert joins['connected_by_lake_faces'] and joins['inlet_yx']==source['shore_yx']
    results=[]
    def build(p,label):
        request=args.work/(label+'.json')
        request.write_text(json.dumps(p),encoding='utf-8')
        folder=args.out/label
        returned=execute(request,data,folder)
        journal=load_json(folder/'journal/commit-000001.json')
        assert journal['state']==returned
        blob=resolve_asset(folder/'journal',journal['blob']['path'])
        assert file_identity(blob)=={k:journal['blob'][k] for k in ('sha256','bytes')}
        with np.load(blob,allow_pickle=False) as f:
            return returned,{k:f[k] for k in f.files}
    for i,trial in enumerate((750.,1500.)):
        p=dict(schema=SCHEMA,basin='P11',summit_relief_trial_m=trial,valley_half_width_km=12.,native_bbox=None)
        state,fields=build(p,f'{i}f')
        assert state['source_yx']==source['source_yx'] and state['shore_yx']==joins['inlet_yx']
        assert state['range_hits']==state['mountain_interior_hits']==state['unintended_sinks']==0
        assert state['wet_contacts']==1 and state['raw_route_rough_cells']>0
        box=np.array(state['system_bbox'])
        z=fields['surface_m']
        before=fields['background_m']
        finite=np.isfinite(z)
        outside=fields['rough_outside_valley']
        np.testing.assert_array_equal(before[outside],z[outside],strict=True)
        assert np.all(z[finite]<=before[finite]+1.e-9) and ((before-z)[finite]>10.).any()
        local=tuple((fields['raw_route_yx']-box[:2]).T)
        np.testing.assert_array_equal(z[local],fields['raw_route_height_m'])
        assert (np.diff(z[local])<0).all() and z[local][-1]==35.
        core=np.argwhere(outside&(fields['membership']>.5))
        centre=core[len(core)//2]+box[:2]
        cuts=[]
        for radius,tag in ((5,'s'),(12,'l')):
            cut=np.r_[np.maximum(box[:2],centre-radius),np.minimum(box[2:],centre+radius+1)].tolist()
            sub,values=build(dict(p,native_bbox=cut),f'{i}{tag}')
            assert sub['native_bbox']==cut and sub['system_bbox']==box.tolist()
            roi=np.s_[cut[0]-box[0]:cut[2]-box[0],cut[1]-box[1]:cut[3]-box[1]]
            for k,v in fields.items():
                expected=v if k in ('raw_route_yx','raw_route_height_m','candidate_route_yx') else v[roi]
                np.testing.assert_array_equal(values[k],expected,strict=True)
            cuts.append(cut)
        results.append({**{k:state[k] for k in ('region','source_yx','shore_yx','raw_length_km','raw_route_cells',
                        'finite_cells','raw_route_rough_cells','outer_core_cells','exterior_rough_cells',
                        'exterior_rough_max_change_m','core_rise_p10_p50_p90_max_m','unintended_sinks',
                        'mountain_interior_hits','range_hits','mean_peak_fractions','summit_envelope_sigma_km')},
                        'summit_relief_trial_m':trial,'maximum_valley_cut_m':float(np.nanmax(before-z)),
                        'full_folder':f'{i}f','exact_window_boxes':cuts})
    assert results[1]['core_rise_p10_p50_p90_max_m'][1]>results[0]['core_rise_p10_p50_p90_max_m'][1]
    (args.out/'ROUGH.json').write_text(json.dumps(dict(cases=results,lake_handoff=joins),indent=2)+'\n',encoding='utf-8')


def run(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    verify_inputs()
    if args.out.parent.name.startswith('bay_'):
        qualify_receivers(args,data)
    else:
        hills(args,data)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ('root','work','out'):
        parser.add_argument('--'+k,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    args.work.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
