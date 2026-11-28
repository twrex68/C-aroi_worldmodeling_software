"""Preserve ArcGIS display statistics separately and restore the byte-identified production VRT."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
from xml.etree import ElementTree as ET
from world_model.lp_production_store import store_lock
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
def signature(doc,base):
    def source(item):
        f=item.find('SourceFilename')
        actual=(base/f.text if f.get('relativeToVRT')=='1' else Path(f.text)).resolve()
        rectangles=[tuple(float(item.find(k).get(n)) for n in ('xOff','yOff','xSize','ySize')) for k in ('SrcRect','DstRect')]
        return (item.tag,str(actual),item.findtext('SourceBand'),rectangles,
                tuple((c.tag,(c.text or '').strip()) for c in item if c.tag not in ('SourceFilename','SourceProperties','SrcRect','DstRect','SourceBand')))
    return (tuple(int(doc.get(x)) for x in ('rasterYSize','rasterXSize')),
            tuple(map(float,doc.findtext('GeoTransform').split(','))),
            [(b.get('band'),b.get('dataType'),float(b.findtext('NoDataValue')),
              [source(c) for c in b if c.tag in ('SimpleSource','ComplexSource')]) for b in doc.findall('VRTRasterBand')])

def main(out):
    project=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=project)
    root=Path(load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')['destination'])
    formed=load_json(HERE.parent/'nc29/present_r5/out/GIS.json')
    original=HERE.parent/'nc29/present_r5/w/LP-northern-fjords-50m.vrt'
    expected=load_json(root/formed['release'])['files'][formed['gis_mosaic']]
    target=root/formed['gis_mosaic']
    assert file_identity(original)==expected
    with store_lock(root/'.lp-writer.lock'):
        old=file_identity(target)
        if old!=expected:
            content=target.read_bytes()
            assert hashlib.sha256(content).hexdigest()==old['sha256']
            current=ET.fromstring(content);known=ET.parse(original).getroot()
            assert signature(current,target.parent)==signature(known,target.parent)
            assert current.find('SRS').text.strip()==known.find('SRS').text.strip()
            assert current.findall('.//MDI[@key="STATISTICS_MEAN"]')
            folder=Path(load_json(HERE.parent/'av30/export_r1/out/VIEW.json')['folder'])
            backup=folder/('ArcGIS-display-metadata-'+old['sha256'][:12]+'.xml')
            if not backup.exists():backup.write_bytes(content)
            assert file_identity(backup)==old
            with tempfile.NamedTemporaryFile(dir=target.parent,suffix='.lp-part',delete=False) as f:
                tmp=Path(f.name)
                f.write(original.read_bytes())
            try:
                assert file_identity(tmp)==expected and file_identity(target)==old
                os.replace(tmp,target)
            finally:
                if tmp.exists():tmp.unlink()
        assert file_identity(target)==expected
    (out/'RESTORE.json').write_text(json.dumps(dict(status='PASS',product=formed['gis_mosaic'],before=old,after=expected,
                display_metadata_saved=old!=expected),indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.out)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
