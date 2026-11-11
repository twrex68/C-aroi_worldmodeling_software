"""Bind the verified numeric WCS reader to Estonia's documented 10 m DTM."""
from pathlib import Path
import hashlib
p=Path(__file__).parent;s=(p/'district_spain_wcs_20261110.py').read_text(encoding='utf-8')
s=s.replace('numeric MDT05 WCS','numeric Estonian DTM10 WCS').replace("'IGN/CNIG MDT05 WCS'","'Estonian Land and Spatial Development Board DTM 10 m WCS'")
s=s.replace("epsg=4083 if ident in ['tenerife','la_palma','gran_canaria'] else 25830","epsg=3301")
s=s.replace("f'Elevacion{epsg}_5'","'dtm-10'").replace("('scaleFactor','0.2')","('scaleFactor','0.4')").replace('https://servicios.idee.es/wcs-inspire/mdt?','https://teenus.maaamet.ee/ows/wcs-dtm?').replace('source_native_spacing_m=5','source_native_spacing_m=10').replace('native 5 m originals','native 10 m originals')
d=p/'district_estonia_wcs_20261110.py'
with d.open('x',encoding='utf-8') as f:f.write(s)
print(hashlib.sha256(d.read_bytes()).hexdigest())
