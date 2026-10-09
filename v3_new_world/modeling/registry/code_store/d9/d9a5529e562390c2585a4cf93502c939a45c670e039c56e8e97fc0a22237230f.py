"""Bounded procedural distributary pilot, not a sediment or tidal simulation.
Uses final surfaces at two recorded generic delta mouths, fixed coast and protections.
No production outputs are changed. See notes/delta_derivation_v1.md.
"""
from pathlib import Path
import sys,json,time,heapq,hashlib
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'ChatGPT/.python-packages'))
sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
import numpy as np
from scipy import ndimage
from PIL import Image,ImageDraw,ImageFont
import cearoi_native_geom_v1 as G
import render_audit_v1 as R
RF=ROOT/'v3_new_world/modeling/intermediates/rf1';OUT=ROOT/'ChatGPT/s12v2 audit/experiments/delta_v2'
OFF=[(a,b) for a in [-1,0,1] for b in [-1,0,1] if a or b]

def dijkstra(cost,apex,A):
    h,w=cost.shape;dist=np.full((h,w),np.inf);prev=np.full((h,w),-1,np.int32);dist[apex]=0;heap=[(0,apex[0],apex[1])]
    lengths=[np.linalg.norm(A@np.array([dy,dx])) for dy,dx in OFF]
    while heap:
        val,y,x=heapq.heappop(heap)
        if val!=dist[y,x]:continue
        for (dy,dx),ln in zip(OFF,lengths):
            ny,nx=y+dy,x+dx
            if ny<0 or nx<0 or ny>=h or nx>=w or not np.isfinite(cost[ny,nx]):continue
            q=val+ln*.5*(cost[y,x]+cost[ny,nx])
            if q<dist[ny,nx]:dist[ny,nx]=q;prev[ny,nx]=y*w+x;heapq.heappush(heap,(q,ny,nx))
    return dist,prev
def path_to(prev,end,apex):
    h,w=prev.shape;p=[end];y,x=end
    for _ in range(h*w):
        if (y,x)==apex:return p[::-1]
        idx=int(prev[y,x])
        if idx<0:return []
        y,x=divmod(idx,w);p.append((y,x))
    raise RuntimeError('predecessor cycle')

def main():
    OUT.mkdir(exist_ok=False);report=[];start=time.perf_counter()
    for slug,tag in [('ela_tarem','20260929_r1'),('karas_guran','20260929_v1')]:
        t=time.perf_counter();info=json.loads((RF/f'heights_v17_{tag}_{slug}'/f'{slug}_heights_v17.json').read_text())
        rec=max(info['stage']['deltas'],key=lambda x:x['q_m3s']);cy,cx=rec['y'],rec['x'];n=96;y0=cy-n//2;x0=cx-n//2;sl=np.s_[y0:y0+n,x0:x0+n]
        src=RF/f'drainage_integrity_{tag}_{slug}'/f'{slug}_elev_integrity.npy';zn=np.array(np.load(src,mmap_mode='r')[sl]);p=np.load(RF/info['inputs']['partition']/f'{slug}_partition.npz');cl=p['cls'][sl];lid=p['lake_id'][sl]
        factor=4;z=ndimage.zoom(zn,factor,order=1);cls=ndimage.zoom(cl,factor,order=0);water=np.isin(cls,[0,1,2])|(ndimage.zoom(lid,factor,order=0)>0)
        nt=G.NativeTransform.from_json(RF/f'c1/refit_drymatched_20260918/{slug}/candidate_transform.json');ns,ew=nt.world_px_km(float(nt.latlon(cy,cx)[0]));A=np.diag([ns,float(ew)])@nt.jacobian()/factor;dy,dx=np.linalg.norm(A,axis=0)
        Y,X=np.indices(z.shape);oy=ox=n*factor/2;d0=np.hypot(A[0,0]*(Y-oy)+A[0,1]*(X-ox),A[1,0]*(Y-oy)+A[1,1]*(X-ox))
        # Confine the candidate to the existing generic delta radius, with no new coast.
        protect=~np.isin(cls,[12,11])|water
        allowed=(d0<rec['radius_km'])&~protect&(z<30)&(z>0)
        distwater=ndimage.distance_transform_edt(~water,sampling=(dy,dx))
        candidates=allowed&(distwater>rec['radius_km']*.2)&(distwater<rec['radius_km']*.65)
        if not candidates.any():
            report.append(dict(slug=slug,status='no valid lowland apex',source_record=rec));continue
        # An explicitly procedural candidate: favour the lowest inland corridor, not a claimed active inlet.
        score=np.where(candidates,z+abs(distwater-rec['radius_km']*.4)*.15,np.inf);apex=tuple(int(i) for i in np.unravel_index(np.argmin(score),z.shape))
        shore=allowed&ndimage.binary_dilation(water);ys,xs=np.nonzero(shore)
        cost=np.where(allowed,1+z/3,np.inf);dist,prev=dijkstra(cost,apex,A)
        chosen=[]; paths=[]
        # Pick connected outlets with physical separation; maximum four, not an optimized sweep.
        order=np.argsort(dist[ys,xs])
        for j in order:
            ep=(int(ys[j]),int(xs[j]))
            if not np.isfinite(dist[ep]):continue
            if any(np.linalg.norm(A@(np.array(ep)-q))<rec['radius_km']*.22 for q in chosen):continue
            path=path_to(prev,ep,apex)
            if len(path)>8:chosen.append(np.array(ep));paths.append(path)
            if len(paths)>=4:break
        out=z.copy();channel=np.zeros(z.shape,bool);floors=np.full(z.shape,np.inf);branch=[]
        for path in paths:
            arr=np.array(path);yy,xx=arr.T;segments=np.linalg.norm((A@np.diff(arr,axis=0).T).T,axis=1);cum=np.r_[0,np.cumsum(segments)];L=cum[-1]
            target=.1+.08*(L-cum);floor=np.maximum(.05,np.minimum.accumulate(np.minimum(z[yy,xx],target)))
            for (y,x),f in zip(path,floor):floors[y,x]=min(floors[y,x],f);channel[y,x]=True
            branch.append(dict(endpoint_yx=path[-1],length_km=float(L),reaches_existing_water=bool(shore[path[-1]]),path_yx=path))
        if channel.any():
            dc,ind=ndimage.distance_transform_edt(~channel,sampling=(dy,dx),return_indices=True);near=floors[tuple(ind)];strength=np.maximum(0,1-dc/.8)**2
            cut=np.clip(z-near,0,8)*strength;cut[~allowed]=0;out=z-cut
        else:cut=np.zeros_like(z)
        # Recheck after overlapping branch cuts; connectivity in the design is not a full D8 discharge proof.
        for b in branch:
            arr=np.array(b['path_yx']);e=out[arr[:,0],arr[:,1]];b['final_max_adverse_step_m']=float(max(0,np.diff(e).max()));b['monotone_within_0_1m']=bool(np.diff(e).max()<=.1)
        changed=np.abs(out-z)>1e-5
        m=dict(_meta='delta_pilot_v2 procedural local candidate; not sediment physics, not accepted',slug=slug,source_record=rec,source=str(src.relative_to(ROOT)),crop_yxhw=[y0,x0,n,n],source_window_sha256=hashlib.sha256(zn.tobytes()).hexdigest(),upsample_factor=factor,local_axes_km=[float(dy),float(dx)],apex_yx=apex,branches=branch,changed_cells=int(changed.sum()),changed_fraction=float(changed.mean()),max_cut_m=float(cut.max()),mean_cut_changed_m=float(cut[changed].mean()) if changed.any() else 0,water_bitexact=bool(np.array_equal(out[water],z[water])),protected_bitexact=bool(np.array_equal(out[protect],z[protect])),seconds=time.perf_counter()-t,limitations=['apex inferred from lowland corridor, not final upstream discharge','4x interpolation creates no independent topographic observations','Dijkstra split paths are a geometric candidate, not sediment conservation','8 m cut budget can leave adverse slopes; failures must reject rollout','local orthogonal EDT width approximates full affine metric; path lengths use full matrix'])
        np.savez_compressed(OUT/f'{slug}_delta.npz',baseline_native=zn,baseline=z,candidate=out,water=water,protection=protect,channels=channel,cut=cut,_meta=json.dumps(m))
        # Native frame, same fixed height colours 0–30 m so differences in metres remain legible.
        def display(a):
            v=np.clip(a/30,0,1);im=np.stack([150+80*v,185+30*v,160+30*v],-1);sh=R.shade(a,float(np.sqrt(dy*dx)),315,35,15);im=np.uint8(np.clip(im*(.6+.55*sh[:,:,None]),0,255));im[water]=[120,160,205];return Image.fromarray(im).resize((512,512),Image.Resampling.NEAREST)
        cv=Image.new('RGB',(1536,600),'#f5f5f3');d=ImageDraw.Draw(cv)
        for i,a in enumerate([z,out,cut]):
            if i<2:im=display(a)
            else:
                im=np.zeros((*a.shape,3),np.uint8)+235;im[:,:,0]=np.uint8(235*np.ones(a.shape));im[:,:,1]=np.uint8(235*(1-a/8));im[:,:,2]=np.uint8(235*(1-a/8));im=Image.fromarray(im).resize((512,512),Image.Resampling.NEAREST)
            cv.paste(im,(i*512,54))
        for i,lab in enumerate(['Current final terrain','Procedural connected-channel trial','Cut depth 0 white to 8 m red']):d.text((i*512+8,26),lab,font=R.FONT,fill='black')
        d.text((8,5),f'{slug} existing generic delta y{cy} x{cx}; fixed coast; native map frame; 4x subgrid',font=R.SMALL,fill='black');d.text((8,574),'Lighting slopes 15x for low relief only; no flow volume or sediment validation. See branch failures in results.json.',font=R.SMALL,fill='black');cv.save(OUT/f'{slug}_comparison.png')
        report.append(m);print(slug,len(branch),'branches',round(m['seconds'],2),'seconds',flush=True)
    (OUT/'results.json').write_text(json.dumps(dict(_meta='All variants retained; no production adoption',seconds=time.perf_counter()-start,sites=report),indent=2),encoding='utf-8')
if __name__=='__main__':main()
