"""Independently decode authority rasters and registry locator geometry for every saved tile field."""
import argparse
from pathlib import Path

import numpy as np

from world_model.harness.replay_release import REPO, digest, read, require
from world_model.harness.tile_repair_release import D, PRIOR
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import write_new_json
from world_model.saved_tile_controls import read_bound_tiles


def equal(actual, expected, name, origin):
    require(actual.shape==expected.shape,name+' shape disagreement')
    diff=np.argwhere(actual!=expected)
    if len(diff):
        raise ValueError(f'{name} first disagreement at native {(diff[0]+origin).tolist()}')


def measured(mask, finite, box):
    yx=np.argwhere(mask)
    return dict(window_cells=int(len(yx)), finite_cells=int((mask & finite).sum()),
        off_strip_cells=int((mask & ~finite).sum()),
        native_bbox=[*(yx.min(axis=0)+box[:2]).tolist(),*(yx.max(axis=0)+box[:2]+1).tolist()] if len(yx) else None)


def run(root,out):
    gate=declared.record()
    for region in gate['regions']:
        declared.require_inside('lp',region['bbox'],root=root)
    bundle_path=D/'bind_r1/out/BOUND.json'
    require(gate['saved_bundle_sha256']==digest(bundle_path),'Gate did not admit this saved companion')
    bundle=read(bundle_path)
    spec=bundle['controls']
    reg=Registry(str(root))
    rows={r['obligation_id']:r for r in reg.rows if r['status']=='CURRENT'}
    catalog=spec['sources']
    with np.load(root/catalog['labels']['path'],allow_pickle=False) as source:
        labels=source['labels']
    with np.load(root/catalog['regions']['path'],allow_pickle=False) as source:
        rough=source['region_id']
    with np.load(root/catalog['partition']['path'],allow_pickle=False) as source:
        water_class=source['cls']
    route_doc=read(root/catalog['routing']['path'])['continents']['lp|2|Palantine']['basins']
    binding=read(root/catalog['bindings']['path'])['regions']['LP-2']
    require(binding['provinces']==spec['rough_country']['provinces'] and binding['kind']==spec['rough_country']['kind'],
            'Named rough-country control differs')
    patch_id='OBL-D111-PATCH-35-65'
    raw_patch=read(REPO/catalog['patch']['path'])
    patch,=[p for p in raw_patch['blocks'] if p['obligation']==patch_id]
    require([patch['block_y'],patch['block_x']]==[35,65] and raw_patch['codes'][str(patch['form_code'])]=='hill country',
            'Reviewed hill control differs')
    full_patch=reg.locator_mask(rows[patch_id]['locator'])
    require(int(full_patch.sum())==patch['cells']==spec['hill_patch']['native_cells'], 'Patch area differs')
    results={}
    frozen=read(PRIOR/'INDEX.json')['cases']
    for window in bundle['windows']:
        box=window['bbox']
        a,b,c,d=box
        area=np.s_[a:c,b:d]
        crop=labels[area]
        expected={'palantine_label':np.where(np.isin(crop,[int(v['basin_id']) for v in route_doc.values()]),crop,0),
                  'region_id':rough[area],'patch_form':full_patch[area].astype(np.uint8)*patch['form_code']}
        for basin in ('P6','P12','P14'):
            node=route_doc[basin]
            point=node['terminal']['point']
            y,x=point['native_y'],point['native_x']
            shore=np.zeros(crop.shape,bool)
            if a<=y<c and b<=x<d:
                require(water_class[y,x]==0,'Not native sea at '+str([y,x]))
                shore[y-a,x-b]=True
            expected[basin+'_shore']=shore
            expected[basin+'_source']=crop==int(node['basin_id'])
            if basin!='P6':
                loc,=[v for v in rows['OBL-R127-1-'+basin]['locator']['locators'] if v['type']=='bboxes']
                expected[basin+'_candidate']=reg.locator_mask(loc)[area].copy()
        with np.load(D/'bind_r1/out'/window['file'],allow_pickle=False) as saved:
            require(set(saved.files)==set(expected),'Unexpected set of saved fields')
            for name,data in expected.items():
                equal(saved[name],data,name,box[:2])
        for case in (v for v in frozen if v['bbox']==box):
            folder=case['folder']
            journal=spec['journals'][folder]
            state=read(REPO/journal['commit'])['state']
            with np.load(REPO/journal['blob'],allow_pickle=False) as raw:
                z,owners,wet=raw['drainage_elevation_m'],raw['tile_owner'],raw['receiving_water']
                start,end=raw['raw_route_yx'][[0,-1]].tolist()
            finite=np.isfinite(z)
            basin=state['request']['basin']
            equal(finite,expected[basin+'_candidate'],basin+' registered candidate',box[:2])
            equal(wet & finite,expected[basin+'_shore'],basin+' finite wet terminal',box[:2])
            require(start==case['source_yx'] and end==case['shore_yx'] and np.all(z[wet & finite]==0)
                    and crop[start[0]-a,start[1]-b]==int(route_doc[basin]['basin_id']), 'Endpoint mismatch '+folder)
            rectangles=np.zeros(finite.shape,bool)
            reads=0
            for tile,view in zip(state['trunk_tiles'],read_bound_tiles(root,folder),strict=True):
                y,x,Y,X=tile['local_read_bbox']
                native=[a+y,b+x,a+Y,b+X]
                require(view['bbox']==native and view['tile']==tile and view['controls']==spec,'Wrong tile companion')
                cut=np.s_[y:Y,x:X]
                rectangles[cut]=True
                for field,values in expected.items():
                    equal(view['fields'][field],values[cut],field,native[:2])
                equal(view['core'],owners[cut]==tile['tile_id'],'saved tile core',native[:2])
                require(np.array_equal(view['heights'][view['halo']],z[cut][view['halo']]),'Tile view elevation differs')
                reads+=1
            measures={}
            for key,field in expected.items():
                if key=='region_id':
                    field=field==spec['rough_country']['index']
                mask=field!=0
                measures[key]=measured(mask,finite,box)
                measures[key]['in_tile_read_rectangles']=int((mask & rectangles).sum())
            results[folder]=dict(bbox=box,span_km=case['span_km'],finite_cells=int(finite.sum()),source_yx=start,
                shore_yx=end,tiles_read=reads,roles=measures,ruling_cells={oid:measured(reg.locator_mask(rows[oid]['locator'])[area],finite,box)
                    for oid in window['footprints']})
    write_new_json(out/'READBACK.json',dict(passed=True,bundle_sha256=digest(bundle_path),cases=results,
        route_identity={name:spec['palantine'][name] for name in ('P6','P12','P14')},rough_country=spec['rough_country'],
        hill_patch=spec['hill_patch'],gate_warnings=gate['warnings'],registry_sha256=gate['registry_sha256']))
    print('Verified each saved field and all tile views at four basin/span combinations.')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ('root','work','out'):
        p.add_argument('--'+arg,type=Path,required=True)
    args=p.parse_args()
    run(args.root,args.out)
