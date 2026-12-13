"""Bilinear queries on a nonbinding basin guide. No receiver or height access."""
import json,hashlib
import numpy as np
from scipy.ndimage import map_coordinates

class Guide:
    def __init__(self,directory,label='main'):
        meta=json.loads((directory/(label+'.json')).read_text())
        self.grid=meta['grid']
        path=directory/(label+'.npz')
        if hashlib.sha256(path.read_bytes()).hexdigest()!=meta['fields_sha256']:
            raise ValueError('field identity')
        with np.load(path) as arrays:
            self.fields=dict(arrays)
        if set(self.fields)!={'basin_weight','relative_flow','corridor_weight'}:
            raise ValueError('unexpected field')
        for field in self.fields.values():
            if list(field.shape)!=self.grid['shape'] or not np.isfinite(field).all() or field.min()<0 or field.max()>1+1e-12:
                raise ValueError('invalid guide')
    def sample(self,latitude,longitude):
        g=self.grid
        lat,lon=np.broadcast_arrays(latitude,longitude)
        north=(lat-g['origin_lat_deg'])*g['metres_per_degree']
        east=(lon-g['origin_lon_deg'])*g['metres_per_degree']*np.cos(np.deg2rad(g['standard_parallel_deg']))
        xy=np.stack([(north-g['south_m'])/g['pitch_m'],(east-g['west_m'])/g['pitch_m']]).reshape(2,-1)
        return {key:map_coordinates(field,xy,order=1,mode='constant',cval=0.).reshape(lat.shape)
                for key,field in self.fields.items()}
