"""Exercise a divided plain on two unequal grids, genuine dual outlets and partially intersecting edges."""
import numpy as np
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
from edge_install import interval_area,residual,routing

def check():
    f=dict(H=3,W=4,lat_n=40.,lon_w=1.,dlon_deg=.00021,dlat_deg=.00025)
    source=dict(f,W=2,lon_w=f['lon_w']+4*f['dlon_deg'],dlon_deg=.00025)
    lat=f['lat_n']-(np.arange(3)+.5)*f['dlat_deg']
    z=np.broadcast_to(np.array([1.,3.,2.,1.]),(3,4)).copy()
    neighbor=[[(y,f['lon_w']-.00012,0.1,0,i)] for i,y in enumerate(lat)]
    with MemoryFile() as mem:
        with mem.open(driver='GTiff',width=2,height=3,count=2,dtype='float64',
                transform=from_origin(source['lon_w'],f['lat_n'],source['dlon_deg'],f['dlat_deg'])) as ds:
            ds.write(np.broadcast_to([.5,np.nan],(3,2)),1);ds.write(np.broadcast_to([np.nan,0.],(3,2)),2)
        saved,west=routing(z,mem.name,f,source,neighbor)
        assert west==6
        assert np.all(saved['outlet_coast'][:,:2]==1) and np.all(saved['outlet_coast'][:,2:]==0)
        assert np.array_equal(saved['terminal_in_coast'][:,0],np.arange(3))
        assert np.array_equal(saved['terminal_in_coast'][:,-1],1+2*np.arange(3))
        z[1,1]=-5.
        try:routing(z,mem.name,f,source,neighbor)
        except AssertionError as error:assert 'sink' in str(error)
        else:raise AssertionError('A deliberately introduced physical sink passed')
    fr=dict(H=2,W=5,lat_n=1.,lon_w=0.,dlon_deg=.2,dlat_deg=.1)
    p=residual(fr,[dict(intersection=[0.,.9,.02,1.])],.02)
    assert len(p)==1 and abs(p[0]['area_km2']-interval_area(0.,.8,.02,.9))<1.e-10
    assert residual(fr,[dict(intersection=[0.,.8,.02,1.])],.02)==[]
    print('Two real outlets, both receiver charts, a blocked sink, and full and partial geographic intersections passed.')

if __name__=='__main__':check()
