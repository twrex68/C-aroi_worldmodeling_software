"""Publish restart and spatial dispatch inputs for all dry windows, and shore-ring controls."""
import argparse
import os
from pathlib import Path
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from publish import E,POLICY,save

def main(work,out):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    files={}
    def use(src,dst):
        path=E/src
        files[dst]=(path,file_identity(path))
    data=load_json(E/'io28/resolve_r1/out/RESOLUTION.json')
    assert data['status']=='PASS' and data['missing_both']==0
    for folder,names in [('bind_r1',['INDEX.json','FACES.npz']),('resolve_r1',['CONTACTS.json','CONTACTS.npz','RESOLUTION.json'])]:
        for name in names:
            use('io28/'+folder+'/out/'+name,'restart/whole-LP/coast-dispatch/'+name)
    for folder,name in [('controls_r1','RING_CONTROLS.npz'),('verify_r1','RELIEF_CONTROLS.npz')]:
        use('rb28/'+folder+'/out/'+name,'drainage/24-74/'+name)
    for name in ('TILES.json','COAST.json'):
        use('co28/plan_r1/out/'+name,'restart/whole-LP/coastal-frontages/'+name)
    policy=load_json(POLICY)
    summary=dict(dispatch_windows=3849,newly_resolved_windows=data['windows'],resolved_native_dry_cells=data['dry_native_cells'],
                 lake_shore_plain_cells=17627,missing_district_and_island=data['missing_both'])
    result=publish(Path(policy['destination']),'native-terrain-controls-001',files,summary,policy,work)
    save(out,dict(status='PASS',**result))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('out','work'):
        p.add_argument('--'+key,type=Path,required=True)
    args,_=p.parse_known_args()
    main(args.work,args.out)
