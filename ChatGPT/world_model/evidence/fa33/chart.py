"""Vectorized conversion on the production northern LCC, in 50 m grid units."""
import numpy as np
from pyproj import Proj

projection=Proj('+proj=lcc +lat_0=70 +lat_1=70 +lon_0=68 +R=10512070 +units=m +no_defs')

def project(lat,lon):
    x,y=projection(lon,lat)
    return -np.asarray(y)/50.,np.asarray(x)/50.,None

def inverse(row,col):
    lon,lat=projection(np.asarray(col)*50.,-np.asarray(row)*50.,inverse=True)
    return lat,lon
