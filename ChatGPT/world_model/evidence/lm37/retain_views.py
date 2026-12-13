"""Retain exact native QA frames on the authorized terrain volume before local retirement."""
import hashlib
from pathlib import Path
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json
HERE=Path(__file__).resolve().parent
def main(args):
    policy=load_json(POLICY);store=Path(policy['destination'])
    paths=sorted(HERE.glob('inspect_r*/out/*.png'))
    assert paths
    identities={p.relative_to(HERE).as_posix():file_identity(p) for p in paths}
    key=hashlib.sha256(str(identities).encode()).hexdigest()[:12]
    prefix=f'terrain/lone-mountain/review/16-25-{key}/'
    files={prefix+p.relative_to(HERE).as_posix():(p,identities[p.relative_to(HERE).as_posix()]) for p in paths}
    receipt=publish(store,'16-25-native-inspection-'+key,files,
        dict(scope='Actual raw and draining native 50 m candidate relief. Shape defects remain under repair.',
             original_paths=identities),policy,args.work)
    for name,(_,identity) in files.items():assert file_identity(store/name)==identity
    write(args.out/'RETAINED.json',dict(status='PASS',release=receipt,
        local_to_retained={p.relative_to(HERE).as_posix():prefix+p.relative_to(HERE).as_posix() for p in paths},identities=identities))
if __name__=='__main__':dispatch(main)
