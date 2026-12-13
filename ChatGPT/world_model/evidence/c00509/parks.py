from pathlib import Path
import json
from geology import geology
from world_model.evidence.wa33.common import dispatch,write
from world_model.obligations import declared
from world_model.safe_io import file_identity

def main(a):
    assert declared.record()['declaration']['no_world_region']
    d=Path(__file__).resolve().parent
    inventory=json.loads((d.parent/'c00409/REFERENCE-INVENTORY.json').read_bytes())
    cany=next(Path(inventory['folder']).rglob('cany_geology_gpkg.zip'))
    assert file_identity(cany)['sha256']==next(f['sha256'] for f in inventory['local_files'] if f['name']==cany.name)
    rows={}
    for key,path,source in [('CANY',cany,'Local NPS record 2308549'),('CALN',d/'caln_geology_gpkg.zip','https://irma.nps.gov/DataStore/DownloadFile/700317')]:
        img,row=geology(path,key)
        row['source']=source
        img.save(a.out/(key+'.png'))
        rows[key]=row
    write(a.out/'SOURCES.json',rows)
if __name__=='__main__':
    dispatch(main)
