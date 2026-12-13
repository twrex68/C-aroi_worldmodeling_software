"""Audit the east-facing GIS grids and the complete physical route into the existing zero-stage marine samples."""
import os,sys
from collections import Counter
from pathlib import Path
import numpy as np
import rasterio
import cearoi_metric_v1 as planet
from world_model.evidence.la33.location import WHOLE,EV,POLICY,write
from world_model.evidence.la33.verify import neighbour_faces
from world_model.lp_production_store import store_lock,publish
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
sys.path.insert(0,str(EV/'st28'))
from more import geotiff,BANDS
HERE=Path(__file__).resolve().parent

def raw_receivers(z,active,dy,dx):
    h,w=z.shape;ids=np.arange(h*w,dtype=np.int32).reshape(h,w)
    links=np.full((h,w),-1,np.int32);slopes=np.zeros_like(z,float)
    pad=np.pad(z,1,constant_values=np.nan)
    for v,u in ((-1,0),(0,-1),(0,1),(1,0),(-1,-1),(-1,1),(1,-1),(1,1)):
        step=(z-pad[1+v:1+v+h,1+u:1+u+w])/np.hypot(v*dy,u*dx[:,None])
        mask=active&(step>slopes)
        links[mask]=ids[mask]+v*w+u;slopes[mask]=step[mask]
    return links

def check(store,terrain,packet,b):
    declared.require_inside('lp',b['native_bbox'],root=Path(os.environ['CEAROI_ROOT']))
    old=store/b['source_terrain']
    with rasterio.open(terrain) as ds,rasterio.open(old) as original,np.load(packet) as q:
        assert ds.descriptions==original.descriptions==BANDS and ds.units==('m','m')
        np.testing.assert_allclose([ds.bounds.right,ds.bounds.bottom,ds.bounds.top],[original.bounds.left,original.bounds.bottom,original.bounds.top],atol=3.e-12,rtol=0.)
        z=ds.read(1);prior=original.read(1);stage=original.read(2);h,w=z.shape;ow=prior.shape[1]
        assert np.isfinite(z).all() and np.array_equal(q['land_height_m'],z) and np.isnan(ds.read(2)).all()
        base=np.where(np.isfinite(prior),prior,stage);allz=np.column_stack((z,base));active=np.ones_like(allz,bool);active[:,w:]=np.isfinite(prior)
        lat=ds.transform.f+(np.arange(h)+.5)*ds.transform.e
        dx=ds.transform.a*planet.KM_PER_DEG*1000*np.cos(np.radians(lat));dy=-ds.transform.e*planet.KM_PER_DEG*1000
        rec=raw_receivers(allz,active,dy,dx);before=raw_receivers(base,np.isfinite(prior),dy,dx)
        assert np.array_equal(rec[:,w:],np.where(before>=0,(before//ow)*(ow+w)+before%ow+w,-1))
        with np.load(store/b['source_packet']) as source_packet:
            stored=source_packet['receiver']
        ids0=np.arange(prior.size).reshape(prior.shape)
        historical=np.where(np.isfinite(prior),stored,ids0).ravel()
        physical=np.where(np.isfinite(prior),before,ids0).ravel()
        assert (historical>=0).all() and (physical>=0).all()
        for _ in range(prior.size.bit_length()):
            historical=historical[historical];physical=physical[physical]
        assert np.array_equal(physical,historical),'archived and original coastal outlet disagree'
        row,col=np.divmod(rec[:,:w],ow+w)
        assert np.array_equal(row-np.arange(h)[:,None],q['receiver_delta_row']) and np.array_equal(col-np.arange(w)[None,:],q['receiver_delta_col'])
        ids=np.arange(rec.size).reshape(rec.shape);dest=np.where(active,rec,ids).ravel()
        assert (dest>=0).all()
        for _ in range(rec.size.bit_length()):dest=dest[dest]
        assert not active.ravel()[dest].any()
        final=dest.reshape(rec.shape)[:,:w];marine=final//(ow+w)*ow+final%(ow+w)-w
        assert np.array_equal(marine,q['terminal_in_coast']) and np.all(stage.ravel()[marine]==0.)
        return dict(cells=z.size,old_unchanged=before.size,marine_terminals=len(np.unique(marine)),primary_step_m=float(np.max(np.abs(z[:,-1]-prior[:,0]))),
                    area_km2=float(w*dy*dx.sum()/1e6))

def main(tmp):
    policy=load_json(POLICY);store=Path(policy['destination'])
    with store_lock(store/'restart/whole-LP/plain-interior-contacts.lock',timeout=150):
        plan=load_json(tmp/'work.json');key=plan['key'];products=[];files={}
        old={}
        for mf in sorted((store/'releases').glob('*.json')):
            if not mf.name.startswith(('plain-interior-v2-la33-','plain-interior-v2-ln33-','plain-interior-east-', 'coastal-plain-','coastal-catchments-','inland-plain-42-19-')):continue
            cat=load_json(mf)['summary'].get('catalog')
            if cat:
                for r in load_json(store/cat):old[r['tile']]=r
        for result in plan['outcomes']:
            if result['status']!='VERIFIED':continue
            k=result['id'];folder=tmp/k;b=load_json(folder/'construction.json');n=key+'-'+k
            block=b['block'].replace('/','-');tif=folder/'terrain.tif';packet=folder/'terrain.npz'
            geotiff(tif,packet,dict(id=n,frame=b['frame'],district=b['district'],block=b['block']))
            qc=check(store,tif,packet,b);assert qc['cells']==b['dry_samples'] and qc['primary_step_m']<.02
            r=dict(tile=n,block=b['block'],district=b['district'],frame=b['frame'],native_bbox=b['native_bbox'],
                   source_tile=b['source_tile'],source_terrain=b['source_terrain'],dry_samples=b['dry_samples'],dry_area_km2=b['dry_area_km2'],independent=qc,
                   terrain='terrain/'+block+'/'+n+'-50m.tif',receiver_and_restart='restart/'+block+'/'+n+'/terrain.npz',construction='restart/'+block+'/'+n+'/construction.json')
            files[r['terrain']]=(tif,file_identity(tif));files[r['receiver_and_restart']]=(packet,file_identity(packet));files[r['construction']]=(folder/'construction.json',file_identity(folder/'construction.json'))
            for suffix in ('controls.npz','faces.json'):
                path=str(Path(r['construction']).parent.as_posix()+'/'+suffix)
                files[path]=(folder/suffix,file_identity(folder/suffix))
            products.append(r)
        preview={r['tile']:dict(r,terrain=str(files[r['terrain']][0])) for r in products}
        checks=neighbour_faces(preview,old|preview,store);bad={}
        for pair in checks:
            if pair['max_step_m']>.8:
                for n in (pair['tile'],pair['adjacent']):
                    if n in preview:bad.setdefault(n,[]).append(pair)
        keep=[]
        for r in products:
            if r['tile'] not in bad:keep.append(r);continue
            outcome=next(v for v in plan['outcomes'] if key+'-'+v['id']==r['tile'])
            outcome.update(status='SIDE_JOIN_HELD',reason='Adjacent relief exceeds the 0.8 m limit',shared_faces=bad[r['tile']])
            for path in list(files):
                if r['tile'] in path:del files[path]
        products=keep;cat='restart/coastal-batches/'+key+'.json';out=tmp/'catalog.json';write(out,products);files[cat]=out,file_identity(out)
        for source in [HERE/'carve.py',HERE/'east.py',HERE/'install.py',HERE/'survey_r1_source.py',EV/'la33/alluvium.py',EV/'lc34/repair.py',EV/'lc34/contacts.py']:
            ident=file_identity(source);files['restart/whole-LP/plain-interior-sources/'+ident['sha256']+'.py']=(source,ident)
        s=dict(catalog=cat,planned=plan['planned'],outcomes=plan['outcomes'],dry_area_km2=sum(r['dry_area_km2'] for r in products),
            dry_samples=sum(r['dry_samples'] for r in products),source_sha256=file_identity(HERE/'east.py')['sha256'],
            contacts=[p for p in checks if p['tile'] not in bad and p['adjacent'] not in bad],registry=declared.record()['registry_sha256'])
        receipt=publish(store,key,files,s,policy,tmp)
        for r in products:
            b=load_json(store/r['construction'])
            assert check(store,store/r['terrain'],store/r['receiver_and_restart'],b)==r['independent']
        return receipt
if __name__=='__main__':main(Path(sys.argv[1]))
