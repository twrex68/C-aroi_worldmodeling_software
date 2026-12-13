"""Fit the adjoining sides to their signed neighbours before carving each alluvial catchment."""
from functools import lru_cache
import numpy as np
import cearoi_metric_v1 as planet
from world_model.safe_io import load_json
from world_model.evidence.la33.location import HERE,EV,POLICY
from pathlib import Path

@lru_cache(maxsize=1)
def census():
    planned={};existing={}
    for folder in (HERE,EV/'ln33'):
        for row in load_json(folder/'survey_r1/out/CONTACTS.json')['contacts']:planned[row['id']]=row
    store=Path(load_json(POLICY)['destination'])
    for mf in sorted((store/'releases').glob('*.json')):
        if not mf.name.startswith(('coastal-plain-', 'coastal-catchments-', 'inland-plain-42-19-')):continue
        catalog=load_json(mf)['summary'].get('catalog')
        if catalog:
            for row in load_json(store/catalog):
                if 'frame' in row and 'receiver_and_restart' in row:existing[row['tile']]=row
    return planned,existing,store

def faces(box):
    a,b,c,d=box
    return dict(N=(a,b,d),S=(c,b,d),W=(b,a,c),E=(d,a,c))

def coords(frame,face):
    lat=frame['lat_n']-(np.arange(frame['H'])+.5)*frame['dlat_deg']
    lon=frame['lon_w']+(np.arange(frame['W'])+.5)*frame['dlon_deg']
    return lon if face in 'NS' else -lat

def distance_from_front(frame,side,receiving):
    along=np.arange(frame['W'] if receiving=='W' else frame['H'],dtype=float)
    if receiving=='S':along=along[::-1]
    # In the dry grid the first sample centres on the preserved receiving grade.
    if side in ('NS' if receiving=='W' else 'WE'):return along
    position=0 if side==receiving else -1
    n=frame['W'] if side in 'NS' else frame['H']
    return np.full(n,0. if position==0 else float(len(along)-1))

@lru_cache(maxsize=16)
def raw_edges(name,previous=False):
    from world_model.evidence.la33.relief import regional_base
    from world_model.evidence.ln33.relief import native_grade,panel_frame
    known,old,store=census()
    if previous:
        row=old[name];frame=row['frame']
        with np.load(store/row['receiver_and_restart']) as f:
            z=f['land_height_m']
    else:
        r=known[name];coast=r.get('shore','W');source=r['source'];frame=source['frame']
        with np.load(store/source['receiver_and_restart']) as f:
            prior=f['land_height_m'];lat=f['latitude']
        if coast=='W':
            dx=frame['dlon_deg']*planet.KM_PER_DEG*1000*np.cos(np.radians(lat))
            base=regional_base(prior[:,-1],dx,r['sub'],np.asarray(r['coast_km']))
            frame=dict(frame,W=base.shape[1]-1,lon_w=frame['lon_w']+frame['W']*frame['dlon_deg'])
            z=base[:,1:]
        else:
            base=native_grade(r,prior[-1 if coast=='N' else 0],frame)
            n=len(base)-1;frame,_,_=panel_frame(frame,coast=='N',1,n)
            z=base[1:] if coast=='N' else base[:0:-1]
    return frame,{k:np.array(v) for k,v in dict(N=z[0],S=z[-1],W=z[:,0],E=z[:,-1]).items()}

def fit_sides(site,base,frame,shore,signal,weight):
    known,old,_=census()
    if site['id'] not in known:return base,dict(interfaces=[])
    frame0,z0=raw_edges(site['id'])
    sidekeys='NS' if shore=='W' else 'WE'
    out=base.copy();record=[]
    source=site['source']['tile']
    # Base includes the inherited primary row. Native ownership starts at the first new sample.
    output=out[:,1:] if shore=='W' else (out[1:] if shore=='N' else out[:-1])
    bonus=(signal*weight)[:,1:] if shore=='W' else ((signal*weight)[1:] if shore=='N' else (signal*weight)[:-1])
    plain_signal=signal[:,1:] if shore=='W' else (signal[1:] if shore=='N' else signal[:-1])
    fa=faces(site['owner'])
    for face in sidekeys:
        opposite={'N':'S','S':'N','E':'W','W':'E'}[face]
        line,start,end=fa[face]
        xa=coords(frame0,face)
        own=z0[face]
        zrows={'N':bonus[0],'S':bonus[-1],'W':bonus[:,0],'E':bonus[:,-1]}
        delta=np.zeros(len(own));used=np.zeros(len(own),bool)
        adjacent=((name,r,previous) for values,previous in ((known,False),(old,True)) for name,r in values.items())
        for name,r,previous in adjacent:
            if (previous and name==source) or (not previous and name==site['id']):continue
            box=r.get('owner',r.get('native_bbox'))
            if not box:continue
            edge,lo,hi=faces(box)[opposite]
            if line!=edge or min(end,hi)<=max(start,lo):continue
            f,other=raw_edges(name,previous);xb=coords(f,opposite)
            # Half-pitch bounds admit contacts of different finer grids.
            step=np.median(np.diff(xb));valid=(xa>=xb[0]-.5*step-1e-12)&(xa<=xb[-1]+.5*step+1e-12)
            if not valid.any():continue
            side=np.interp(xa[valid],xb,other[opposite])
            if previous:
                vals=side-own[valid]-zrows[face][valid]
            else:
                other_d=np.interp(xa[valid],xb,distance_from_front(f,opposite,r.get('shore','W')))
                own_d=distance_from_front(frame0,face,shore)[valid]
                intrinsic={'N':plain_signal[0],'S':plain_signal[-1],'W':plain_signal[:,0],'E':plain_signal[:,-1]}[face][valid]
                near_weight=-np.expm1(-(np.minimum(own_d,other_d)/(4.+np.exp(.6*(intrinsic-1.42))))**2)
                ow=-np.expm1(-(own_d/3.4)**2);oe=-np.expm1(-(other_d/3.4)**2)
                share=ow/np.maximum(ow+oe,.000001)
                vals=(side-own[valid])*share+near_weight*intrinsic-zrows[face][valid]
            finite=np.isfinite(vals)
            ids=np.flatnonzero(valid)[finite]
            if not len(ids):continue
            delta[ids]=vals[finite];used[ids]=True
            record.append(dict(face=face,other=name,max_adjustment_m=float(np.max(np.abs(vals[finite])))))
        if not used.any():continue
        # End each finite side contact with a short, smooth along-bank shoulder.
        from scipy.ndimage import gaussian_filter1d
        taper=gaussian_filter1d(delta,3.)
        delta[~used]=taper[~used]
        reach=min(34,(output.shape[0] if face in 'NS' else output.shape[1])//2)
        along=np.arange(len(delta)) if shore in 'WN' else np.arange(len(delta))[::-1]
        delta*=-np.expm1(-(np.maximum(along,0.)/3.4)**2)
        for j in range(reach):
            s=(1.+np.cos(np.pi*j/reach))*.5
            ix={'N':np.s_[j,:],'S':np.s_[-j-1,:],'W':np.s_[:,j],'E':np.s_[:,-j-1]}[face]
            output[ix]+=s*delta
    return out,dict(interfaces=record)
