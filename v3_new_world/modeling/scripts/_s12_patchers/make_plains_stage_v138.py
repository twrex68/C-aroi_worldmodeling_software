"""Bound full-frame collar cost using exact nearest rectangular-edge samples.
REUSE CHECK: metric v1 great-circle distance and v137 frame validation.
No approximation to a square grid; other functions remain unchanged.
"""
from pathlib import Path


def main():
    root=Path(__file__).resolve().parents[1]
    old=(root/'l3_plains_stage_v137.py').read_text(encoding='utf-8')
    addition='''

def district_boundary_distance(frame):
    """Distance in metres to the nearest boundary cell centre of a lat/lon frame.

    On each constant-latitude edge the closest longitude is the query column.
    On each meridian the dot-product maximum occurs at atan2(sin(phi),
    cos(phi)*cos(delta_lon)); the two enclosing sampled rows and endpoints
    suffice. This avoids a large KD-tree search for every interior cell.
    """
    import cearoi_metric_v1 as metric
    h,w=frame['H'],frame['W']
    district_latlon_geometry(frame,(h,w))
    lat_n=frame['lat_n']-.5*frame['dlat_deg']
    lat_s=frame['lat_n']-(h-.5)*frame['dlat_deg']
    lon_w=frame['lon_w']+.5*frame['dlon_deg']
    lon_e=frame['lon_w']+(w-.5)*frame['dlon_deg']
    longitude=frame['lon_w']+(np.arange(w)[None,:]+.5)*frame['dlon_deg']
    result=np.empty((h,w),float)
    for start in range(0,h,64):
        rows=np.arange(start,min(start+64,h))[:,None]
        latitude=frame['lat_n']-(rows+.5)*frame['dlat_deg']
        closest=np.broadcast_to(np.minimum(latitude-lat_s,lat_n-latitude)*metric.KM_PER_DEG,
                                (len(rows),w)).copy()
        for edge in (lon_w,lon_e):
            optimum=np.degrees(np.arctan2(np.sin(np.radians(latitude)),
                np.cos(np.radians(latitude))*np.cos(np.radians(longitude-edge))))
            fractional=(frame['lat_n']-optimum)/frame['dlat_deg']-.5
            low=np.clip(np.floor(fractional),0,h-1)
            high=np.clip(np.ceil(fractional),0,h-1)
            for candidate in (low,high,np.zeros_like(low),np.full_like(low,h-1)):
                target_lat=frame['lat_n']-(candidate+.5)*frame['dlat_deg']
                closest=np.minimum(closest,metric.gc_km(latitude,longitude,target_lat,edge))
        result[start:start+len(rows)]=closest*1000.
    return np.maximum(result,0.)
'''
    p=root/'l3_plains_stage_v138.py';assert not p.exists();p.write_bytes((old+addition).encode('utf-8'))


if __name__=='__main__':main()
