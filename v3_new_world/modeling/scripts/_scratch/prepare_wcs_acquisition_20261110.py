"""Configure bounded WCS strips using the verified native/delivery probe.
REUSE CHECK: raw-GIS v6 downloader and source_grid mosaic are unchanged.
The preceding DescribeCoverage and sample establish axes, format and scaling.
"""
from pathlib import Path
import json
from urllib.parse import urlencode
root=Path(__file__).resolve().parents[4];parent=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
g=json.loads((parent/'ea_catalogue_20261110/GEOMETRY.json').read_text(encoding='utf-8'))
x0,y0,x1,y1=g['bbox_54km_m'];width=(x1-x0)//8;rows=(y1-y0)//8
cuts=[y0+8*(rows*i//4) for i in range(5)];assets=[];strips=[]
base='https://environment.data.gov.uk/spatialdata/lidar-composite-digital-terrain-model-dtm-1m/wcs'
for i,(lo,hi) in enumerate(zip(cuts[:-1],cuts[1:])):
    n=width*((hi-lo)//8);assert n<20_000_000
    args=[('service','WCS'),('version','2.0.1'),('request','GetCoverage'),('coverageId',
      '13787b9a-26a4-4775-8523-806d13af58fc__Lidar_Composite_Elevation_DTM_1m'),('format','image/tiff'),
      ('subset',f'E({x0},{x1})'),('subset',f'N({lo},{hi})'),('scaleFactor','0.125'),
      ('interpolation','http://www.opengis.net/def/interpolation/OGC/1/linear')]
    ident=f'devon_dtm_{i}';assets.append(dict(id=ident,url=base+'?'+urlencode(args)))
    strips.append(dict(id=ident,bounds=[x0,lo,x1,hi],shape=[(hi-lo)//8,width],expected_data_bytes=n*4))
out=parent/'ea_acquisition_20261110';out.mkdir()
pre=dict(status='PREFLIGHT_ONLY',authorization='Approved LP-E024 roster and production continuation',centre_wgs84=[50.8,-3.8],
 geometry=g,strips=strips,source='EA 2022 composite DTM, 1 m native ImagePyramid',delivery='WCS 8 m linear interpolation; server overview filtering unqualified',
 horizontal_crs='EPSG:27700',vertical_datum='Ordnance Datum Newlyn, provider OSTN15/OSGM15',licence='Open Government Licence',
 memory_bytes=34359738368,cpu_count=4,min_free_bytes=68719476736,output_bytes=536870912,wall_seconds=600,
 limits='4 strips, each below 20 million cells; mosaic below 80 million cells; native centre retained; existing sampler guards unchanged',
 metadata_caveat='WCS range uom says W.m-2.Sr-1; provider dataset explicitly states metres. Preserve mismatch, no final qualification.',
 footprint_moved=False,mask_round_held=True,qualified=False)
for name,obj in [('catalog.json',dict(purpose='raw-gis-discovery',max_download_bytes=256*2**20,max_asset_bytes=64*2**20,assets=assets)),('PREFLIGHT.json',pre)]:
 with (out/name).open('x',encoding='utf-8') as f:json.dump(obj,f,indent=2)
print(json.dumps(dict(total_cells=width*rows,payload_bytes=width*rows*4,strips=strips)))
