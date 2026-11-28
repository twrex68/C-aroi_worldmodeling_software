"""Merge the independent directional inventories and rehash the repaired physical completions."""
import argparse,hashlib,json,os,tempfile,traceback
from collections import Counter
from pathlib import Path
from world_model.evidence.la33.verify import main as audit
from world_model.evidence.la33.location import EV,POLICY,WHOLE,write
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json

def main(work,out):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',WHOLE,root=data)
    policy=load_json(POLICY);store=Path(policy['destination'])
    totals=Counter();area=Counter();indices={};held={};remaining=0;installed=0;processed=0
    work.mkdir(parents=True,exist_ok=True)
    for direction in ('la33','ln33'):
        target=out/direction;target.mkdir()
        audit(work/direction,target,round_dir=EV/direction,group_name=direction)
        index=load_json(target/'VERIFIED.json');assert index['status']=='CHECKED'
        assert index['max_secondary_face_step_m']<=.800001
        for k,v in index['dry_samples_by_block'].items():totals[k]+=v
        for k,v in index['dry_area_km2_by_block'].items():area[k]+=v
        indices[direction]=dict(file=index['index'],identity=file_identity(store/index['index']))
        remaining+=index['remaining'];installed+=index['installed'];processed+=index['processed'];held.update(index['holds'])
    assert remaining+processed==586 and installed+len(held)==processed
    result=dict(registry=declared.record()['registry_sha256'],status='CHECKED',planned=586,processed=processed,
         remaining=remaining,installed=installed,held=held,dry_samples=sum(totals.values()),dry_area_km2=sum(area.values()),
         dry_samples_by_block=totals,dry_area_km2_by_block=area,source_indices=indices)
    fingerprint=hashlib.sha256(json.dumps(result,sort_keys=True).encode()).hexdigest()[:12]
    name='plain-interior-v2-final-'+str(installed)+'-'+fingerprint
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        tmp=Path(tmp);f=tmp/'summary.json';write(f,result)
        relative='restart/whole-LP/'+name+'.json'
        receipt=publish(store,name,{relative:(f,file_identity(f))},dict(indices=indices,completion=relative,
                installed=installed,held=len(held),remaining=remaining),policy,tmp)
    write(out/'VERIFIED.json',dict(**result,index=relative,manifest=receipt['manifest']))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('work','out'):p.add_argument('--'+k,type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.work,a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
