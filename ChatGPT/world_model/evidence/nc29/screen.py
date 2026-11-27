"""Reopen the active high-latitude controls before constructing coast-wide sheets."""
import argparse
import gzip
import json
import os
from pathlib import Path
import numpy as np
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent
MODEL=HERE.parents[1]
POLICY=MODEL/'evidence/rg28/EXTERNAL_RETENTION.json'
def main(out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination'])
    reg=Registry(str(root),str(MODEL/'obligations/REGISTRY.json'))
    rules=reg.check({'bbox':[0,0,2000,8192]})['hits']
    with gzip.open(store/'restart/fjords/s13/source-attributes.json.gz','rt',encoding='utf8') as f:
        attrs=json.load(f)
    index=load_json(store/'restart/fjords/s13/network-production-v3.json')
    assert index['active_registry_sha256']==declared.record()['registry_sha256']
    for p,ident in index['active_files'].items():assert file_identity(store/p)==ident
    doc=dict(active=index['active_registry_sha256'],rules=[r['obligation_id'] for r in rules],
        source_keys=list(attrs),exclusions={k:v for k,v in attrs.items() if 'clear_sea' in k or 'artifac' in k},
        bays=index['side_bays'],input=store.as_posix(),base=load_json(store/index['geometry_index'])['partition_sha256'])
    out.mkdir(exist_ok=True,parents=True);(out/'SCREEN.json').write_text(json.dumps(doc,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    main(a.out)
