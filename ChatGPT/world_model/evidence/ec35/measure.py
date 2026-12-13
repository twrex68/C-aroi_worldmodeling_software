"""Reopen saved 50 m arrays in the project measurement environment and compare the actual metric lattices."""
from pathlib import Path
import os
import sys
import numpy as np
from world_model.evidence.la33.alluvium import measures
from world_model.evidence.la33.location import WHOLE,write
from world_model.obligations import declared
from world_model.safe_io import load_json


def regular_grid(z,frames):
    # The canonical comparison lies within the two band's common east/west footprint.
    # Use centre samples and physical latitude/longitude for each donor. The extremal
    # half-cell is extended to the sample edge exactly as with mask-aware GIS sampling.
    length=z.shape[1]
    north=frames[0]['lat_n']
    south=frames[-1]['lat_n']-frames[-1]['dlat_deg']*frames[-1]['H']
    west=max(v['lon_w'] for v in frames)
    east=frames[0]['lon_w']+frames[0]['W']*frames[0]['dlon_deg']
    f=dict(W=length,H=len(z),lon_w=west,lat_n=north,dlon_deg=(east-west)/length,dlat_deg=(north-south)/len(z))
    x=west+(np.arange(length)+.5)*f['dlon_deg']
    target_lat=north-(np.arange(len(z))+.5)*f['dlat_deg']
    resized=np.empty_like(z);source_lat=np.empty(len(z))
    for frame in frames:
        start=frame['row0'];end=start+frame['H']
        sx=frame['lon_w']+(np.arange(length)+.5)*frame['dlon_deg']
        source_lat[start:end]=frame['lat_n']-(np.arange(frame['H'])+.5)*frame['dlat_deg']
        for i in range(start,end):resized[i]=np.interp(x,sx,z[i])
    for col in range(length):resized[:,col]=np.interp(-target_lat,-source_lat,resized[:,col])
    return resized,f


def main(folder):
    declared.require_inside('lp',WHOLE,root=Path(os.environ['CEAROI_ROOT']))
    z=np.load(folder/'readback.npy')
    c=load_json(folder/'charts.json')
    q,f=regular_grid(z,c)
    native,first=measures(z,f,1);resampled,second=measures(q,f,1)
    write(folder/'measures.json',dict(native=native,common_metric_grid=resampled,native_failed=first,common_grid_failed=second,
         uniform_grid=f,maximum_resampling_difference_m=float(np.max(abs(q-z)))))


if __name__=='__main__':main(Path(sys.argv[1]))
