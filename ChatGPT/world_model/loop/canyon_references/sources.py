"""Retrieve mapped exclusions and reach geometry within each 10 km study window."""
import json, urllib.request, urllib.parse, math, time
from pathlib import Path
D=Path(__file__).resolve().parent
# Center coordinates east, north. Reserve the entire Lodore reach before measurement.
sites=dict(bryce=(-112.158,37.600),canyonlands=(-109.927,38.395),salt=(-109.748,38.143),grand=(-112.094,36.106),dinosaur=(-108.982,40.548))
def frame(lon,lat):
    t=math.radians(lat)
    return (111412.84*math.cos(t)-93.5*math.cos(3*t),111132.92-559.82*math.cos(2*t)+1.175*math.cos(4*t))
def acquire():
    layers={'streams':('hydro','nhd',6),'water':('hydro','nhd',12),'areas':('hydro','nhd',9),'hydrolines':('hydro','nhd',2),'hydropoints':('hydro','nhd',0)}
    layers.update({f'roads{i}':('carto','transportation',i) for i in (29,30,31,32,33,35,36)})
    for name,(lon,lat) in sites.items():
        sx,sy=frame(lon,lat)
        box=','.join(str(x) for x in (lon-5100/sx,lat-5100/sy,lon+5100/sx,lat+5100/sy))
        for key,(host,service,layer) in layers.items():
            f=D/f'{name}-{key}.json'
            if f.exists():continue
            q=dict(f='json',where='1=1',geometry=box,geometryType='esriGeometryEnvelope',inSR=4269,outSR=4269,spatialRel='esriSpatialRelIntersects',outFields='*',returnGeometry='true')
            url=f'https://{host}.nationalmap.gov/arcgis/rest/services/{service}/MapServer/{layer}/query?'+urllib.parse.urlencode(q)
            for attempt in range(3):
                try:
                    with urllib.request.urlopen(url,timeout=30) as resp: data=json.loads(resp.read(12000000))
                    if 'features' not in data or data.get('exceededTransferLimit'):raise ValueError(str(data.get('error','incomplete data')))
                    data['request_url']=url
                    f.write_text(json.dumps(data),encoding='utf8')
                    break
                except Exception as e:
                    if attempt==2:print(name,key,str(e),flush=True)
if __name__=='__main__':acquire()

