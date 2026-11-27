"""Native receiving faces for an accepted plain at the second divergent LP outlet."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import traceback

import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from scipy import ndimage

from world_model.lp_district_window import grid_window, INPUTS
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE = Path(__file__).resolve().parent
OUTER = [2304,7104,2400,7200]
NESTED = [2320,7120,2353,7153]
MOUTH = (2336,7136)
BINDING = ('pb27/check_r1/out/b24_74','5bd0178e9e5502cce04a284ee2b52537dea29a42db7c035c6290c8affe935a4b')
PROFILES = [('mr27/divlow_r1/out/d000','9b7f616f0e42f4c3c5678de8583ccd5710a232567d61514c365db46a289c50ea'),
            ('mr27/divlow_r1/out/d001','11014fad38da0f23df49cf10b7e3df91168773e5a0cfcf9d8398c73de42b378f')]


def source(ref):
    location, digest = ref
    journal = HERE.parent/location/'journal'
    commit = journal/'commit-000001.json'
    checked_sha(commit,digest)
    doc = load_json(commit)
    blob = journal/doc['blob']['path']
    checked_sha(blob,doc['blob']['sha256'])
    return doc['state'],blob


def contains(y,x,box):
    a,b,c,d=box
    return a<=y<c and b<=x<d


def measure(box,root):
    top,left,bottom,right=box
    halo=[top-1,left-1,bottom+1,right+1]
    declared.require_inside('lp',halo,root=root)
    state,path=source(BINDING)
    assert state['request']['native_bbox']==OUTER and state['geography']['level_plain']['authority']=='D-115'
    with np.load(path,allow_pickle=False) as f:
        eligible=f['accepted_level_plain']
        ruled=f['reserved_level_plain']
    partition=root/INPUTS['partition'][0]
    checked_sha(partition,INPUTS['partition'][1])
    native=grid_window(partition,'cls',halo)
    def terrain_class(y,x):
        return int(native[y-halo[0],x-halo[1]])
    trials=[]
    for ref in PROFILES:
        meta,path=source(ref)
        assert meta['stage_basis']=='engineering_trial' and meta['datum']=='planet_mean_sea_level'
        assert meta['water_stage_at_every_sea_mouth_m']==0 and tuple(meta['native_shore_contacts'][1]['sea_shore_yx'])==MOUTH
        transform_path=root/meta['transform']['path']
        checked_sha(transform_path,meta['transform']['sha256'])
        transform=NativeTransform.from_json(transform_path)
        with np.load(path,allow_pickle=False) as f:
            route=f['outlet_2']
            assert np.all(np.diff(route[:,2])>0) and np.all(np.diff(route[:,3])<0)
            assert tuple(route[-1,:2])==MOUTH and route[-1,3]==0.
            stages={(int(row[0]),int(row[1])):row[2:].tolist() for row in route if contains(*row[:2],halo)}
            earth=f['surface_m']
            extent=meta['native_bbox']
            inside_surface={(y,x):float(earth[y-extent[0],x-extent[1]]) for y in range(top,bottom) for x in range(left,right)
                            if contains(y,x,extent) and np.isfinite(earth[y-extent[0],x-extent[1]])}
        trials.append((meta['request']['lake_stage_m'],stages,inside_surface))
    assert [t[0] for t in trials]==[35.,105.] and trials[0][1].keys()==trials[1][1].keys()
    assert trials[0][2].keys()==trials[1][2].keys()
    shore=terrain_class(*MOUTH)
    # This entire fixed marine classification refers to water surfaces. A contact
    # preserves the two native cells and leaves the subcell boundary and bed open.
    ocean_components,_=ndimage.label(native==0)
    anchor=int(ocean_components[MOUTH[0]-halo[0],MOUTH[1]-halo[1]])
    assert shore==0 and anchor>0
    contacts=[]
    ordinary=set()
    for y,x in np.argwhere(eligible)+OUTER[:2]:
        y,x=int(y),int(x)
        if not contains(y,x,box):
            continue
        ordinary.add((y,x))
        for dy,dx in [(-1,0),(0,1),(1,0),(0,-1)]:
            ny,nx=y+dy,x+dx
            cls=terrain_class(ny,nx)
            river=(ny,nx) in trials[0][1]
            sea=cls==0 and int(ocean_components[ny-halo[0],nx-halo[1]])==anchor
            if not (river or cls in (0,3)):
                continue
            here=[round(float(v),8) for v in transform.latlon(y,x)]
            there=[round(float(v),8) for v in transform.latlon(ny,nx)]
            r=dict(plain_yx=[y,x],plain_centre_latlon=here,contact_yx=[ny,nx],contact_centre_latlon=there,
                   native_class=cls,outlet=2 if river else None,
                   marine_water_stage_m=0. if sea else None,
                   channel_profiles=[dict(lake_trial_m=k,chainage_m=stations[ny,nx][0],
                     water_surface_trial_m=stations[ny,nx][1],bed_trial_m=stations[ny,nx][2]) for k,stations,_ in trials] if river else [])
            contacts.append(r)
    counts=Counter('river' if r['outlet'] else 'ocean' if r['marine_water_stage_m'] is not None else 'unanchored_water' for r in contacts)
    branches=[r for r in contacts if r['outlet']]
    previous=[r for r in contacts if r['marine_water_stage_m'] is not None]
    unanchored=[r for r in contacts if not r['outlet'] and r['marine_water_stage_m'] is None]
    summary=dict(box=box,eligible_plain_cells=len(ordinary),face_contacts=len(contacts),distinct_plain_cells_with_contacts=len({tuple(r['plain_yx']) for r in contacts}),
                 marine_faces=len(previous),marine_receiver_cells=len({tuple(r['contact_yx']) for r in previous}),
                 river_faces=len(branches),river_receiver_stations=len({tuple(r['contact_yx']) for r in branches}),
                 unresolved_faces=len(unanchored),unresolved_receiver_cells=len({tuple(r['contact_yx']) for r in unanchored}),
                 unresolved_native_classes=dict(Counter(r['native_class'] for r in unanchored)),
                 retained_trial_land_heights_on_eligible_cells=len(ordinary.intersection(trials[0][2])),
                 accepted_final_plain_heights=0,
                 stage_ranges_on_contact_stations_m=[[min(r['channel_profiles'][i]['water_surface_trial_m'] for r in branches),
                                                      max(r['channel_profiles'][i]['water_surface_trial_m'] for r in branches)] for i in range(2)] if branches else [])
    return contacts,summary


def run(args):
    root=Path(os.environ['CEAROI_ROOT'])
    broad, outer=measure(OUTER,root)
    local, nested=measure(NESTED,root)
    subset=[r for r in broad if contains(*r['plain_yx'],NESTED)]
    assert subset==local and broad and local and outer['marine_faces']>0 and outer['river_faces']>0
    rows=args.out/'CONTACTS.json'
    rows.write_text(json.dumps(dict(mouth_yx=MOUTH,sheet='lp',datum='planet_mean_sea_level',
                                   resolution='native shared cell faces; geographic coordinates are cell centres',contacts=broad),
                               indent=1)+'\n',encoding='utf-8')
    result=dict(status='PASS',block='LP-E025 24/74',mouth_yx=MOUTH,lake_trial_levels_m=[35,105],known_sea_stage_m=0,
                outer=outer,nested=nested,nested_contacts_identical=True,contacts_sha256=file_identity(rows)['sha256'],
                journals_sha256=dict([BINDING,*PROFILES]),generated_height_cells=0)
    (args.out/'CHECK.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ['root','work','out']:
        parser.add_argument('--'+key,required=True,type=Path)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
