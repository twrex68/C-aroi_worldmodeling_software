"""Withhold specific numerical identities after their direct terrain inspection."""
import os
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'fa33'))
from sites import HERE,STORE,POLICY,save,dispatch
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json

FILE='restart/fjords/v5/quality-holds/795-wall-v1.json'
BATCH='northern-fjord-quality-hold-795-wall-v1'
def run(a):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    reg=declared.record()['registry_sha256'];local=Path(__file__).resolve().parent
    view=load_json(local/'view_r1/out/VIEW.json');rec=view['source']
    record=dict(registry=reg,tile=rec['tile'],terrain=rec['terrain'],identity=rec['identity'],
        reason='Direct shading of the specialist wall shows artificial rays and planar facets around the held dry valley.',
        scope='This exact numerical terrain remains available for diagnosis. Preserve all earlier certified 795 floor, sidewall, inlet and their receivers.',
        view=view['rendered'],active_exclusion=True)
    doc=a.work/'hold.json';save(doc,record)
    release=publish(STORE,BATCH,{FILE:(doc,file_identity(doc))},dict(registry=reg,scope='Exclude this exact mixed wall from recommended regional terrain'),load_json(POLICY),a.work)
    save(a.out/'HOLD.json',dict(**record,release=release['manifest'],external=FILE))
if __name__=='__main__':
    dispatch(run)
