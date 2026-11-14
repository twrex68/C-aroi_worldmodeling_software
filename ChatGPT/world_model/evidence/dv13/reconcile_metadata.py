"""Reconcile Current identities without inferring version from storage paths."""
import argparse,hashlib,json,re,sys,traceback,xml.etree.ElementTree as ET
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from c1_etopo_windows_v11 import verified_windows_response
from pyproj import Geod
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dv13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=read(D/'catalogue_r1/out/REPORT.json');old=read(D/'metadata_r1/out/REPORT.json');groups=[]
for ident in ('dem10','dem30'):
 p=D/'current_r1/out'/ident/'response.bin';v=read(p);assert v['total']==len(v['items'])==4
 stats=read(p.parent/'curl_stats.json');assert stats['http_code']==200 and stats['ssl_verify_result']==0
 groups.append(dict(id=ident,items=v['items'],response_path=p.relative_to(R).as_posix(),sha256=sha(p),current_tag_url=stats['url_effective']))
assert {x['sourceId'] for x in groups[0]['items']}=={x['sourceId'] for x in old['selected_historical_10m']}
def parse(p):
 root=ET.parse(p).getroot();get=lambda s:[' '.join((x.text or '').split()) for x in root.findall('.//'+s)]
 return {s:get(s) for s in ('title','pubdate','begdate','enddate','current','horizdn','altdatum','altunits','latres','longres','altres','accconst','useconst','vertaccr','horizpar','procdesc','onlink','networkr')}
metadata=[]
for x in groups[0]['items']:
 tile=re.search(r'n\d+w\d+',x['title'])[0];p=D/'metadata_r1/out'/tile/'response.bin'
 metadata.append(dict(id='dem10_'+tile,status='RETAINED_REUSED',source_id=x['sourceId'],path=p.relative_to(R).as_posix(),sha256=sha(p),fields=parse(p)))
def fetch(x):
 tile=re.search(r'n\d+w\d+',x['title'])[0];q=dict(id='dem30_'+tile,url=x['vendorMetaUrl'],source_id=x['sourceId']);folder=a.out/q['id']
 try:
  with verified_windows_response(q['url'],1500000,folder,request_seconds=5):pass
  p=folder/'response.bin';q.update(status='RETAINED',path=p.relative_to(R).as_posix(),sha256=sha(p),fields=parse(p))
 except Exception as e:q.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
 return q
with ThreadPoolExecutor(max_workers=3) as pool:metadata.extend(pool.map(fetch,groups[1]['items']))
metpath=D/'metadata_r1/out/SIM3013_met/response.bin';met=metpath.read_text(encoding='cp1252')
val=lambda name:float(re.search(name+r':\s*(-?[\d.]+)',met)[1])
bounds=[val('West_Bounding_Coordinate'),val('South_Bounding_Coordinate'),val('East_Bounding_Coordinate'),val('North_Bounding_Coordinate')]
def clip(poly,axis,cut,sign):
 result=[]
 for p,q in zip(poly,poly[1:]+poly[:1]):
  pin=sign*(p[axis]-cut)>=0;qin=sign*(q[axis]-cut)>=0
  if pin:result.append(p)
  if pin!=qin:
   t=(cut-p[axis])/(q[axis]-p[axis]);result.append([p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])])
 return result
poly=base['geometry']['study']['outline_lonlat']
for axis,cut,sign in [(0,bounds[0],1),(0,bounds[2],-1),(1,bounds[1],1),(1,bounds[3],-1)]:poly=clip(poly,axis,cut,sign)
geod=Geod(ellps='WGS84');area=abs(geod.polygon_area_perimeter(*zip(*poly))[0])/1e6
coverage=[]
for group in groups:
 boxes=[x['boundingBox'] for x in group['items']];b=base['query_bbox_lonlat']
 xs=sorted(set([b[0],b[2]]+[max(b[0],min(b[2],z[k])) for z in boxes for k in ('minX','maxX')]))
 ys=sorted(set([b[1],b[3]]+[max(b[1],min(b[3],z[k])) for z in boxes for k in ('minY','maxY')]))
 uncovered=[[(x1+x2)/2,(y1+y2)/2] for x1,x2 in zip(xs,xs[1:]) for y1,y2 in zip(ys,ys[1:]) if not any(z['minX']<=(x1+x2)/2<=z['maxX'] and z['minY']<=(y1+y2)/2<=z['maxY'] for z in boxes)]
 coverage.append(dict(product=group['id'],tiles=len(boxes),uncovered_bbox_partitions=len(uncovered),catalogue_full_context_bbox_covered=not uncovered,full_tile_bytes=sum(x['sizeInBytes'] for x in group['items'])))
report=dict(catalogue_sha256=sha(D/'catalogue_r1/out/REPORT.json'),groups=groups,metadata=metadata,coverage=coverage,
 map=dict(path=metpath.relative_to(R).as_posix(),sha256=sha(metpath),bounds_lonlat=bounds,study_intersection_outline=poly,study_intersection_geodesic_km2=area,study_outside_map_geodesic_km2=base['geometry']['study']['geodesic_area_km2']-area,scale_denominator=100000,horizontal_datum='NAD27',utm_zone=11,publication_year_conflict='Metadata says 2008; publication/readme says 2009. Map not downloaded.',eligible_area_km2=None),
 current_catalogue_historical_path_discrepancy=True,elevation_bytes_downloaded=0,source_admissions=0,
 limits=['Catalogue rectangles establish nominal spatial availability only; no raster pixel has been read.','Current query membership does not mean new acquisition; XML date range spans legacy sources.','Map compilation accuracy is not local landform-boundary certainty or DEM vertical accuracy.','No precise core or exclusion map is admitted from a 1:100000 regional map.'])
(a.out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(coverage=coverage,map_overlap_km2=area,metadata=[dict(id=x['id'],status=x['status']) for x in metadata])))
