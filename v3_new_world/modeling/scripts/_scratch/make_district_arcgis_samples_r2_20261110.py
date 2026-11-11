"""Extend the tested source sampler to DEMNAS and explicit fine-product probes.
The first trial retained Greenland; Norway and US exports timed out with a
large mixed-resolution lock. A named fine-product probe diagnoses that cost.
"""
from pathlib import Path
import hashlib
p=Path(__file__).parent;source=p/'district_arcgis_samples_20261110.py';raw=source.read_text(encoding='utf-8')
old="service=('https://overlord.pgc.umn.edu/arcgis/rest/services/elevation/pgc_arcticdem_mosaics_latest/ImageServer' if provider=='ARCTICDEM' else 'https://hoydedata.no/arcgis/rest/services/DTM/ImageServer')\n            assert provider in ['ARCTICDEM','KARTV']"
new="service={'ARCTICDEM':'https://overlord.pgc.umn.edu/arcgis/rest/services/elevation/pgc_arcticdem_mosaics_latest/ImageServer','KARTV':'https://hoydedata.no/arcgis/rest/services/DTM/ImageServer','DEMNAS':'https://geoservices.big.go.id/raster/rest/services/DEMNAS/DEM_Indonesia/ImageServer'}[provider]"
assert raw.count(old)==1;raw=raw.replace(old,new)
old="fine=[f for f in feats if f.get('lowps') is not None and 0<float(f['lowps'])<25]"
new="""scale=111320 if provider=='DEMNAS' else 1
        fine=[f for f in feats if f.get('lowps') is not None and 0<float(f['lowps'])*scale<25]
        if cfg.get('source_selection')=='documented_fine_product':
            if provider.startswith('US3DEP'):
                fine=[f for f in fine if '/13/TIFF/' in str(f.get('url',''))]
            elif provider=='KARTV':fine=[f for f in fine if float(f['lowps'])==10]
        result['source_selection']=cfg.get('source_selection','available_fine_rasters')
        result['source_pixel_units']='degrees' if provider=='DEMNAS' else 'metres'"""
assert raw.count(old)==1;raw=raw.replace(old,new)
raw=raw.replace('enumerate(range(0,n,2048))','enumerate(range(0,n,cfg.get(\'block_pixels\',2048)))')
raw=raw.replace('min(2048,n-x0);ny=min(2048,n-y0)',"min(cfg.get('block_pixels',2048),n-x0);ny=min(cfg.get('block_pixels',2048),n-y0)")
dest=p/'district_arcgis_samples_20261110_r2.py';compile(raw,str(dest),'exec')
with dest.open('x',encoding='utf-8') as f:f.write(raw)
print(dict(parent_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),sha256=hashlib.sha256(dest.read_bytes()).hexdigest()))
