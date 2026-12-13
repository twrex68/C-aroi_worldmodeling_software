"""Reconcile immutable eastern continuations, rebinding georeferencing, sampled heights and actual sea outlets."""
import argparse,hashlib,json,os,tempfile,traceback
from collections import Counter
from pathlib import Path
from world_model.evidence.cj30.reconcile import bounds,PREC
from world_model.evidence.la33.location import WHOLE,EV,POLICY,write
from world_model.evidence.la33.verify import neighbour_faces
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from install import check
HERE=Path(__file__).resolve().parent

def main(work,out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',WHOLE,root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    roster={r['id']:r for r in load_json(HERE/'survey_r1/out/CONTACTS.json')['contacts']}
    existing={};fresh={};done=set();held={};counts=Counter();areas=Counter();manifestids={}
    lim=load_json(EV.parent/'profiles/level_plain_registered_ranges_v2.json')['referee_ranges']
    for mf in sorted((store/'releases').glob('*.json')):
        ours=mf.name.startswith('plain-interior-east-')
        if not ours and not mf.name.startswith(('plain-interior-v2-la33-','plain-interior-v2-ln33-','coastal-plain-','coastal-catchments-','inland-plain-42-19-')):continue
        m=load_json(mf);s=m['summary'];cat=s.get('catalog')
        if not cat:continue
        assert file_identity(store/cat)==m['files'][cat]
        if ours:
            assert not (set(s['planned'])&done);done.update(s['planned'])
            for p,h in m['files'].items():assert file_identity(store/p)==h
            manifestids[mf.name]=file_identity(mf)
            held.update({r['id']:r['reason'] for r in s['outcomes'] if r['status']!='VERIFIED'})
        for row in load_json(store/cat):
            if not ours:existing[row['tile']]=row;continue
            b=load_json(store/row['construction']);site=roster[b['id']]
            assert site['fine_samples']==row['dry_samples']==b['dry_samples']
            assert row['independent']==check(store,store/row['terrain'],store/row['receiver_and_restart'],b)
            for w in b['windows']:assert all(lo<=w['measures'][k]<=hi for k,(lo,hi) in lim.items())
            assert b['maximum_primary_step_m']<.02
            counts[row['block']]+=b['dry_samples'];areas[row['block']]+=b['dry_area_km2'];fresh[row['tile']]=row
    assert len(fresh)+len(held)==len(done)
    edges={n:bounds(r['frame']) for n,r in (existing|fresh).items()}
    for n in fresh:
        a=edges[n]
        for other,b in edges.items():
            if n==other:continue
            overlap_x=min(a['E'],b['E'])-max(a['W'],b['W'])
            overlap_y=min(a['N'],b['N'])-max(a['S'],b['S'])
            assert overlap_x<=PREC or overlap_y<=PREC,(n,other,overlap_x,overlap_y)
    joins=neighbour_faces(fresh,existing|fresh,store);primary=[j for j in joins if j['primary']]
    assert len(primary)==len(fresh)
    assert all(j['max_step_m']<=.800001 for j in joins)
    result=dict(status='CHECKED',registry=declared.record()['registry_sha256'],census=len(roster),processed=len(done),
          installed=len(fresh),held=held,remaining=len(roster)-len(done),dry_samples=sum(counts.values()),dry_area_km2=sum(areas.values()),
          dry_samples_by_block=counts,dry_area_km2_by_block=areas,source_manifests=manifestids,faces=joins)
    name='plain-interior-east-index-'+str(len(fresh))+'-'+hashlib.sha256(json.dumps(result,sort_keys=True).encode()).hexdigest()[:12]
    work.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        tmp=Path(tmp);f=tmp/'index.json';write(f,result);p='restart/whole-LP/'+name+'.json'
        rec=publish(store,name,{p:(f,file_identity(f))},dict(index=p,installed=len(fresh),remaining=len(roster)-len(done)),policy,tmp)
    write(out/'VERIFIED.json',dict(index=p,manifest=rec['manifest'],**result))

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ['work','out']:ap.add_argument('--'+k,type=Path,required=True)
    a,_=ap.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.work,a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
