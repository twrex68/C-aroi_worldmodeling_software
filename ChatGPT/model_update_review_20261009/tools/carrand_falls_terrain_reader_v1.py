"""Actual point consumer for approved nested Falls terrain.

All native island masks take priority over every background water tile. Water
values come from approved northern/Falls fields, never a nearest-edge extension
outside their coverage. Native cells are piecewise constant; analytic cliffs
and fronts are retained separately in the bound island control.
"""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity
import inventory_carrand_v4 as inv


class FallsTerrain:
    def __init__(self, manifest):
        self.record = load_json(manifest)
        inputs = self.record['inputs']
        for row in inputs.values():
            if file_identity(ROOT/row['path'])['sha256'] != row['sha256']:
                raise ValueError('Input identity mismatch')
        self.data = self._payload(self.record)
        self.design = load_json(ROOT/inputs['islands']['path'])
        self.base = self._payload(load_json(ROOT/inputs['design']['path']))
        self.levels = self._payload(load_json(ROOT/self.design['inputs']['levels']['path']))
        self.depths = self._payload(load_json(ROOT/self.design['inputs']['beds']['path']))
        with np.load(ROOT/inputs['patch']['path'], allow_pickle=False) as a:
            self.original_wet = a['wet_after']
        world, frame = inv.geometry(load_json(ROOT/inputs['geometry']['path']))
        self.t = frame.transform
        projection = load_json(ROOT/inputs['map_record']['path'])['projection']
        self.lat0, self.lon0 = np.radians(projection['origin_lat_lon_deg'])
        self.radius = world.planet.radius_m/1000
        self.inverse = np.linalg.inv([[self.t[2],self.t[1]],[self.t[5],self.t[4]]])

    @staticmethod
    def _payload(record):
        p = ROOT/record['payload']['path']
        if file_identity(p)['sha256'] != record['payload']['sha256']:
            raise ValueError('Payload identity mismatch')
        with np.load(p, allow_pickle=False) as a:
            return {k:a[k] for k in a.files}

    def _native(self, e, n):
        rho = np.hypot(e,n); c = rho/self.radius
        nr = np.divide(n,rho,out=np.zeros_like(rho),where=rho>0)
        er = np.divide(e,rho,out=np.zeros_like(rho),where=rho>0)
        s, co = np.sin(self.lat0), np.cos(self.lat0)
        lat = np.arcsin(np.clip(np.cos(c)*s+nr*np.sin(c)*co,-1,1))
        lon = self.lon0+np.arctan2(er*np.sin(c),co*np.cos(c)-nr*s*np.sin(c))
        return (self.inverse @ np.stack([np.degrees(lon)-self.t[0],np.degrees(lat)-self.t[3]]).reshape(2,-1)).reshape((2,*e.shape))

    def sample(self, east_km, north_km):
        e,n = np.broadcast_arrays(np.asarray(east_km,dtype=float),np.asarray(north_km,dtype=float))
        if e.size > 500000 or not np.isfinite(e).all() or not np.isfinite(n).all():
            raise ValueError('Finite bounded query required')
        y,x = self._native(e,n)
        kind = np.zeros(e.shape,np.uint8); owner = np.zeros(e.shape,np.uint8)
        solid = np.full(e.shape,np.nan); water = solid.copy()
        no = self.levels['native_origin_yx']; ny = np.rint(y).astype(int)-no[0]; nx = np.rint(x).astype(int)-no[1]
        valid = (ny>=0)&(nx>=0)&(ny<self.original_wet.shape[0])&(nx<self.original_wet.shape[1])
        allowed = np.zeros(e.shape,bool); allowed[valid] = self.original_wet[ny[valid],nx[valid]]
        ni = np.clip(ny,0,self.original_wet.shape[0]-1); nj = np.clip(nx,0,self.original_wet.shape[1]-1)
        nw = self.levels['water_surface_m'][ni,nj]; nd = self.depths['middle_depth_m'][ni,nj]
        use = valid & allowed & np.isfinite(nw) & np.isfinite(nd)
        kind[use] = 1; solid[use] = nw[use]-nd[use]; water[use] = nw[use]
        fo,fs = self.base['fine_origin_native_yx'],self.base['fine_step_native_yx']
        fy = np.rint((y-fo[0])/fs[0]).astype(int); fx = np.rint((x-fo[1])/fs[1]).astype(int)
        shape = self.base['wet'].shape
        valid = (fy>=0)&(fx>=0)&(fy<shape[0])&(fx<shape[1])&allowed
        fi,fj = np.clip(fy,0,shape[0]-1),np.clip(fx,0,shape[1]-1)
        use = valid & self.base['wet'][fi,fj]
        kind[use] = 1; solid[use] = self.base['bed_elevation_m'][fi[use],fj[use]]; water[use] = self.base['water_surface_m'][fi[use],fj[use]]
        # Land has global priority, including where two tile bounding boxes
        # overlap. A water sample from one tile cannot erase another island.
        for number,row in enumerate(self.record['tiles'],1):
            lo=row['grid_origin_en_km'];step=row['grid_step_km'];sh=row['grid_shape'];ident=row['id']
            ix=np.floor((e-lo[0])/step).astype(int);iy=np.floor((n-lo[1])/step).astype(int)
            valid=(ix>=0)&(iy>=0)&(ix<sh[1])&(iy<sh[0])
            hit=np.zeros(e.shape,bool);hit[valid]=self.data[ident+'_kind'][iy[valid],ix[valid]]==2
            if np.any(owner[hit]):raise ValueError('Overlapping authoritative island land')
            kind[hit]=2;owner[hit]=number;water[hit]=np.nan
            solid[hit]=self.data[ident+'_solid_m'][iy[hit],ix[hit]]
        return dict(kind=kind,island_id=owner,solid_m=solid,water_m=water,depth_m=np.where(kind==1,water-solid,np.nan))
