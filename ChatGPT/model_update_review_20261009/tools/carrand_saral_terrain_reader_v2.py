"""Add local river-side mouth fitting; approved lake and island fields win."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json
from carrand_saral_terrain_reader_v1 import SaralSystemTerrain as PriorTerrain


class SaralSystemTerrain(PriorTerrain):
    def __init__(self,manifest):
        super().__init__(manifest)
        self.aprons=load_json(ROOT/self.record['inputs']['mouth_aprons']['path'])

    def sample_native(self,y,x):
        y,x=np.broadcast_arrays(np.asarray(y,float),np.asarray(x,float));shape=y.shape;y=y.ravel();x=x.ravel()
        out=super().sample_native(y,x)
        for mouth in self.aprons['mouths']:
            centre=mouth['native_centre_yx'];cells=np.asarray(mouth['cells_y_x_bed_m'])
            mask=(abs(y-centre[0])<10)&(abs(x-centre[1])<10)&((out['feature_id']==6)|np.isfinite(out['minimum_land_m']))
            selected=np.flatnonzero(mask);t=self.saral.transform;radius=self.saral.radius
            for start in range(0,len(selected),1024):
                q=selected[start:start+1024];yy=y[q,None];xx=x[q,None]
                dy=radius*np.radians(abs(t[5]));dx=radius*np.radians(t[1])*np.cos(np.radians(t[3]+t[5]*yy))
                dist=np.hypot((yy-np.clip(yy,cells[:,0]-.5,cells[:,0]+.5))*dy,(xx-np.clip(xx,cells[:,1]-.5,cells[:,1]+.5))*dx)
                nearest=np.argmin(dist,axis=1);d=dist[np.arange(len(q)),nearest];u=np.clip(d/self.aprons['blend_length_km'],0,1);w=1-u*u*(3-2*u)
                wet=out['feature_id'][q]==6;v=q[wet];weight=w[wet]
                out['water_m'][v]=(1-weight)*out['water_m'][v]+weight*mouth['water_m']
                out['solid_m'][v]=(1-weight)*out['solid_m'][v]+weight*cells[nearest[wet],2]
                out['depth_m'][v]=out['water_m'][v]-out['solid_m'][v]
                bank=np.isfinite(out['minimum_land_m'][q]);v=q[bank]
                if len(v):
                    local=self.saral.sample_native(y[v],x[v])['centre_water_m']
                    out['minimum_land_m'][v]+=w[bank]*(mouth['water_m']-local)
        return {k:v.reshape(shape) for k,v in out.items()}
