"""Reopen corrected eastern cores and record the complete geographic and downstream evidence independently."""
import argparse,hashlib,json,os,tempfile,traceback
from pathlib import Path
import numpy as np
import rasterio
from edge_plan import gather
from edge_install import controls,routing,residual,interval_area
from install import raw_receivers
from world_model.evidence.cj30.reconcile import bounds,PREC,DEG_M
from world_model.evidence.la33.location import POLICY,WHOLE,EV,write
from world_model.evidence.la33.verify import neighbour_faces
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

def main(work,out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',WHOLE,root=root)
    policy=load_json(POLICY);store=Path(policy['destination']);old,east,plan=gather(store)
    lim=load_json(EV.parent/'profiles/level_plain_registered_ranges_v2.json')['referee_ranges']
    qualified={};holds={};rows={};manifests={}
    for tile,p in sorted(plan.items()):
        r=p['source'];name='eastern-contact-refit-v1-'+tile.split('-')[-1];mf=store/'releases'/(name+'.json')
        assert mf.is_file(),'Recovery dispatcher is still publishing.'
        m=load_json(mf);rec=m['summary'];manifests[mf.name]=file_identity(mf)
        for rel,ident in m['files'].items():assert file_identity(store/rel)==ident
        result=load_json(store/rec['result']);assert rec['site']==tile
        if rec['status']!='REFIT_CORE_VERIFIED':
            holds[tile]=dict(physical_failure=result.get('physical_failure'),shape=result.get('failed_shape'),max_step_m=result.get('maximum_face_m'));continue
        f=result['frame'];b=load_json(store/r['construction']);declared.require_inside('lp',r['native_bbox'],root=root)
        orig=r['frame'];a=bounds(f);src=bounds(orig)
        assert abs(a['E']-src['E'])<PREC and a['N']==src['N'] and a['S']==src['S'] and a['W']>=src['W']
        pieces=residual(orig,p['contacts'],a['W']);assert pieces==result['pending_slivers']
        base=Path(rec['result']).parent;terrain=(base/'terrain.tif').as_posix();npz=(base/'terrain.npz').as_posix()
        with rasterio.open(store/terrain) as ds,np.load(store/npz) as pack:
            z=ds.read(1);assert ds.units==('m','m') and np.array_equal(z,pack['land_height_m']) and np.isnan(ds.read(2)).all()
            lon=ds.transform.c+(np.arange(ds.width)+.5)*ds.transform.a;y=ds.transform.f+(np.arange(ds.height)+.5)*ds.transform.e
            assert np.array_equal(lon,pack['longitude']) and np.array_equal(y,pack['latitude'])
            target,options,coasts=controls(store,old,p,r,y)
            actual,west=routing(z,store/b['source_terrain'],f,old[b['source_tile']]['frame'],options)
            assert all(np.array_equal(pack[k],v) for k,v in actual.items())
            assert result['physical_westward_cells']==west and result['physical_total']==ds.height*ds.width
            # Verify every previous eastern dry receiver against the corrected geometry (the
            # immediate eastern neighbor may move a fraction of a fine cell longitudinally).
            prior=old[b['source_tile']]['frame']
            with rasterio.open(store/b['source_terrain']) as od:
                original=od.read(1);water=od.read(2);height=np.where(np.isfinite(original),original,water)
                dry=np.isfinite(original);dy=prior['dlat_deg']*DEG_M;dx=prior['dlon_deg']*DEG_M*np.cos(np.radians(y))
                origrec=raw_receivers(height,dry,dy,dx)
                ri,ci=np.divmod(np.maximum(origrec[:,0],0),od.width);rr=np.arange(ds.height)
                drop=height[:,0]-height[ri,ci];active=dry[:,0]
                best=np.divide(drop,np.hypot((ri-rr)*dy,ci*dx),out=np.zeros_like(drop),where=drop>0.)
                for delta in (-1,0,1):
                    dest=rr+delta;ok=(dest>=0)&(dest<ds.height)&active;take=rr[ok];j=dest[ok]
                    dist=np.hypot(delta*dy,.5*(f['dlon_deg']+prior['dlon_deg'])*DEG_M*np.cos(np.radians(y[take])))
                    assert np.all((height[take,0]-z[j,-1])/dist<=best[take]),'Original coastal donor acquired a new downhill receiver'
        assert all(lo<=w['measures'][k]<=hi for w in result['windows'] for k,(lo,hi) in lim.items())
        rows[tile]=dict(r,terrain=terrain,frame=f)
        for other,v in (old|{k:t for k,t in east.items() if k!=tile}).items():
            g=bounds(v['frame'])
            assert min(a['E'],g['E'])-max(a['W'],g['W'])<=PREC or min(a['N'],g['N'])-max(a['S'],g['S'])<=PREC
        if pieces:
            holds[tile]=dict(reason='A narrow side strip outside the uniform edge still needs its physical terrain.',area_km2=sum(v['area_km2'] for v in pieces))
        else:
            qualified[tile]=dict(terrain=terrain,receiver_and_restart=npz,block=r['block'],original=r['terrain'],frame=f,samples=z.size,
                 area_km2=interval_area(a['W'],a['S'],a['E'],a['N']),westward_samples=west,source_manifest=mf.name)
    joins=neighbour_faces(rows,old|east|rows,store)
    assert all(j['max_step_m']<=.800001 for j in joins)
    for k in qualified:assert any(j['tile']==k and j['primary'] for j in joins)
    result=dict(census=len(plan),complete=qualified,held=holds,geographic_joins=joins,manifests=manifests,registry=declared.record()['registry_sha256'])
    assert len(qualified)+len(holds)==len(plan)
    work.mkdir(parents=True,exist_ok=True)
    key='eastern-contact-review-'+hashlib.sha256(json.dumps(result,sort_keys=True).encode()).hexdigest()[:12]
    path='restart/whole-LP/eastern-contacts/'+key+'.json'
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        tmp=Path(tmp);f=tmp/'index.json';write(f,result);r=publish(store,key,{path:(f,file_identity(f))},dict(index=path,qualified=len(qualified),held=len(holds)),policy,tmp)
    write(out/'VERIFIED.json',dict(**result,index=path,manifest=r['manifest']))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('work','out'):p.add_argument('--'+k,type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.work,a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
