"""Curved open-channel fall fronts through approved stations; width is unselected."""
from pathlib import Path
import numpy as np
from scipy.sparse import diags
from scipy.sparse.linalg import cg
from scipy import ndimage as ndi
import inventory_carrand_v4 as inv
import carrand_channel_graph_v1 as graphlib
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_falls_fronts_v1.json'

def contours(z,wet,level,cy,cx,dy,dx):
    out=[];h,w=z.shape
    for tri in [((0,0),(0,1),(1,1)),((0,0),(1,1),(1,0))]:
        ok=np.ones((h-1,w-1),bool)
        for y,x in tri:ok &= wet[y:y+h-1,x:x+w-1]
        vals=np.stack([z[y:y+h-1,x:x+w-1] for y,x in tri],axis=-1)
        ok &= (np.min(vals,axis=-1)<level)&(np.max(vals,axis=-1)>=level)
        iy,ix=np.nonzero(ok);v=vals[ok];p=np.array([np.c_[cy+(iy+y)*dy,cx+(ix+x)*dx] for y,x in tri]).transpose(1,0,2)
        hits=[[] for _ in range(len(v))]
        for a,b in [(0,1),(1,2),(2,0)]:
            which=np.flatnonzero((v[:,a]<level)!=(v[:,b]<level));f=(level-v[which,a])/(v[which,b]-v[which,a]);q=p[which,a]+f[:,None]*(p[which,b]-p[which,a])
            for i,point in zip(which,q):hits[i].append(point.tolist())
        out.extend(v for v in hits if len(v)==2)
    return np.array(out,float)

def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError(k)
    control=load_json(paths['falls']);falls=control['falls'];box=falls['registered_bbox'];oy,ox=control['patch']['native_origin_yx']
    with np.load(paths['patch'],allow_pickle=False) as a:original=a['wet_after']
    ny=int(np.ceil((box['y1']-box['y0'])*cfg['subcells_per_native']));nx=int(np.ceil((box['x1']-box['x0'])*cfg['subcells_per_native']));dy=(box['y1']-box['y0'])/ny;dx=(box['x1']-box['x0'])/nx;cy=box['y0']+dy/2;cx=box['x0']+dx/2
    ys=cy+np.arange(ny)*dy;xs=cx+np.arange(nx)*dx;wet=original[np.floor(ys[:,None]+.5).astype(int)-oy,np.floor(xs[None,:]+.5).astype(int)-ox]
    # Both west/incoming and north/east/outgoing ports remain wet. The scalar
    # only lays out fronts; it is not velocity, water elevation or a dam mask.
    up=np.zeros_like(wet);up[:,0]=wet[:,0];down=np.zeros_like(wet);down[0,:]=wet[0,:];down[-1,:]=wet[-1,:];down[:,-1]=wet[:,-1];down&=~up
    if not up.any() or not down.any():raise ValueError('Missing physical opening')
    world,frame=inv.geometry(load_json(paths['geometry']));t=frame.transform;fine_t=(t[0]+t[1]*cx+t[2]*cy,t[1]*dx,t[2]*dy,t[3]+t[4]*cx+t[5]*cy,t[4]*dx,t[5]*dy)
    metric,index,yy,xx=graphlib.graph(wet,[0,0],fine_t,world.planet.radius_m);weights=metric.copy();weights.data=1/weights.data**2;total=np.asarray(weights.sum(axis=1)).ravel();lap=diags(total)-weights
    fixed=(up|down)[wet];values=np.zeros(int(wet.sum()));values[down[wet]]=1.;unknown=~fixed;matrix=lap[unknown][:,unknown].tocsr();rhs=-(lap[unknown][:,fixed]@values[fixed]);iterations=[]
    answer,info=cg(matrix,rhs,x0=np.full(unknown.sum(),.5),rtol=1e-10,atol=1e-8,maxiter=2500,M=diags(1/matrix.diagonal()),callback=lambda _:iterations.append(1))
    if info:raise ValueError('Front-layout interpolation did not converge')
    values[unknown]=answer;z=np.full(wet.shape,np.nan);z[wet]=values
    def sample(p):
        fy=(p[0]-cy)/dy;fx=(p[1]-cx)/dx;y=int(np.floor(fy));x=int(np.floor(fx));fy-=y;fx-=x
        if fx>=fy:return (1-fx)*z[y,x]+(fx-fy)*z[y,x+1]+fy*z[y+1,x+1]
        return (1-fy)*z[y,x]+fx*z[y+1,x+1]+(fy-fx)*z[y+1,x]
    rows=[];arrays=dict(wet=wet,potential=z,incoming_port=up,outgoing_port=down,fine_origin_native_yx=np.array([cy,cx]),fine_step_native_yx=np.array([dy,dx]));checks={}
    previous=-1.
    for step in falls['steps']:
        level=float(sample(step['native_yx']));segments=contours(z,wet,level,cy,cx,dy,dx)
        if not len(segments):raise ValueError('No front')
        a=segments[:,0];b=segments[:,1];la=np.radians(t[3]+t[4]*a[:,1]+t[5]*a[:,0]);lb=np.radians(t[3]+t[4]*b[:,1]+t[5]*b[:,0]);dl=np.radians(t[1]*(b[:,1]-a[:,1])+t[2]*(b[:,0]-a[:,0]));h=np.sin((lb-la)/2)**2+np.cos(la)*np.cos(lb)*np.sin(dl/2)**2;length=float(np.sum(2*world.planet.radius_m*np.arcsin(np.sqrt(np.clip(h,0,1)))/1000))
        low=wet&(z<level);labels,_=ndi.label(low,ndi.generate_binary_structure(2,1));touching=set(labels[up]);touching.discard(0);bypass=any(v in touching for v in labels[down])
        checks[step['id']+'_ordered']=previous<level<1;checks[step['id']+'_no_incoming_to_outgoing_bypass']=not bypass;checks[step['id']+'_inside_author_box']=np.all((segments[:,:,0]>=box['y0'])&(segments[:,:,0]<=box['y1'])&(segments[:,:,1]>=box['x0'])&(segments[:,:,1]<=box['x1']))
        previous=level;arrays[step['id']+'_segments_native_yx']=segments
        rows.append(dict(**step,layout_scalar=level,total_wet_front_length_km=length,width_approved=False,segment_count=len(segments),station_preserved=True,scope='Curved front across existing open water; wet-front arclength, not a new physical-width ruling.'))
    checks['unchanged_native_wet_footprint']=np.array_equal(wet,original[np.floor(ys[:,None]+.5).astype(int)-oy,np.floor(xs[None,:]+.5).astype(int)-ox])
    checks['no_water_mask_closure']=np.count_nonzero(up)>0 and np.count_nonzero(down)>0
    checks['interpolation_converged']=info==0 and np.max(abs(matrix@answer-rhs))<1e-5
    payload=report.with_name('CARRAND_FALLS_FRONTS_CANDIDATE_v1.npz')
    with payload.open('xb') as f:np.savez_compressed(f,**arrays)
    dest=report.with_name('CARRAND_FALLS_FRONTS_CANDIDATE_v1.json')
    write_new_json(dest,dict(schema='carrand-falls-fronts-candidate-v1',inputs=cfg['inputs'],fronts=rows,checks={k:bool(v) for k,v in checks.items()},payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),iterations=len(iterations),fine_grid_shape=[ny,nx],fine_cell_size_km_at_centre=[world.planet.radius_m*abs(np.deg2rad(fine_t[5]))/1000,world.planet.radius_m*abs(np.deg2rad(fine_t[1]))*np.cos(np.deg2rad(t[3]+t[5]*(box['y0']+box['y1'])/2))/1000],
        authority_conflict='R15-1 explicitly gives approximately 20 miles (32.2 km) physical width and says the map exaggerates it. The accepted full-open channel and preserved mapped banks give longer fronts. Author clarification is required before choosing physical width or reshaping local banks. The later 4 km was an unapproved proposal.',
        scope='Front-layout candidate only. Five accepted centre stations and box preserved; curves span all current wet routes, including the northward turn. No land barrier, new water mask, bed, hydraulic solve or width adoption.',physical_width_approved=False,terrain_adopted=False))
    write_new_json(report,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),front_lengths_km=[r['total_wet_front_length_km'] for r in rows]))
if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),Path(graphlib.__file__))))
