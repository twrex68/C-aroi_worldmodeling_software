"""The frozen wet atlas, global grid, and F4/F5 correction inputs."""
import gzip
from importlib.util import module_from_spec,spec_from_file_location
import json
import os
from pathlib import Path
import sys
import numpy as np
from world_model.lp_fjord_atlas import read_array,tile_arrays
from world_model.lp_fjord_terrain import Segments,GROUP,BLOCK
from world_model.safe_io import file_identity,load_json
from world_model.obligations import declared

HERE=Path(__file__).resolve().parent
E=HERE.parent
sys.path.insert(0,str(E/'nc29'))
def import_file(tag,path):
    sp=spec_from_file_location(tag,path);m=module_from_spec(sp);sp.loader.exec_module(m);return m
atlas=import_file('original_north_wet_atlas',E/'nc29/build.py')
KEY='63dad9d9932539'
PREFIX=f'terrain/fjords/s13/atlas-{KEY}'
CLEAN=PREFIX+'/canonical-f4-f5-v1'
VRT=PREFIX+'/Fjords-50m-F4-F5-v1.vrt'
INDEX='restart/fjords/s13/f4-f5-canonical-wet-v1.json'
AUTH='restart/fjords/s13/f4-f5-989-1192-crossover-v1.json'
SOURCE='drainage/fjords/s13/carve-profiles-v1.npz'
def save(path,obj):
    path.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n',encoding='utf8')
def regions_for(seg,slots,positive_wet=True):
    sel=np.flatnonzero(np.isin(seg.owner,slots));a=seg.vertices[seg.start[sel]];b=seg.vertices[seg.start[sel]+1]
    if positive_wet:
        keep=np.minimum(a[:,3],b[:,3])<seg.stage[seg.owner[sel]]
        sel=sel[keep]
    regions=set()
    for y,x,y1,x1 in seg.bounds[sel]//GROUP:
        for iy in range(y,y1+1):
            for ix in range(x,x1+1):regions.add((iy,ix))
    return sorted(regions)
def historical_red(store):
    net=load_json(store/'restart/fjords/s13/network.json')
    slots=[];f4=[]
    for chunk in net['chunks']:
        first=chunk['first'];p=store/f'drainage/fjords/s13/chunks/{first:06d}/attributes.json.gz'
        with gzip.open(p,'rt',encoding='utf8') as stream:rows=json.load(stream)
        for j,row in enumerate(rows):
            prop=row['provenance'].lower()
            if row['tier']!='authored_stroke':continue
            if 'red component 178,' in prop and 'plate lp-f5' in prop:slots.append(first+j)
            if 'red component 230,' in prop and 'plate lp-f4' in prop:f4.append(first+j)
    return np.asarray(slots),np.asarray(f4)
def old_receipt(store,r):
    tag=atlas.region_name(*r)
    rec=load_json(store/f'releases/fjord-atlas-{KEY}-{tag}.json')
    return rec,rec['summary']['tile']
def arrays(z,block,avail):
    if block in avail:return tile_arrays(z,*block)
    return np.zeros((BLOCK,BLOCK),np.uint8),np.full((BLOCK,BLOCK),np.nan,np.float32),np.full((BLOCK,BLOCK),-1,np.int32)
def parse():
    import argparse
    p=argparse.ArgumentParser()
    for k in ('out','work','root'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True);a.work.mkdir(exist_ok=True,parents=True);return a
