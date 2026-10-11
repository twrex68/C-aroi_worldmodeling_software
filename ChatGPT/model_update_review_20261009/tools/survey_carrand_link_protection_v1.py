"""Conservative protected-cell survey of every appended receiving-valley link."""
from pathlib import Path
import numpy as np
import inventory_carrand_v4 as inv
import inspect_carrand_source_support_v1 as crops
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
PROFILE=PKG/'profiles/carrand_link_protection_v1.json'
def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    d=read(p['inputs']['links']);a=arrays(d['payload']);world,frame=inv.geometry(read(p['inputs']['geometry']));t=frame.transform;R=world.planet.radius_m/1000
    def unit(q):
        la=np.radians(t[3]+t[4]*q[...,1]+t[5]*q[...,0]);lo=np.radians(t[0]+t[1]*q[...,1]+t[2]*q[...,0]);return np.stack([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)],axis=-1)
    def distance(a,b):return 2*R*np.arcsin(np.clip(np.linalg.norm(unit(a)-unit(b),axis=-1)/2,0,1))
    selected=[];boxes=[]
    for i,r in enumerate(d['features']):
        if not r['geometry_link_added']:continue
        lo,hi=a['geometry_offset'][i:i+2];u,v=a['station_offset'][i:i+2];line=a['geometry_native_yx'][lo:hi][r['original_vertex_count']-1:];width=float(np.max(a['station_width_km'][u:v]))
        dy=float(distance(line.mean(0),line.mean(0)+[1,0]));dx=float(distance(line.mean(0),line.mean(0)+[0,1]));halo=int(np.ceil(width/min(dx,dy)))+4
        b=[int(np.floor(line[:,0].min()))-halo,int(np.ceil(line[:,0].max()))+halo+1,int(np.floor(line[:,1].min()))-halo,int(np.ceil(line[:,1].max()))+halo+1]
        assert b[0]>=0 and b[1]<=7572 and b[2]>=0 and b[3]<=8192
        boxes.append(b);selected.append((r,line,width))
    assert len(boxes)==148 and sum((b[1]-b[0])*(b[3]-b[2]) for b in boxes)<1000000
    cls=crops.member_crops(ROOT/p['inputs']['partition']['path'],'cls',boxes);lake=crops.member_crops(ROOT/p['inputs']['partition']['path'],'lake_id',boxes);aux=crops.member_crops(ROOT/p['inputs']['aux']['path'],'protect',boxes)
    rows=[];payload={};checks=dict(all_148_links=True,boxes_inside_native=True,all_support_retained=True)
    for i,((r,line,width),b,cc,ll,pp) in enumerate(zip(selected,boxes,cls,lake,aux)):
        yy,xx=np.mgrid[b[0]:b[1],b[2]:b[3]];q=np.stack([yy,xx],axis=-1);centres=q.reshape(-1,2);vu=unit(line)
        nearest=np.empty(len(centres))
        for k in range(0,len(centres),512):
            chord=np.linalg.norm(unit(centres[k:k+512])[:,None,:]-vu[None,:,:],axis=2);nearest[k:k+512]=2*R*np.arcsin(np.clip(chord.min(axis=1)/2,0,1))
        nearest=nearest.reshape(cc.shape)
        halfdiag=np.maximum.reduce([distance(q,q+[dy,dx]) for dy,dx in [(-.5,-.5),(-.5,.5),(.5,-.5),(.5,.5)]])
        halfseg=float(np.max(distance(line[:-1],line[1:])))/2
        possible=nearest<=width/2+halfdiag+halfseg
        legacy=nearest<=width+halfdiag+halfseg
        water=np.isin(cc,[0,1,2])|(ll>0);protected=((pp&np.uint8(0xbf))>0)|np.isin(cc,[0,1,2,3])|(ll>0);solid=protected&~water
        sy=np.clip(np.rint(line[:,0]).astype(int)-b[0],0,cc.shape[0]-1);sx=np.clip(np.rint(line[:,1]).astype(int)-b[2],0,cc.shape[1]-1)
        hits=np.argwhere(possible&solid)+np.array([b[0],b[2]])
        rows.append(dict(id=r['id'],parent=r['parent'],bbox=b,maximum_full_width_km=width,conservative_protected_solid_cells=int((possible&solid).sum()),centreline_protected_solid_samples=int(solid[sy,sx].sum()),conservative_water_cells=int((possible&water).sum()),conservative_lone_stamp_cells=int((possible&(cc==5)).sum()),legacy_radius_protected_solid_cells=int((legacy&solid).sum()),possible_contact_native_yx=hits.tolist(),sample_half_gap_km=halfseg,cell_half_diagonal_max_km=float(halfdiag.max())))
        payload[f'link_{i:03d}_cls']=cc;payload[f'link_{i:03d}_protect']=protected;payload[f'link_{i:03d}_possible']=possible;payload[f'link_{i:03d}_bbox']=np.array(b)
        checks['all_support_retained'] &= not bool(possible[0].any() or possible[-1].any() or possible[:,0].any() or possible[:,-1].any())
    out=report.parent/'CARRAND_LINK_PROTECTION_v1.npz'
    with out.open('xb') as f:np.savez_compressed(f,**payload)
    rec=dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},links=rows,link_count=len(rows),links_with_possible_solid_contacts=sum(r['conservative_protected_solid_cells']>0 for r in rows),links_with_centreline_solid_contacts=sum(r['centreline_protected_solid_samples']>0 for r in rows),payload=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),scope='Conservative spherical footprint, maximum width plus cell circumradius and half sample spacing. Possible contacts are not proven cuts. Water is separate from protected solid land. Native lone stamps are flagged conservatively, not treated as summit-point proof. No terrain changed.')
    write_new_json(report.parent/'CARRAND_LINK_PROTECTION_v1.json',rec);write_new_json(report,dict(passed=rec['passed'],checks=rec['checks'],links=rec['link_count'],possible_solid_links=rec['links_with_possible_solid_contacts'],centreline_solid_links=rec['links_with_centreline_solid_contacts'],control=dict(path=(report.parent/'CARRAND_LINK_PROTECTION_v1.json').relative_to(ROOT).as_posix(),**file_identity(report.parent/'CARRAND_LINK_PROTECTION_v1.json'))))
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=(Path(crops.__file__),Path(inv.__file__))))
