"""Read approved water beds and Falls islands without merging lake identities.

Native lake depths are authoritative in their exact footprints. The nested
Falls reader supplies northern/Falls water and its fine island land. Unknown
land, the Saral course and the unfinished estuary are never extrapolated.
"""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity
from carrand_falls_terrain_reader_v1 import FallsTerrain


class WaterTerrain:
    def __init__(self, manifest):
        self.record = load_json(manifest)
        for row in self.record['inputs'].values():
            if file_identity(ROOT/row['path'])['sha256'] != row['sha256']:
                raise ValueError('Input identity mismatch')
        approval = load_json(ROOT/self.record['inputs']['approval']['path'])
        if not approval['approved']:
            raise ValueError('Named-lake design approval required')
        self.falls = FallsTerrain(ROOT/self.record['inputs']['falls']['path'])
        self.lakes = []
        for name in ('carrand','wuran','osul','saral'):
            row = self.record['inputs'][name]
            if row not in [a['control'] for a in approval['accepted_lakes']]:
                raise ValueError('Bed is not the accepted candidate')
            rec = load_json(ROOT/row['path'])
            a = self.falls._payload(rec)
            keys = a['cell_y'].astype(np.int64)*rec['shape'][1]+a['cell_x']
            order = np.argsort(keys)
            self.lakes.append((rec, keys[order], a['depth_m'][order]))

    def native_to_en(self, y, x):
        t = self.falls.t
        lat = np.radians(t[3]+t[4]*x+t[5]*y)
        lon = np.radians(t[0]+t[1]*x+t[2]*y)
        dl = lon-self.falls.lon0
        sl,cl = np.sin(lat),np.cos(lat)
        s0,c0 = np.sin(self.falls.lat0),np.cos(self.falls.lat0)
        a = cl*np.sin(dl); b = c0*sl-s0*cl*np.cos(dl)
        sc = np.hypot(a,b); cc = np.clip(s0*sl+c0*cl*np.cos(dl),-1,1)
        angle = np.arctan2(sc,cc)
        k = np.divide(angle,sc,out=np.ones_like(sc),where=sc>1e-15)
        return self.falls.radius*k*a,self.falls.radius*k*b

    def sample_native(self, native_y, native_x):
        y,x = np.broadcast_arrays(np.asarray(native_y,float),np.asarray(native_x,float))
        if y.size>250000 or not np.isfinite(y).all() or not np.isfinite(x).all():
            raise ValueError('Finite bounded query required')
        shape=y.shape; y=y.ravel();x=x.ravel()
        e,n = self.native_to_en(y,x)
        r = self.falls.sample(e,n)
        owner = np.where(r['kind']==1,5,0).astype(np.uint16)
        owner[r['kind']==2] = 100+r['island_id'][r['kind']==2]
        for rec,keys,depth in self.lakes:
            iy=np.rint(y).astype(np.int64)-rec['origin_native_yx'][0]
            ix=np.rint(x).astype(np.int64)-rec['origin_native_yx'][1]
            valid=(iy>=0)&(ix>=0)&(iy<rec['shape'][0])&(ix<rec['shape'][1])
            q=np.flatnonzero(valid);k=iy[q]*rec['shape'][1]+ix[q]
            i=np.searchsorted(keys,k); hit=i<keys.size
            hit[hit]&=keys[i[hit]]==k[hit]
            q=q[hit];i=i[hit]
            if np.any(r['kind'][q]==2):
                raise ValueError('Approved lake overlaps approved island land')
            owner[q]=rec['code'];r['kind'][q]=1
            r['water_m'][q]=rec['surface_m'];r['depth_m'][q]=depth[i]
            r['solid_m'][q]=rec['surface_m']-depth[i]
        r['feature_id']=owner
        return {k:v.reshape(shape) for k,v in r.items()}

    def sample_en(self, east_km, north_km):
        e,n=np.broadcast_arrays(np.asarray(east_km,float),np.asarray(north_km,float))
        y,x=self.falls._native(e,n)
        return self.sample_native(y,x)
