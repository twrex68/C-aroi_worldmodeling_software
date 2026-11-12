"""Bounded primary-source metadata for landscape role review.
REUSE CHECK: verified_windows_response preserves transport and failed requests;
existing footprints and providers only. This is evidence, not admission.
"""
from pathlib import Path
import argparse,hashlib,json,time,traceback
from c1_etopo_windows_v11 import verified_windows_response
R=Path(__file__).resolve().parents[4]
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
items=[('southland_service','https://maps.es.govt.nz/image/rest/services/Imagery/ImageCache2023/MapServer?f=pjson',2000000),
 ('southland_layers','https://maps.es.govt.nz/image/rest/services/Imagery/ImageCache2023/MapServer/layers?f=pjson',8000000),
 ('cordoba_landscape','https://www.iaph.es/export/sites/default/galerias/conoce-el-patrimonio/documentos/paisaje_campina_cordoba.pdf',20000000),
 ('jerez_landscape','https://www.iaph.es/export/sites/default/galerias/conoce-el-patrimonio/documentos/paisaje_campina_jerez.pdf',20000000),
 ('pnoa_product_lineage','https://pnoa.ign.es/web/portal/pnoa-lidar/productos-a-descarga',3000000)]
rows=[]
for name,url,cap in items:
    row=dict(id=name,url=url);rows.append(row)
    try:
        with verified_windows_response(url,cap,O/name,request_seconds=20):pass
        p=O/name/'response.bin';row.update(path=p.relative_to(R).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size)
        if name.startswith('southland'):
            data=json.loads(p.read_text());assert 'error' not in data,data
            if 'layers' in data:row['layers']=[{k:l.get(k) for k in ('id','name','type','description','extent','subLayerIds')} for l in data['layers']]
    except Exception as exc:row['failure']=repr(exc)
    (O/'REPORT.json').write_text(json.dumps(dict(results=rows,new_admission_km2=0,layouts=0),indent=2)+'\n',encoding='utf-8')
    print(name,row.get('bytes'),row.get('failure'),flush=True)
