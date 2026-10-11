"""Approved bank union with explicit support and source-relief influence.

Inverse squared shore-distance weights fit overlapping dry banks while making
an individual shore dominate its own boundary. The shape is author approved. Source ownership and local feature fitting
remain explicit; this reader alone does not create final terrain.
"""
import numpy as np
from scipy.ndimage import map_coordinates
from saral_branch_banks_v1 import SaralBranchBanks

class SaralBankJoin:
    def __init__(self,network,coarse,origin,step,parameters,bank_overrides=None):
        self.net=network;self.main=network.main;self.coarse=coarse;self.origin=origin;self.step=step;self.parameters=parameters
        bank_overrides=bank_overrides or {}
        self.models=[network.main]+[SaralBranchBanks(dict(m.data,**bank_overrides.get(row['id'],{})),network.main,row) for m,row in zip(network.models[1:],network.rows[1:])];self.caps=[]
        for k,m in enumerate(self.models):
            if k==0:reach=max(np.max(m.banks[x+'_distance_from_shore_km'][:,-1]+m.data['width_km']/2) for x in ['left','right'])+parameters['main_outer_join_km']
            else:
                rise=max(m.data[x+'_rim_above_water_m'].max() for x in ['left','right']);angle=min(m.data[x+'_angle_deg'].min() for x in ['left','right']);reach=m.data['width_km'].max()/2+m.data['terrace_km'].max()+rise/np.tan(np.radians(angle))/1000+float(np.max(m.data.get('outer_join_km',parameters['branch_outer_join_km'][str(network.rows[k]['rank'])])))
            p=m.xyz(*m.data['native_yx'].T);centre=p.sum(axis=0);centre/=np.linalg.norm(centre);radius=float(np.max(2*np.arcsin(np.clip(np.linalg.norm(p-centre,axis=1)/2,0,1)))+m.theta.max()/2+reach/m.radius+1e-10);self.caps.append((centre,np.cos(radius)))

    def sample_xyz(self,points):
        pts=np.asarray(points).reshape(-1,3);y,x=self.main.native(pts);regional=map_coordinates(self.coarse,[(y-self.origin[0])/self.step,(x-self.origin[1])/self.step],order=1,mode='nearest').astype(float)
        total=np.zeros(len(pts));numerator=total.copy();background=np.ones(len(pts));contributors=np.zeros(len(pts),np.uint8);influence_sum=np.zeros(len(pts));core=np.zeros(len(pts),bool)
        for k,(m,(centre,coscap)) in enumerate(zip(self.models,self.caps)):
            selected=np.flatnonzero(pts@centre>=coscap)
            for st in range(0,len(selected),512):
                ix=selected[st:st+512];r=m.sample_xyz(pts[ix]);i=r['segment'];f=r['fraction'];left=r['signed_distance_km']>=0;half=r['width_km']/2;d=r['distance_km']-half;rim=r['rim_distance_km'];rh=r['centre_water_m']+r['rim_above_water_m']
                if k==0:
                    def value(key):
                        a=m.banks[key];ff=f[:,None] if a.ndim==2 else f;return a[i]*(1-ff)+a[i+1]*ff
                    edge=np.where(left,value('left_distance_from_shore_km')[:,-1],value('right_distance_from_shore_km')[:,-1]);height=np.where(left,value('left_height_above_water_m')[:,-1],value('right_height_above_water_m')[:,-1]);changed=r['bank_changed'];rim=np.where(changed,half+edge,rim);rh=np.where(changed,r['centre_water_m']+height,rh);join=self.parameters['main_outer_join_km']
                else:
                    a=m.data.get('outer_join_km')
                    join=self.parameters['branch_outer_join_km'][str(self.net.rows[k]['rank'])] if a is None else a[i]*(1-f)+a[i+1]*f
                u=np.clip((r['distance_km']-rim)/join,0,1);fade=1-u*u*(3-2*u);height=np.where(r['distance_km']<=rim,r['minimum_land_m'],regional[ix]+fade*(rh-regional[ix]));valid=(d>=0)&(fade>0)&np.isfinite(height)
                w=fade[valid]/np.maximum(d[valid],1e-8)**2;q=ix[valid];total[q]+=w;numerator[q]+=w*height[valid];background[q]*=1-fade[valid];contributors[q]+=1;inner=r['distance_km'][valid]<=rim[valid];influence_sum[q]+=w*np.where(inner,1.,fade[valid]);core[q]|=inner
        total+=background;numerator+=background*regional;land=np.divide(numerator,total,out=regional.copy(),where=total>0)
        wet=self.net.sample_xyz(pts);z=np.where(wet['wet'],wet['bed_m'],land)
        return dict(solid_m=z,land_m=np.where(wet['wet'],np.nan,land),regional_m=regional,wet=wet['wet'],water_m=wet['water_m'],depth_m=wet['depth_m'],bank_contributors=contributors,wet_count=wet['wet_count'],bank_core=core,bank_influence=np.divide(influence_sum,total,out=np.zeros(len(pts)),where=total>0))
