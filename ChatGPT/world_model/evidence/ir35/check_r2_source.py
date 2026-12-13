"""Check this island batch from the installed grids, including independent physical drainage."""
import os
import sys
from pathlib import Path

from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/'is35'
sys.path.insert(0,str(SOURCE))
from verify import examine

def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination'])
    build=HERE/args.out.parent.name.replace('check_','build_')/'out/BUILT.json'
    batch=load_json(build)
    survey={r['island']['gazetteer_id']:r for r in load_json(SOURCE/'survey_r2/out/SITES.json')['candidates']}
    checked={}
    for record in sorted(HERE.glob('check_r*/out/CHECK.json')):
        prev=load_json(record)
        if prev['variant']!=batch['variant']:continue
        for site in prev['sites']:
            assert site['manifest'] not in checked
            checked[site['manifest']]=site['identity']
    # A committed GeoTIFF survives a worker interrupt between installation and
    # its batch receipt. Discover it by its immutable terrain manifest on restart.
    group='lp-plateau-island-'+batch['variant']+'-*.json'
    paths=sorted((store/'releases').glob(group))
    assert all(file_identity(store/'releases'/name)==identity for name,identity in checked.items())
    pending=[p for p in paths if p.name not in checked]
    results=[]
    for path in pending[:3]:
        code=load_json(path)['summary']['island']
        results.append(examine(store,path,survey[code],root,args.out))
    write(args.out/'CHECK.json',dict(status='CHECKED',variant=batch['variant'],build=file_identity(build),
        registry=declared.record()['registry_sha256'],sites=results,installed=len(paths),
        previously_checked=len(checked),remaining_to_check=len(pending)-len(results)))

if __name__=='__main__':dispatch(main)
