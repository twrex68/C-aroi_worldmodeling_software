"""Independently reconcile resumed releases and the actual shared dry GIS faces."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import tempfile

import numpy as np
from world_model.evidence.cj30.reconcile import bounds,face,DEG_M,PREC
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from world_model.evidence.la33.location import HERE,EV,POLICY,WHOLE,write

def release_order(path):
    """An unsuffixed first correction precedes v2, even when the filesystem sorts '-' before '.'."""
    name=path.stem
    if '-zrepair-' not in name:return (0,name,0)
    base,sep,number=name.rpartition('-v')
    if sep and number.isdecimal():return (1,base,int(number))
    return (1,name,1)


def neighbour_faces(new, rows, store):
    edges={n:bounds(r['frame']) for n,r in rows.items()}
    seen=set()
    checks=[]
    for name in sorted(new):
        a=edges[name]
        for other,b in edges.items():
            if other==name or tuple(sorted([name,other])) in seen:
                continue
            for A,B in [('W','E'),('N','S'),('S','N'),('E','W')]:
                if abs(a[A]-b[B])>PREC:
                    continue
                if A in 'NS':
                    lo,hi=max(a['W'],b['W']),min(a['E'],b['E'])
                else:
                    lo,hi=max(-a['N'],-b['N']),min(-a['S'],-b['S'])
                if hi-lo<PREC:
                    continue
                p=face(store/rows[name]['terrain'],A)
                q=face(store/rows[other]['terrain'],B)
                ix=np.flatnonzero((p[0]>=lo-PREC)&(p[0]<=hi+PREC))
                jx=np.flatnonzero((q[0]>=lo-PREC)&(q[0]<=hi+PREC))
                if not len(ix) or not len(jx):
                    continue
                if len(ix)<len(jx):
                    p,q=q,p
                    ix,jx=jx,ix
                closest=np.searchsorted(q[0][jx],p[0][ix])
                left=jx[np.maximum(0,closest-1)]
                right=jx[np.minimum(len(jx)-1,closest)]
                j=np.where(abs(q[0][left]-p[0][ix])<=abs(q[0][right]-p[0][ix]),left,right)
                valid=np.isfinite(p[3][ix])&np.isfinite(q[3][j])
                ix,j=ix[valid],j[valid]
                if not len(ix):
                    continue
                dz=abs(p[3][ix]-q[3][j])
                span=np.hypot(p[1][ix]-q[1][j],(p[2][ix]-q[2][j])*np.cos(np.radians((p[1][ix]+q[1][j])*.5)))*DEG_M
                assert np.all(span>0)
                seen.add(tuple(sorted([name,other])))
                spot=int(np.argmax(dz))
                checks.append(dict(tile=name,adjacent=other,direction=A,primary=other==rows[name]['source_tile'],
                                   samples=len(ix),max_step_m=float(dz[spot]),
                                   peak_latlon=[float((p[1][ix[spot]]+q[1][j[spot]])*.5),float((p[2][ix[spot]]+q[2][j[spot]])*.5)],
                                   max_degree=float(np.degrees(np.arctan(dz/span)).max())))
                break
    return checks


def main(work,out,*,round_dir=HERE,group_name='la33'):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',WHOLE,root=data)
    policy=load_json(POLICY);store=Path(policy['destination'])
    sites=load_json(round_dir/'survey_r1/out/CONTACTS.json')['contacts']
    byname={r['id']:r for r in sites}
    old={};new={};holds={};processed=set();manifests={};totals=Counter();areas=Counter()
    ranges=load_json(EV.parent/'profiles/level_plain_registered_ranges_v2.json')['referee_ranges']
    for mf in sorted((store/'releases').glob('*.json'),key=release_order):
        fresh=mf.name.startswith('plain-interior-v2-'+group_name+'-')
        if not fresh and not mf.name.startswith(('plain-interior-v2-la33-','plain-interior-v2-ln33-','plain-interior-east-','coastal-plain-', 'coastal-catchments-', 'inland-plain-42-19-')):
            continue
        batch=load_json(mf);s=batch['summary']
        if 'catalog' not in s:
            continue
        cat=store/s['catalog']
        assert file_identity(cat)==batch['files'][s['catalog']]
        if fresh:
            for path,ident in batch['files'].items():
                assert file_identity(store/path)==ident
            if s.get('requalified_from'):
                parent=s['requalified_from']
                assert file_identity(store/'releases'/parent['manifest'])==parent['identity']
                assert set(s['planned']).issubset(holds)
                for v in s['outcomes']:
                    if v['status']=='VERIFIED':
                        del holds[v['id']]
            else:
                assert not (set(s['planned']) & processed)
            processed.update(s['planned'])
            assert all(v['id'] in byname for v in s['outcomes'])
            holds.update({v['id']:v['reason'] for v in s['outcomes'] if v['status']!='VERIFIED'})
            manifests[mf.name]=file_identity(mf)
        for row in load_json(cat):
            if not fresh:
                old[row['tile']]=row
                continue
            b=load_json(store/row['construction'])
            site=byname[b['id']]
            assert row['native_bbox']==site['owner'] and row['source_tile']==site['source']['tile']
            declared.require_inside('lp',row['native_bbox'],root=data)
            for measurement in [*b['panels'],*b['measures']]:
                assert all(lo<=measurement['measures'][k]<=hi for k,(lo,hi) in ranges.items())
            assert row['dry_samples']==row['independent']['cells']==b['dry_samples']
            assert row['independent']['seam_max_jump_m']<.02 and row['independent']['outlets']>=1
            assert row['tile'] not in new
            new[row['tile']]=row;totals[row['block']]+=row['dry_samples'];areas[row['block']]+=row['dry_area_km2']
    assert len(new)+len(holds)==len(processed)
    for n,row in new.items():
        a,b,c,d=row['native_bbox']
        for k,q in (new|old).items():
            if n==k or 'native_bbox' not in q:
                continue
            e,f,g,h=q['native_bbox']
            assert a>=g or b>=h or c<=e or d<=f,(n,k)
    checks=neighbour_faces(new,old|new,store)
    p=[a for a in checks if a['primary']]
    assert len(p)==len(new)
    secondary=[a for a in checks if not a['primary']]
    index=dict(status='CHECKED',registry=declared.record()['registry_sha256'],catalogued_parcels=len(sites),
            processed=len(processed),remaining=len(sites)-len(processed),holds=holds,installed=len(new),blocks=len(totals),
            dry_samples=sum(totals.values()),dry_area_km2=sum(areas.values()),dry_samples_by_block=totals,dry_area_km2_by_block=areas,
            max_primary_face_step_m=max((r['max_step_m'] for r in p),default=0),
            max_secondary_face_step_m=max((r['max_step_m'] for r in secondary),default=0),
            primary_samples=sum(r['samples'] for r in p),secondary_pairs=len(secondary),secondary_contacts=secondary,
            immutable_manifests=manifests)
    prefix='plain-interior-v2-'+group_name+'-index-'
    # A later directional cohort may add a verified neighbouring face without
    # changing this cohort's parcel count. Preserve each immutable reconciliation.
    revision=hashlib.sha256(json.dumps(index,sort_keys=True,separators=(',',':')).encode('utf-8')).hexdigest()[:12]
    key=prefix+str(len(processed))+'-'+str(len(new))+'-'+revision
    out.mkdir(exist_ok=True,parents=True);work.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        tmp=Path(tmp)
        write(tmp/'index.json',index)
        path=f'restart/whole-LP/{key}.json'
        receipt=publish(store,key,{path:(tmp/'index.json',file_identity(tmp/'index.json'))},
            dict(index=path,parcels=len(new),source_releases=len(manifests)),policy,tmp)
    assert load_json(store/path)==index
    write(out/'VERIFIED.json',dict(index=path,external=receipt,**index))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('work','out'):
        p.add_argument('--'+k,type=Path,required=True)
    args,_=p.parse_known_args();args.out.mkdir(exist_ok=True,parents=True)
    try:main(args.work,args.out)
    except Exception:
        import traceback
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
