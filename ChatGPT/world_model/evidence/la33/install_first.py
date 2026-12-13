"""Reopen physical terrain, trace all fine heights to installed sea water and publish one restart unit."""
from collections import Counter
import os
from pathlib import Path
import sys
import tempfile

import numpy as np
import rasterio
import cearoi_metric_v1 as planet
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from location import HERE, EV, WHOLE, POLICY, write

sys.path.insert(0,str(EV/'st28'))
from more import BANDS, geotiff


def check_grid(path, packet_path, source, coast, data):
    declared.require_inside('lp',data['native_bbox'],root=Path(os.environ['CEAROI_ROOT']))
    with rasterio.open(path) as ds, rasterio.open(source) as old, rasterio.open(coast) as outlet, np.load(packet_path) as q:
        assert ds.descriptions==BANDS and ds.units==('m','m')
        z,prior,first=[t.read(1) for t in (ds,old,outlet)]
        marine=outlet.read(2)
        assert np.array_equal(z,q['land_height_m']) and np.isnan(ds.read(2)).all()
        np.testing.assert_allclose([ds.bounds.left,ds.bounds.top,ds.bounds.bottom],
                                   [old.bounds.right,old.bounds.top,old.bounds.bottom],atol=3e-12,rtol=0)
        np.testing.assert_allclose([old.bounds.left,old.bounds.top,old.bounds.bottom],
                                   [outlet.bounds.right,outlet.bounds.top,outlet.bounds.bottom],atol=3e-12,rtol=0)
        assert np.array_equal(q['inherited_edge_m'],prior[:,-1])
        wet=np.isfinite(marine)
        assert np.all(marine[wet]==0)
        prefix=prior.shape[1]+first.shape[1]
        allz=np.column_stack([np.where(wet,marine,first),prior,z])
        rows,cols=allz.shape
        dry=np.ones_like(allz,bool);dry[:,:first.shape[1]]=~wet
        ids=np.arange(allz.size,dtype=np.int32).reshape(rows,cols)
        links=ids.copy()
        steep=np.zeros_like(allz)
        f=data['frame']
        dy=f['dlat_deg']*planet.KM_PER_DEG*1000
        dx=f['dlon_deg']*planet.KM_PER_DEG*1000*np.cos(np.radians(q['latitude']))
        padded=np.pad(allz,1,constant_values=np.nan)
        for j,i in ((-1,0),(0,-1),(0,1),(1,0),(-1,-1),(-1,1),(1,-1),(1,1)):
            grade=(allz-padded[1+j:1+j+rows,1+i:1+i+cols])/np.sqrt((j*dy)**2+(i*dx[:,None])**2)
            better=dry&(grade>steep)
            steep[better]=grade[better]
            links[better]=ids[better]+j*cols+i
        assert np.all(steep[dry]>0)
        r,c=np.divmod(links[:,prefix:],cols)
        assert np.array_equal(r-np.arange(rows)[:,None],q['receiver_delta_row'])
        assert np.array_equal(c-(prefix+np.arange(z.shape[1])[None,:]),q['receiver_delta_col'])
        dest=links.ravel()
        for _ in range(links.size.bit_length()):
            dest=dest[dest]
        assert not dry.ravel()[dest].any()
        terminal=dest.reshape(links.shape)[:,prefix:]
        y,x=np.divmod(terminal,cols)
        assert np.array_equal(y*first.shape[1]+x,q['terminal_in_coast'])
        assert np.all(x<first.shape[1]) and np.all(marine[y,x]==0)
        return dict(cells=int(z.size),joined_samples=int(allz.size),seam_max_jump_m=float(np.max(abs(z[:,0]-prior[:,-1]))),
                    outlets=int(len(np.unique(terminal))),area_km2=float(dx.sum()*dy*z.shape[1]/1.e6))


def main(tmp):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',WHOLE,root=root)
    plan=load_json(tmp/'work.json')
    policy=load_json(POLICY)
    store=Path(policy['destination'])
    key=plan['key']
    files={}
    products=[]
    counts=Counter()
    areas=Counter()
    for result in plan['outcomes']:
        if result['status']!='VERIFIED':
            continue
        folder=tmp/result['id']
        construction=folder/'construction.json'
        b=load_json(construction)
        block=b['block']
        tile=key+'-'+b['id']
        packet=folder/'terrain.npz';tif=folder/'terrain.tif'
        assert file_identity(packet)==b['packet']
        declared.require_inside('lp',b['native_bbox'],root=root)
        geotiff(tif,packet,dict(id=tile,frame=b['frame'],block=block,district=b['district']))
        check=check_grid(tif,packet,store/b['prior_terrain'],store/b['coastal_terrain'],b)
        assert check['cells']==b['dry_samples'] and abs(check['area_km2']-b['dry_area_km2'])<1e-8
        # A new unit meets the existing receiving face continuously at its actual graded landward row.
        assert check['seam_max_jump_m']<.02 and check['outlets']==b['fixed_sea_outlets']
        group=block.replace('/','-')
        n=f'terrain/{group}/{tile}-50m.tif'
        prefix=f'restart/{group}/{tile}/'
        rname=prefix+'terrain-and-drainage.npz'
        cname=prefix+'construction.json'
        files.update({n:(tif,file_identity(tif)),rname:(packet,b['packet']),cname:(construction,file_identity(construction))})
        products.append(dict(tile=tile,block=block,district=b['district'],native_bbox=b['native_bbox'],frame=b['frame'],
            terrain=n,receiver_and_restart=rname,construction=cname,source_tile=b['source_tile'],source_terrain=b['prior_terrain'],
            dry_samples=b['dry_samples'],dry_area_km2=b['dry_area_km2'],marine_stage_samples=0,independent=check))
        counts[block]+=b['dry_samples']
        areas[block]+=b['dry_area_km2']
    cat=tmp/'catalog.json'
    write(cat,products)
    cname=f'restart/coastal-batches/{key}.json'
    files[cname]=cat,file_identity(cat)
    paths=[HERE/'carve.py',HERE/'survey.py',HERE/'install.py',HERE/'relief.py',EV/'cj30/drain.py',
           EV/'dl29/terrain.py',EV/'st28/more.py',EV.parents[2]/'v3_new_world/modeling/scripts/l3_plains_stage_v153.py',
           EV.parent/'network_first.py',EV.parent/'district_carver.py']
    summary=dict(catalog=cname,planned=plan['planned'],outcomes=plan['outcomes'],
            dry_samples_by_block=counts,dry_area_by_block_km2=areas,
            dry_samples=sum(counts.values()),dry_area_km2=sum(areas.values()),marine_samples=0,
            profile='D-113 weighted seven-site level-plain ranges, D-115 signed ordinary footprints',
            registration_sha256=declared.record()['registry_sha256'],
            source_sha256={p.relative_to(EV.parents[2]).as_posix():file_identity(p)['sha256'] for p in paths})
    receipt=publish(store,key,files,summary,policy,tmp)
    assert file_identity(store/receipt['manifest'])['sha256']==receipt['sha256']
    for path,(_,ident) in files.items():
        assert file_identity(store/path)==ident
    for item in products:
        b=load_json(store/item['construction'])
        assert item['independent']==check_grid(store/item['terrain'],store/item['receiver_and_restart'],
                                               store/b['prior_terrain'],store/b['coastal_terrain'],b)

if __name__=='__main__':
    main(Path(sys.argv[1]))
