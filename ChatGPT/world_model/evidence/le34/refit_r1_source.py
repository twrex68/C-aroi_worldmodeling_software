"""Restart the eastern opposing-bank corrections from immutable GIS inputs, retaining all failed physical checks."""
import argparse,os,subprocess,sys,tempfile,time,traceback
from pathlib import Path
import numpy as np
import rasterio
from edge_plan import gather
from install import geotiff
from world_model.evidence.cj30.reconcile import bounds,PREC,DEG_M,face
from world_model.evidence.la33.location import WHOLE,POLICY,write
from world_model.evidence.la33.verify import neighbour_faces
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
HERE=Path(__file__).resolve().parent

def controls(store,old,p,r,y):
    west=np.full(len(y),np.nan);options=[[] for _ in y];coasts=[]
    for c in p['contacts']:
        adj=old[c['neighbour']];f=adj['frame'];edge=face(store/adj['terrain'],'E')
        receiver=load_json(store/adj['construction'])
        coast=receiver['coastal_terrain'] if 'coastal_terrain' in receiver else receiver['source']['terrain']
        with np.load(store/adj['receiver_and_restart']) as arc:
            field='terminal_in_coast' if 'terminal_in_coast' in arc else 'marine_destination_in_coast'
            outlets=arc[field][:,-1]
        with rasterio.open(store/coast) as ds:
            stage=ds.read(2).ravel();assert np.all(stage[outlets]==0.)
        if coast not in coasts:coasts.append(coast)
        westlon,south,eastlon,north=c['intersection']
        for row in np.flatnonzero((y>=south-PREC)&(y<=north+PREC)):
            near=np.flatnonzero(abs(edge[1]-y[row])<=1.05*max(r['frame']['dlat_deg'],f['dlat_deg']))
            assert near.size
            for j in near:
                options[row].append((edge[1][j],edge[2][j],edge[3][j],coasts.index(coast),int(outlets[j])))
            west[row]=max(v[2] for v in options[row])+.0031
    return west,options,coasts

def routing(z,source,f,oldf,options):
    with rasterio.open(source) as ds:o=ds.read(1);stage=ds.read(2)
    h,w=z.shape;ow=o.shape[1];base=np.where(np.isfinite(o),o,stage);Z=np.column_stack([z,base]);H,W=Z.shape
    active=np.ones_like(Z,bool);active[:,w:]=np.isfinite(o);ids=np.arange(Z.size,dtype=np.int32).reshape(Z.shape)
    pad=np.pad(Z,1,constant_values=np.nan);rec=ids.copy();steep=np.zeros_like(Z)
    y=f['lat_n']-(np.arange(h)+.5)*f['dlat_deg'];cos=np.cos(np.radians(y))[:,None]
    step=np.r_[np.full(w-1,f['dlon_deg']),.5*(f['dlon_deg']+oldf['dlon_deg']),np.full(ow-1,oldf['dlon_deg'])]
    for dr,dc in ((-1,0),(0,-1),(0,1),(1,0),(-1,-1),(-1,1),(1,-1),(1,1)):
        dx=np.r_[step[0],step] if dc==-1 else np.r_[step,step[-1]]
        distance=np.hypot(dr*f['dlat_deg'],dc*cos*dx[None,:])*DEG_M
        slope=(Z-pad[1+dr:1+dr+H,1+dc:1+dc+W])/distance
        win=active&(slope>steep);steep[win]=slope[win];rec[win]=ids[win]+dr*W+dc
    # Each external receiver is a true dry sample of the adjacent retained raster.
    # Its already-verified signed downstream path ends at this surveyed stage-zero coastal cell.
    extern=[];donor_lon=f['lon_w']+.5*f['dlon_deg']
    for i,choices in enumerate(options):
        for lat,lon,height,which,terminal in choices:
            assert z[i,0]>height,'Adjoining donor could leave its original outlet'
            dist=np.hypot((lon-donor_lon)*np.cos(np.radians(.5*(lat+y[i]))),lat-y[i])*DEG_M
            slope=(z[i,0]-height)/dist
            if slope>steep[i,0]:
                rec[i,0]=Z.size+len(extern);steep[i,0]=slope;extern.append((which,terminal))
    assert np.all(steep[active]>0.),'Unintended physical sink inside corrected terrain'
    n=Z.size+len(extern);links=np.r_[rec.ravel(),np.arange(Z.size,n)]
    for _ in range(n.bit_length()):links=links[links]
    assert np.all(links[:Z.size][~active.ravel()]==ids.ravel()[~active.ravel()])
    allend=links[:Z.size].reshape(Z.shape);assert not np.any(allend[:,w:]>=Z.size)
    end=allend[:,:w];ext=end>=Z.size
    which=np.zeros(z.shape,np.int16);marine=np.zeros(z.shape,np.int32)
    local=end[~ext];assert np.all(local%W>=w)
    target=local//W*ow+local%W-w;assert np.all(stage.ravel()[target]==0.)
    marine[~ext]=target
    if ext.any():
        tabs=np.asarray(extern,np.int32)[end[ext]-Z.size];which[ext]=1+tabs[:,0];marine[ext]=tabs[:,1]
    return dict(receiver_in_join=rec[:,:w],outlet_coast=which,terminal_in_coast=marine,external_receivers=np.asarray(extern,np.int32).reshape(-1,2)),int(ext.sum())

def interval_area(w,s,e,n):
    return (DEG_M/1000.)**2*(180./np.pi)*(e-w)*(np.sin(np.radians(n))-np.sin(np.radians(s)))

def residual(f,cs,western):
    a=bounds(f);yy=sorted({a['N'],a['S'],*(v for c in cs for v in (c['intersection'][1],c['intersection'][3]))})
    pieces=[]
    for s,n in zip(yy,yy[1:]):
        if n-s<=PREC:continue
        mid=.5*(n+s);current=max([a['W']]+[c['intersection'][2] for c in cs if c['intersection'][1]<mid<c['intersection'][3]])
        if western-current>PREC:pieces.append(dict(bounds=[current,s,western,n],area_km2=interval_area(current,s,western,n)))
    return pieces

def build(p,old,east,store,root,tmp):
    r=p['source'];b=load_json(store/r['construction']);declared.require_inside('lp',r['native_bbox'],root=root)
    f0=r['frame'];a=bounds(f0);west=max(c['intersection'][2] for c in p['contacts'])
    f=dict(f0,lon_w=west,dlon_deg=(a['E']-west)/f0['W'])
    y=f['lat_n']-(np.arange(f['H'])+.5)*f['dlat_deg'];x=f['lon_w']+(np.arange(f['W'])+.5)*f['dlon_deg']
    target,options,coasts=controls(store,old,p,r,y)
    with rasterio.open(store/r['terrain']) as ds:z0=ds.read(1)
    np.savez(tmp/'input.npz',z=z0,west=target);write(tmp/'frame.json',f)
    py=root/'ChatGPT/world_model/.venv/Scripts/python.exe'
    subprocess.run([str(py),'-B',str(HERE/'edge_form.py'),str(tmp)],check=True)
    z=np.load(tmp/'fitted.npy');fit=load_json(tmp/'fit.json');assert np.array_equal(z[:,-1],z0[:,-1])
    pieces=residual(f0,p['contacts'],west)
    desc=dict(registry=declared.record()['registry_sha256'],site=b['id'],old_tile=r['tile'],source_terrain=r['terrain'],source_sha=file_identity(store/r['terrain']),frame=f,original_frame=f0,contacts=p['contacts'],
              block=r['block'],supplied_coasts=[b['source_terrain'],*coasts],pending_slivers=pieces,area_unbuilt_km2=sum(v['area_km2'] for v in pieces),windows=fit['windows'],failed_shape=fit['failed'])
    independent=routing(z,store/b['source_terrain'],f,old[b['source_tile']]['frame'],options)
    drain,ext=independent
    # The original source has an independently qualified strict receiver field. The fitted
    # terrain is identical at the first eastern column, and its center spacing has changed.
    # Check that the narrower sampling still leaves the old western coastal face downhill inward.
    with rasterio.open(store/b['source_terrain']) as ds:
        old_edge=ds.read(1)[:,0]
        assert np.all(z[:,-1]>old_edge),'Eastern interface allows an original coastal donor to reverse'
    np.savez_compressed(tmp/'terrain.npz',land_height_m=z,water_surface_m=np.full_like(z,np.nan),latitude=y,longitude=x,**drain)
    geotiff(tmp/'terrain.tif',tmp/'terrain.npz',dict(id=b['id'],frame=f,district=r['district'],block=r['block']))
    new=dict(r,frame=f,terrain=str(tmp/'terrain.tif'));before={k:v for k,v in east.items() if k!=r['tile']}
    checks=neighbour_faces({r['tile']:new},old|before|{r['tile']:new},store)
    assert sum(j['primary'] for j in checks)==1
    desc.update(joins=checks,maximum_face_m=max(v['max_step_m'] for v in checks),physical_westward_cells=ext,physical_total=z.size)
    with rasterio.open(tmp/'terrain.tif') as ds,np.load(tmp/'terrain.npz') as saved:
        fresh,ext2=routing(ds.read(1),store/b['source_terrain'],f,old[b['source_tile']]['frame'],options)
        assert ext==ext2 and all(np.array_equal(value,saved[k]) for k,value in fresh.items())
    wr=bounds(f)
    for rr in (old|before).values():
        facebox=bounds(rr['frame'])
        assert min(wr['E'],facebox['E'])-max(wr['W'],facebox['W'])<=PREC or min(wr['N'],facebox['N'])-max(wr['S'],facebox['S'])<=PREC
    desc['status']='REFIT_CORE_VERIFIED' if not (fit['failed'] or desc['maximum_face_m']>.8) else 'REFIT_HELD'
    return desc

def main(work,out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',WHOLE,root=root)
    policy=load_json(POLICY);store=Path(policy['destination']);old,east,plans=gather(store)
    work.mkdir(parents=True,exist_ok=True);start=time.monotonic();done=[]
    for i,(tile,site) in enumerate(sorted(plans.items())):
        key='eastern-contact-refit-v1-'+tile.split('-')[-1];manifest=store/'releases'/(key+'.json')
        if manifest.exists():continue
        with tempfile.TemporaryDirectory(dir=work) as tmp:
            tmp=Path(tmp)
            try:result=build(site,old,east,store,root,tmp)
            except (AssertionError,ValueError) as error:
                result=dict(status='REFIT_HELD',site=tile,physical_failure=str(error),trace=traceback.format_exc(),contacts=site['contacts'])
            write(tmp/'result.json',result);folder='restart/whole-LP/eastern-contacts/'+key;files={folder+'/result.json':(tmp/'result.json',file_identity(tmp/'result.json'))}
            if result['status']=='REFIT_CORE_VERIFIED':
                for ext in ('tif','npz'):
                    source=tmp/('terrain.'+ext);files[folder+'/terrain.'+ext]=(source,file_identity(source))
            for source in (Path(__file__),HERE/'edge_form.py',HERE/'edge_plan.py'):
                h=file_identity(source);files['restart/whole-LP/plain-interior-sources/'+h['sha256']+'.py']=(source,h)
            rec=publish(store,key,files,dict(site=tile,status=result['status'],result=folder+'/result.json',eligible_for_whole_sheet=False),policy,tmp)
            for path,(_,identity) in files.items():assert file_identity(store/path)==identity
            done.append(dict(site=tile,status=result['status'],manifest=rec['manifest']));write(out/'RECOVERY.json',dict(batch=done,census=len(plans)))
        if time.monotonic()-start>190:break
    if not done:write(out/'RECOVERY.json',dict(batch=[],census=len(plans)))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('work','out'):p.add_argument('--'+k,type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.work,a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
