"""Independent readback of D-114 block decisions, source classes and cell membership."""
from collections import Counter
import json
import os
from pathlib import Path
import sys

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
import cearoi_metric_v1 as metric
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_district_window import INPUTS, rift_window
from world_model.lp_basin_corridor import RANGES, ROUGH
from world_model.lp_river_meanders import TRANSFORM
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import file_identity,load_json
from blocks import HERE,MODEL,ROOT,REG,PLACES,TABLE,ORDER,PLAINS,RF,inputs,main

sys.path.append(str(HERE.parent/'bd27'))
from check_blocks import artwork
from block_sources import Sources,islands


def sphere(lat,lon):
    phi=np.radians(lat)
    lam=np.radians(lon)
    return np.column_stack((np.cos(phi)*np.cos(lam),np.cos(phi)*np.sin(lam),np.sin(phi)))


def interior(cls,box,transform):
    a,b,c,d=box
    lat,_=transform.latlon((a+c-1)/2,(b+d-1)/2)
    dx,dy=transform.mean_step_km(lat)
    radii={max(1,round(30./s)) for s in (dx,dy,np.sqrt(dx*dy))}
    result=np.zeros((c-a,d-b),bool)
    for radius in radii:
        yy=np.clip(np.arange(a-radius,c+radius),0,cls.shape[0]-1)
        xx=np.clip(np.arange(b-radius,d+radius),0,cls.shape[1]-1)
        mountain=np.isin(cls[np.ix_(yy,xx)],[4,5]).astype(np.int64)
        prefix=np.pad(mountain,((1,0),(1,0))).cumsum(axis=0).cumsum(axis=1)
        w=2*radius+1
        count=prefix[w:,w:] - prefix[w:,:-w] - prefix[:-w,w:] + prefix[:-w,:-w]
        result |= count*100>=35*w*w
    return result


def run(args):
    data=Path(os.environ['CEAROI_ROOT'])
    m=inputs(data)
    path=HERE/'blocks_r2/out/BLOCK_REVIEW.json'
    review=load_json(path)
    report={r['id']:r for r in review['blocks']}
    assert review['registry_sha256']==m['registry_sha256'] and len(report)==225
    assert m['individual_plain_review']['block_assignments_approved_by_D114']==0
    official=load_json(ROOT/PLAINS)
    previous={(x[1],x[2]):x[0] for x in official['blocks'] if x[4]=='level interior'}
    t=load_json(TABLE)
    old={(r[0],r[1]):dict(zip(t['columns'],r,strict=True)) for r in t['rows']}
    listing=load_json(PLACES)
    assert len(previous)==225 and len(set(previous.values()))==16
    mask_path=path.parent/'BLOCK_MASKS.npz'
    assert file_identity(mask_path)['sha256']==review['mask_sha256']
    with np.load(mask_path,allow_pickle=False) as f:
        flags=f['cells']
        keys=[tuple(map(int,row)) for row in f['block_yx']]
    assert flags.shape==(225,96,96) and len(set(keys))==225 and set(keys)==set(previous)
    assert {(p['instance'],*p['block_yx']) for p in listing['blocks']}=={(previous[k],*k) for k in keys}
    with np.load(data/INPUTS['partition'][0],allow_pickle=False) as f:
        cls,lake_id,legacy=f['cls'],f['lake_id'],f['land_final']
    gt_file=data/INPUTS['fjord_district'][0]
    with np.load(gt_file,allow_pickle=False) as f: fjord=f['lp']
    with np.load(data/ROUGH[0],allow_pickle=False) as f: rough=f['region_id']
    with np.load(data/RANGES[0],allow_pickle=False) as f: ranges=f['range_id']
    transform=NativeTransform.from_json(data/TRANSFORM)
    source=Sources(ROOT,data)
    land=(cls>=4)&(lake_id==0)
    island,island_keys=islands(source,land)
    names=load_json(MODEL/'obligations/CROSSWALK.json')['names']
    full_water=np.zeros(cls.shape,bool)
    for name in ('CARRAND','WURAN','OSUL','SARAL'):
        loc=names[name]['locator']
        with np.load(data/loc['path'],allow_pickle=False) as f:
            full_water[f['cell_y'].astype(int)+loc['origin_yx'][0],f['cell_x'].astype(int)+loc['origin_yx'][1]]=True
    sy,sx=np.nonzero(full_water & ~ndimage.binary_erosion(full_water,border_value=1))
    tree=cKDTree(sphere(*transform.latlon(sy,sx)))
    threshold=2.*np.sin((125*1.609344/metric.RADIUS_KM)/2.)
    painted,iy,ix=artwork(MODEL/'obligations/records/lp_geology_20261127')
    registry=load_json(REG)['obligations']
    raised_loc=next(r['locator'] for r in registry if r['obligation_id']=='OBL-R138-1-4')
    raw=np.load(data/raised_loc['path'],mmap_mode='r')
    ya,xa=raised_loc['origin_yx']
    raised=np.zeros(cls.shape,bool)
    raised[ya:ya+raw.shape[0],xa:xa+raw.shape[1]]=raw
    # An authored patch or adjoining blend can only occur in an explicitly listed block.
    atlas=load_json(MODEL/'profiles/lp_geology_controls_v1.json')
    patches=load_json(ROOT/atlas['ruled_terrain_patches']['path'])['blocks']
    blends=load_json(ROOT/atlas['adjoining_plain_blends']['path'])['blocks']
    assert not set(keys)&{(r['block_y'],r['block_x']) for r in patches+blends}
    output=Counter()
    by_feature=Counter()
    for n,key in enumerate(keys):
        row,col=key
        rec=report[f'{row}/{col}']
        a,b,c,d=rec['bbox_yx']
        assert [a,b,c,d]==[96*row,96*col,96*(row+1),96*(col+1)]
        assert rec['district']==previous[key]==old[key]['instance'] and rec['decision_status']=='pending_individual_review'
        yy,xx=np.mgrid[a:c,b:d]
        win=np.s_[a:c,b:d]
        plain=(cls[win]==12) & (lake_id[win]==0) & ~full_water[win]
        cells=flags[n]
        np.testing.assert_array_equal((cells & 1)!=0,plain)
        raw_y,raw_x=iy[a:c],ix[b:d]
        inside=(raw_y[:,None]>=0)&(raw_y[:,None]<painted.shape[0])&(raw_x[None,:]>=0)&(raw_x[None,:]<painted.shape[1])
        bits=np.where(inside,painted[np.ix_(np.clip(raw_y,0,painted.shape[0]-1),np.clip(raw_x,0,painted.shape[1]-1))],0)
        # Check geodesic distance from every cell whenever the independent archived
        # full-block count is nonzero. A zero full-block count applies to every subset.
        close=np.zeros(plain.shape,bool)
        if old[key]['lake_country_cells']:
            lat,lon=transform.latlon(yy.ravel(),xx.ravel())
            chord,_=tree.query(sphere(lat,lon),workers=1)
            close=(chord<=threshold).reshape(plain.shape)
        assert int((close&land[win]).sum())==old[key]['lake_country_cells']
        rules=[~legacy[win].astype(bool),rift_window(data/INPUTS['rift_floor'][0],[a,b,c,d]),fjord[win]!=0,
               (bits&1)!=0,(bits&2)!=0,np.zeros_like(plain),np.zeros_like(plain),ranges[win]>0,interior(cls,[a,b,c,d],transform),
               rough[win]>0,island[win]>0,raised[win],close]
        for i,actual in enumerate(rules,1):
            np.testing.assert_array_equal((cells & (1<<i))!=0,plain & actual,err_msg=f'{key} {ORDER[i-1]}')
        assert (cells[~plain]==0).all()
        remaining=plain.copy()
        counted={}
        for i,name in enumerate(ORDER,1):
            hit=(cells&(1<<i))!=0
            count=int((remaining&hit).sum())
            if count:counted[name]=count
            if hit.any():assert rec['overlaps'][name]==int(hit.sum())
            remaining &= ~hit
        assert counted==rec['exclusions'] and remaining.sum()==rec['ordinary_cells'] and plain.sum()==rec['dry_plain_cells']
        assert int(plain.sum()-remaining.sum())==rec['excluded_plain_cells']
        assert sum(rec['native_classes'].values())==96**2 and all(x['id'] in [f'{y}/{x}' for y,x in old] for x in rec['neighbours'])
        assert rec['centre_latlon']==[round(float(v),5) for v in transform.latlon((a+c-1)/2,(b+d-1)/2)]
        for k in ('district_land_cells','dry_plain_cells','ordinary_cells','excluded_plain_cells'):output[k]+=rec[k]
        by_feature.update(counted)
    assert all(v==review['totals'][k] for k,v in output.items())
    summary=dict(status='PASS',review_sha256=file_identity(path)['sha256'],mask_sha256=review['mask_sha256'],
        unique_ids=len(keys),districts=len(set(previous.values())),individual_approvals=0,disjoint_exclusions=dict(by_feature),
        direct_native_landform_flags_checked=13,totals=review['totals'])
    (args.out/'CHECK.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')


def watercourses(args):
    from blocks import HYDRO
    from world_model import lp_mega_rivers
    data=Path(os.environ['CEAROI_ROOT'])
    inputs(data)
    path=HERE/'blocks_r2/out/BLOCK_REVIEW.json'
    review=load_json(path)
    expected={row['id']:row for row in review['blocks']}
    with np.load(path.parent/'BLOCK_MASKS.npz',allow_pickle=False) as f:
        flags=f['cells']
        keys=f['block_yx']
    shape=(7572,8192)
    guide=np.zeros(shape,bool)
    graph=load_json(ROOT/lp_mega_rivers.REFERENCE['path'])
    def mark(points):
        y,x=np.floor(points+.5).astype(int).T
        guide[y,x]=True
    for node in graph['nodes']:
        mark(np.array([node['native_yx']]))
    for edge in graph['edges']:
        line=np.asarray(edge['native_yx'])
        mark(line)
        for start,end in zip(line[:-1],line[1:]):
            vector=end-start
            breaks=[0.,1.]
            for axis in range(2):
                if vector[axis]==0.:continue
                lo,hi=sorted((start[axis],end[axis]))
                candidates=np.arange(np.floor(lo)-1,np.ceil(hi)+2)+.5
                t=(candidates-start[axis])/vector[axis]
                breaks.extend(t[(t>0)&(t<1)])
            ordered=np.sort(np.asarray(breaks))
            wide=np.diff(ordered)>8*np.finfo(float).eps
            mid=(ordered[1:]+ordered[:-1])*.5
            mark(start+mid[wide,None]*vector)
    built=np.zeros(shape,bool)
    for name,(folder,kind) in HYDRO.items():
        journal=HERE.parent/folder/'journal'
        record=load_json(journal/'commit-000001.json')
        assert review['hydrology_sources'][name]['blob_sha256']==record['blob']['sha256']
        a,b,c,d=record['state']['native_bbox']
        with np.load(journal/record['blob']['path'],allow_pickle=False) as f:
            wet=f['channel_id'].astype(bool)|f['raised_divide'].astype(bool) if kind=='divide' else np.isfinite(f[kind])
        built[a:c,b:d]|=wet
    reg=Registry(str(data),str(REG))
    lookups={}
    for row in reg.rows:
        oid=row['obligation_id']
        if row['status']=='CURRENT' and 'lp' in row['sheets'] and row['locator'] and (
                row.get('routing',{}).get('legs') or oid in {'OBL-D112-LP-MEGA-RIVERS','OBL-D112-LP-OUTLET-GRADES','OBL-D111-CARGO-PASSING'}):
            lookups[oid]=reg._packed_locator(row['locator'])
    totals=Counter()
    for n,(row,col) in enumerate(keys):
        rec=expected[f'{row}/{col}']
        a,b,c,d=rec['bbox_yx']
        plain=(flags[n]&1)!=0
        for field,global_mask,bit in [('authored river guide',guide,14),('built outlet terrain',built,15)]:
            hit=global_mask[a:c,b:d]&plain
            np.testing.assert_array_equal(hit,(flags[n]&(1<<bit))!=0,err_msg=f'{row}/{col} {field}')
            totals[field]+=int(hit.sum())
        for oid,mask in lookups.items():
            # Summed popcounts over complete bytes give an independent census of each
            # 96-cell aligned block, including all source and receiver search areas.
            octets=np.bincount(mask[a:c,b//8:d//8].ravel(),minlength=256)
            count=sum(i.bit_count()*int(nbytes) for i,nbytes in enumerate(octets))
            assert rec['search'].get(oid,0)==count,(row,col,oid)
            totals['search_record_block_pairs_with_hits']+=int(count>0)
    (args.out/'RIVER_CHECK.json').write_text(json.dumps(dict(status='PASS',verified_blocks=len(keys),totals=totals,
        source_river_edges=len(graph['edges']),review_sha256=file_identity(path)['sha256']),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main(lambda args: watercourses(args) if args.out.parent.name.startswith('rivers_') else run(args))
