"""Reopen all delivered catalogue files and retain any precise failure for diagnosis."""
import argparse,os,sys,traceback
from pathlib import Path
from world_model.obligations import declared
from world_model.safe_io import load_json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'st28'))
from check import verify
from world_model.lp_production_store import store_lock
from world_model.safe_io import file_identity
from xml.etree import ElementTree as ET
import json

def check(out):
    policy=load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')
    root=Path(policy['destination'])
    name='terrain/fjords/s13/combined-c7337ef845d11d/R13-1-mouth.tif.aux.xml'
    with store_lock(root/'.lp-writer.lock'):
        retained={}
        path=root/name
        if path.exists():
            identity=file_identity(path)
            assert identity==dict(bytes=2619,sha256='a2351151ec9c0a39ef38a0adb67149b9c60b70c1bb2af477fa1556fdf3fa9af1')
            tree=ET.parse(path).getroot()
            assert tree.tag=='PAMDataset' and [b.get('band') for b in tree]==['1','2']
            for b,title in zip(tree,('Terrain or bed elevation (m)','Water surface (m)')):
                assert b.tag=='PAMRasterBand' and b.findtext('Description')==title
                assert {x.tag for x in b}=={'Description','Histograms','Metadata'}
                assert all(x.tag=='MDI' and x.get('key').startswith('STATISTICS_') for x in b.find('Metadata'))
                assert all(x.tag=='HistItem' for x in b.find('Histograms'))
                for h in b.findall('Histograms/HistItem'):
                    assert {v.tag for v in h}=={'HistMin','HistMax','BucketCount','IncludeOutOfRange','Approximate','HistCounts'}
            retained[name]=identity
        verify(out,policy,root,display_statistics=retained)
        (out/'GIS_STATISTICS.json').write_text(json.dumps(retained,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    args,_=p.parse_known_args();args.out.mkdir(parents=True,exist_ok=True)
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    try:check(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
