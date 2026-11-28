"""Fit two independent geographically constrained descending grades into the same ruled southern lake."""
import os
from collections import deque
from pathlib import Path
import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_river_meanders import TRANSFORM
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch,write
from world_model.evidence.nr34.charts import sstep,texture
from world_model.evidence.mr35.reach import chain,sample
from world_model.evidence.mr36.survey import HERE,EDGES,WHOLE
from world_model.safe_io import load_json,file_identity

def wet_curve(waypoints,mask,tr,box,scale):
    marks,rough=sample(waypoints,45.,tr)
    smooth=ndimage.gaussian_filter1d(rough,39.,axis=0,mode='nearest')
    half=ndimage.distance_transform_edt(mask,sampling=scale)
    clearance=ndimage.map_coordinates(half,(rough-box[:2]).T,order=1)
    delta=smooth-rough
    delta-=np.exp(-marks[:,None]/700.)*delta[0]+np.exp(-(marks[-1]-marks)[:,None]/700.)*delta[-1]
    allowance=np.maximum(0.,clearance-350.)
    length=np.linalg.norm(delta*scale,axis=1)
    now=rough+delta*np.minimum(1.,allowance/np.maximum(1.e-9,length))[:,None]
    now[[0,-1]]=rough[[0,-1]]
    for _ in range(14):
        missing=~mask[tuple(np.floor(now[1:-1]-box[:2]+.5).astype(int).T)]
        if not missing.any():break
        a=np.flatnonzero(missing)+1
        now[a]=(now[a]+rough[a])*.5
    else:raise ValueError('Unable to round lake or sea curve within its source footprint')
    return sample(now,45.,tr)

def water_path(lake,box,begin,end,face):
    start=tuple(begin-box[:2]);target=tuple(end-box[:2]);front=deque([start]);parent={start:None}
    while front and target not in parent:
        y,x=front.popleft()
        for u,v in [(y-1,x),(y+1,x),(y,x+1),(y,x-1)]:
            if 0<=u<lake.shape[0] and 0<=v<lake.shape[1] and lake[u,v] and (u,v) not in parent:
                front.append((u,v));parent[u,v]=(y,x)
    assert target in parent
    path=[target]
    while path[-1]!=start:path.append(parent[path[-1]])
    return np.vstack([face,np.array(path[::-1])+box[:2]])

def main(args):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',WHOLE,root=data)
    tr=NativeTransform.from_json(data/TRANSFORM)
    with np.load(HERE/'datum_r3/out/BASINS.npz') as f:
        box=f['bbox'];ground=f['ground'];heads=f['source_bare_ground'];lake_stage=float(f['receiving_stage'])
    declared.require_inside('lp',box.tolist(),root=data)
    source=HERE/'survey_r1/out/FEEDERS.npz';out={};summary={}
    with np.load(source) as f:
        lake=f['lake'];cls=f['cls'];lid=f['lake_ids']
        for i,edge in enumerate(EDGES):
            src=f['source'+str(i)];face=f['face'+str(i)];route=f['route'+str(i)];end=f['port'+str(i)];up=f['axis'+str(i)][0]
            # The ink is a continuous vector. Retain native cell walking only as a
            # narrow shoreline fallback. Treating that walk as the design axis
            # was the source of the nearly square lowland bends.
            author=np.vstack((f['axis'+str(i)],end))
            keep=np.r_[True,np.any(np.diff(author,axis=0)!=0,axis=1)];author=author[keep]
            fine,draw=sample(author,44.,tr);lat=float(tr.latlon(*draw.mean(0))[0]);scale=1000*np.array(tr.step_km(lat))
            k=int(np.argmin(np.sum(((draw-face)*scale)**2,axis=1)))
            s,guide=sample(np.vstack((draw[:k+1],face)),44.,tr)
            legacy_s,legacy=sample(np.vstack((up,route[1:-1],face)),44.,tr)
            backup=np.stack([np.interp(s/s[-1]*legacy_s[-1],legacy_s,q) for q in legacy.T],axis=1)
            smooth=ndimage.gaussian_filter1d(guide,92.,axis=0,mode='nearest')
            offset=smooth-guide
            offset-=np.exp(-s[:,None]/3700.)*offset[0]+np.exp(-(s[-1]-s)[:,None]/3700.)*offset[-1]
            smooth=guide+offset
            tangent=np.gradient(smooth*scale,axis=0);norm=np.column_stack((tangent[:,1],-tangent[:,0]))/np.maximum(np.linalg.norm(tangent,axis=1)[:,None],1.e-9)
            damp=sstep(np.minimum(s,s[-1]-s)/4700.)
            wiggle=710*np.tanh(texture(len(s),163.,188+i))+270*np.tanh(texture(len(s),81.,314+i))+85*np.tanh(texture(len(s),43.,614+i))
            axis=smooth+damp[:,None]*norm*wiggle[:,None]/scale
            direction=(axis[-1]-axis[-48])*scale
            cardinal=(route[-1]-route[-2])*scale
            inlet=.65*direction/np.linalg.norm(direction)+.35*cardinal/np.linalg.norm(cardinal);inlet/=np.linalg.norm(inlet)
            blend=1.-sstep((s[-1]-s)/4400.)
            axis=axis*(1.-blend[:,None])+(face-(s[-1]-s)[:,None]*inlet/scale)*blend[:,None]
            axis[[0,-1]]=[up,face]
            for _ in range(18):
                pix=tuple(np.floor(axis[1:-1]-box[:2]+.5).astype(int).T)
                clash=(lid[pix]!=0)|(cls[pix]<3)
                if not clash.any():break
                ii=np.flatnonzero(clash)+1;axis[ii]=.55*backup[ii]+.45*axis[ii]
            else:raise ValueError('Author vector conflicts with an independent registered water body')
            _,axis=sample(axis,44.,tr);t=chain(axis,tr);L=t[-1];v=t/L
            z=ndimage.map_coordinates(ground,(axis-box[:2]).T,order=1)
            assert abs(z[0]-heads[i])<.001 and not lake[tuple(np.floor(axis[1:-1]-box[:2]+.5).astype(int).T)].any()
            # Start at a stream incised 30 m into independently calculated bare ground. The
            # initial modelled water depth is 2.3 m and rises downstream through the valley.
            depth=2.3+(4.6+.8*i)*sstep(v)
            top=heads[i]-30.+depth[0]
            assert top>lake_stage+30.
            # The lowland grade must fit the remaining earth column along the whole
            # river. Anticipate mountain-to-plain breaks instead of carrying upland water
            # above the lower ground between native controls.
            ceiling=z-30.+depth
            available=(ceiling[:-1]-lake_stage)/(L-t[:-1])
            min_grade=min(.00010,.65*float(available.min()))
            assert min_grade>0.
            lower=lake_stage+(L-t)*min_grade
            nominal=lake_stage+(top-lake_stage)*(1.-v)**1.6
            cap=np.minimum(nominal,ceiling)
            required=max(0.,float(np.max((top-cap[1:])/t[1:])))
            steep_limit=1.2*max(.008,required)
            cap=np.minimum.accumulate((cap+steep_limit*t)[::-1])[::-1]-steep_limit*t
            excess=np.maximum(0.,cap-lower);excess[0]=top-lower[0];excess[-1]=0.
            monotone=np.minimum.accumulate(excess)
            shape=ndimage.gaussian_filter1d(monotone,65.,mode='nearest')
            shape+=np.exp(-t/5300.)*(monotone[0]-shape[0])
            shape-=np.exp(-(L-t)/4300.)*shape[-1]
            water=lower+np.minimum.accumulate(np.minimum(monotone,np.maximum(shape,0.)))
            water[0]=top;water[-1]=lake_stage
            assert (np.diff(water)<0).all() and np.max(water-ceiling)<1.e-7
            bed=water-depth
            # The signed incision remains a hard bed ceiling along the open river. At
            # the lake shore, its own preserved stage and local submerged join control the bed.
            ceiling=np.minimum(bed,z-30.)
            bed=np.minimum.accumulate(ceiling+min_grade*.11*t)-min_grade*.11*t
            l,entry=wet_curve(water_path(lake,box,route[-1],end,face),lake,tr,box,scale)
            wet_original=entry.copy()
            blend=1.-sstep(l/5400.)
            entry=(1.-blend[:,None])*entry+blend[:,None]*(face+l[:,None]*inlet/scale)
            for _ in range(16):
                clash=~lake[tuple(np.floor(entry[1:]-box[:2]+.5).astype(int).T)]
                if not clash.any():break
                ii=np.flatnonzero(clash)+1;entry[ii]=.55*wet_original[ii]+.45*entry[ii]
            else:raise ValueError('Unable to enter receiving lake along the marked shoreline')
            l,entry=sample(entry,45.,tr)
            assert lake[tuple(np.floor(entry[1:]-box[:2]+.5).astype(int).T)].all()
            line=np.vstack((axis,entry[1:]));station=np.r_[t,t[-1]+l[1:]]
            levels=np.r_[water,np.full(len(entry)-1,lake_stage)]
            floor=np.r_[bed,bed[-1]-.000065*l[1:]]
            ww=np.clip(78.+335.*sstep(v)**.7+33.*np.tanh(texture(len(v),132.,511+i))*sstep(v/.12)+18.*np.tanh(texture(len(v),54.,792+i))*sstep(v/.06),73.,500.)
            widths=np.r_[ww,np.full(len(entry)-1,ww[-1])]
            for key,val in dict(yx=line,station=station,stage=levels,thalweg=floor,half_width_m=widths,shore_id=len(axis)-1,scale=scale,source=src,face=face).items():out[key+str(i)]=val
            summary[edge]=dict(source_ground_m=float(z[0]),inlet_water_m=float(water[0]),lake_stage_m=lake_stage,length_km=L/1000,
               open_water_width_m=np.percentile(ww*2,[0,50,100]).tolist(),water_grade_m_per_km=np.percentile(-np.diff(water)/np.diff(t)*1000,[0,50,99,100]).tolist(),
               raw_regional_ground_minus_water_m=np.percentile(z-water,[0,25,50,100]).tolist(),channel_depth_bounds_m=np.percentile(water-bed,[0,100]).tolist(),
               actual_join_km=l[-1]/1000,maximum_replacement_earth_height_above_ground_m=float(np.maximum(0.,water+.5-z).max()))
    packet=args.out/'COURSES.npz';np.savez_compressed(packet,**out)
    write(args.out/'GRADES.json',dict(status='PASS',edges=summary,packet=file_identity(packet),registry=declared.record()['registry_sha256']))

if __name__=='__main__':dispatch(main)
