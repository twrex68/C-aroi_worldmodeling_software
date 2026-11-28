"""Reopen physical terrain, trace all fine heights to installed sea water and publish one restart unit."""
from collections import Counter
import os
from pathlib import Path
import sys
import tempfile

import numpy as np
import rasterio
import cearoi_metric_v1 as planet
from world_model.lp_production_store import publish,store_lock
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from world_model.evidence.la33.location import HERE, EV, WHOLE, POLICY, write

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


def main(tmp, *, reader=check_grid, round_dir=HERE, extra_sources=()):
    # Hold a common frontage lock while reading adjoining faces and committing the
    # new ones, so concurrent western, meridional and correction streams see each other.
    store=Path(load_json(POLICY)['destination'])
    with store_lock(store/'restart/whole-LP/plain-interior-contacts.lock',timeout=150):
        return publish_checked(tmp,reader=reader,round_dir=round_dir,extra_sources=extra_sources)

def publish_checked(tmp, *, reader, round_dir, extra_sources):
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
        if b.get('continuous_relief_version') != 2:
            raise ValueError('Striped panel-rim construction retired after native hillshade review')
        block=b['block']
        tile=key+'-'+b['id']
        packet=folder/'terrain.npz';tif=folder/'terrain.tif'
        assert file_identity(packet)==b['packet']
        declared.require_inside('lp',b['native_bbox'],root=root)
        geotiff(tif,packet,dict(id=tile,frame=b['frame'],block=block,district=b['district']))
        check=reader(tif,packet,store/b['prior_terrain'],store/b['coastal_terrain'],b)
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
    # Compare all bordering GIS faces before a new immutable terrain enters the store.
    from world_model.evidence.la33.verify import neighbour_faces
    existing={}
    for mf in sorted((store/'releases').glob('*.json')):
        if not mf.name.startswith(('plain-interior-v2-la33-', 'plain-interior-v2-ln33-', 'plain-interior-east-', 'coastal-plain-', 'coastal-catchments-', 'inland-plain-42-19-')):
            continue
        man=load_json(mf)
        old_cat=man['summary'].get('catalog')
        if old_cat:
            for row in load_json(store/old_cat):
                existing[row['tile']]=row
    preview={r['tile']:dict(r,terrain=str(files[r['terrain']][0])) for r in products}
    contacts=neighbour_faces(preview,existing|preview,store)
    bad={}
    for pair in contacts:
        if pair['max_step_m']>.8:
            for k in (pair['tile'],pair['adjacent']):
                if k in preview:
                    bad[k]=max(bad.get(k,0.),pair['max_step_m'])
    keep=[]
    for r in products:
        if r['tile'] not in bad:
            keep.append(r)
            continue
        for k in ('construction','receiver_and_restart','terrain'):
            del files[r[k]]
        counts[r['block']]-=r['dry_samples']
        areas[r['block']]-=r['dry_area_km2']
        outcome=next(v for v in plan['outcomes'] if key+'-'+v['id']==r['tile'])
        outcome.update(status='SIDE_JOIN_HELD',reason=f"Adjacent plain margin step {bad[r['tile']]:.6f} m")
        outcome['shared_faces']=[d for d in contacts if r['tile'] in (d['tile'],d['adjacent']) and d['max_step_m']>.8]
    products=keep
    cat=tmp/'catalog.json'
    write(cat,products)
    cname=f'restart/coastal-batches/{key}.json'
    files[cname]=cat,file_identity(cat)
    paths=[round_dir/'carve.py',round_dir/'survey_r1_source.py',round_dir/'install.py',round_dir/'verify.py',round_dir/'location.py',round_dir/'relief.py',HERE/'install.py',EV/'cj30/drain.py',*extra_sources,
           HERE/'alluvium.py',HERE/'alluvial_contacts.py',HERE/'polish.py',EV/'dl29/terrain.py',EV/'st28/more.py',EV.parents[2]/'v3_new_world/modeling/scripts/l3_plains_stage_v153.py',
           EV.parent/'network_first.py',EV.parent/'district_carver.py']
    historical=store/'releases'/(key.replace('plain-interior-v2-','plain-interior-')+'.json')
    summary=dict(catalog=cname,planned=plan['planned'],outcomes=plan['outcomes'],continuous_relief_version=2,
            supersedes=historical.name if historical.exists() else None,
            dry_samples_by_block=counts,dry_area_by_block_km2=areas,
            dry_samples=sum(counts.values()),dry_area_km2=sum(areas.values()),marine_samples=0,
            profile='D-113 weighted seven-site level-plain ranges, D-115 signed ordinary footprints',
            registration_sha256=declared.record()['registry_sha256'],
            source_sha256={p.relative_to(EV.parents[2]).as_posix():file_identity(p)['sha256'] for p in paths})
    if plan.get('requalified_from'):
        parent=store/'releases'/plan['requalified_from']
        original=load_json(parent)['summary']['outcomes']
        assert set(plan['planned']).issubset({r['id'] for r in original if r['status'] in ('SIDE_JOIN_HELD','MORPHOLOGY_HELD')})
        summary['requalified_from']=dict(manifest=parent.name,identity=file_identity(parent))
        for name in ('controls.npz','faces.json'):
            source=tmp/name
            path='restart/whole-LP/plain-interior-contact-controls/'+key+'/'+name
            files[path]=source,file_identity(source)
        for name in ('repair.py','contacts.py','relief_fit.py'):
            source=EV/'lc34'/name
            paths.append(source)
            summary['source_sha256'][source.relative_to(EV.parents[2]).as_posix()]=file_identity(source)['sha256']
    for witness in (HERE/'POLISH_GATE.json',HERE/load_json(HERE/'POLISH_GATE.json')['readback']):
        ident=file_identity(witness)
        files['restart/whole-LP/plain-interior-reference/'+ident['sha256']+'.json']=(witness,ident)
    if plan.get('snapshot'):
        snapshot=EV.parents[2]/plan['snapshot']
        assert snapshot.is_file() and snapshot.resolve().is_relative_to(EV.resolve())
        ident=file_identity(snapshot)
        summary['owner_source']={'path':plan['snapshot'],'sha256':ident['sha256']}
        files['restart/whole-LP/plain-interior-sources/'+ident['sha256']+'.py']=(snapshot,ident)
    for src in paths:
        ident=file_identity(src)
        files['restart/whole-LP/plain-interior-sources/'+ident['sha256']+'.py']=(src,ident)
    receipt=publish(store,key,files,summary,policy,tmp)
    assert file_identity(store/receipt['manifest'])['sha256']==receipt['sha256']
    for path,(_,ident) in files.items():
        assert file_identity(store/path)==ident
    for item in products:
        b=load_json(store/item['construction'])
        assert item['independent']==reader(store/item['terrain'],store/item['receiver_and_restart'],
                                               store/b['prior_terrain'],store/b['coastal_terrain'],b)

if __name__=='__main__':
    main(Path(sys.argv[1]))
