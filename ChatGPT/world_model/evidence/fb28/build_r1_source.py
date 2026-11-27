"""Build relocatable fine-grid terrain for original fjord mouths and their drawn orange limbs."""
import argparse,hashlib,io,json,os,traceback
from pathlib import Path
import numpy as np
from world_model.checkpoint import CheckpointStore
from world_model.completion import canonical_bytes
from world_model.contracts import ContractError
from world_model.lp_authored_fjord_junction import features,construct,CANDIDATES_SHA
import world_model.lp_authored_fjord_junction as model
from world_model.safe_io import file_identity

def build(out):
    root=Path(os.environ['CEAROI_ROOT'])
    rows,tf,cls,sea=features(root)
    source=file_identity(Path(model.__file__))['sha256']
    results=[];held=[];used=set()
    for record in rows:
        if record['plate'] in used:continue
        try:fields,r=construct(root,record,tf,cls,sea)
        except ContractError as exc:
            held.append(dict(trunk=record['trunk']['id'],branch=record['branch']['id'],reason=str(exc)))
            continue
        used.add(record['plate'])
        r.update(source_art_candidates_sha256=CANDIDATES_SHA,producer_sha256=source,
                 original_ink=[{k:v for k,v in s.items() if k!='native_poly'} for s in record['original_sources']])
        journal=out/record['plate']/'journal'
        signature=hashlib.sha256(canonical_bytes(dict(trunk=r['trunk'],branch=r['branch'],controls=CANDIDATES_SHA,code=source))).hexdigest()
        st=CheckpointStore(journal,signature,max_blob_bytes=6*1024*1024,max_entries=1)
        with io.BytesIO() as b:
            np.savez_compressed(b,**fields)
            st.commit(b.getvalue(),r)
        doc=st.recover()[0]
        r=dict(r,journal=journal.relative_to(Path(__file__).resolve().parents[4]).as_posix(),commit_sha256=file_identity(journal/'commit-000001.json')['sha256'],blob_sha256=doc['blob']['sha256'])
        results.append(r)
    return dict(schema='lp-authored-fjord-junction-terrain-v1',built=results,held=held)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:(a.out/'BUILD.json').write_text(json.dumps(build(a.out),indent=2,allow_nan=False)+'\n',encoding='utf8')
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf8');raise
