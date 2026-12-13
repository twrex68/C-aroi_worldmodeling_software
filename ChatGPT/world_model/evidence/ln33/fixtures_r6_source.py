"""Measure north- and south-facing interior charts with exact registered spacings."""
import argparse
from pathlib import Path
import numpy as np
import cearoi_metric_v1 as planet
from world_model.lp_plain_catchment import raw_receivers
from relief import build_surface
from location import HERE,EV,POLICY,WHOLE,write
from world_model.safe_io import file_identity,load_json
from world_model.obligations import declared

def grade_regression():
    import importlib.util,os
    from relief import native_grade,ShapeLimit
    from carve import groups
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',WHOLE,root=data)
    store=Path(load_json(POLICY)['destination'])
    parent=load_json(store/'releases/plain-interior-v2-ln33-038.json')
    path='ChatGPT/world_model/evidence/ln33/relief.py'
    sha=parent['summary']['source_sha256'][path]
    archived=store/'restart/whole-LP/plain-interior-sources'/(sha+'.py')
    assert file_identity(archived)['sha256']==sha
    spec=importlib.util.spec_from_file_location('captured_meridional_grade',archived)
    previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
    f=dict(dlat_deg=49.5/(1000*planet.KM_PER_DEG))
    case=dict(id='manufactured-anchor',shore='N',owner=[0,0,20,4],sub=[45,30],coast_km=np.tile(np.linspace(5.,60.,22)[:,None],(1,6)))
    edge=1.+np.arange(120)*.002+1.3e-10
    try:previous.native_grade(case,edge,f)
    except AssertionError:pass
    else:raise AssertionError('Archival constructor retained an unrepresentable float32 anchor')
    exact=native_grade(case,edge,f)
    assert np.array_equal(exact[0],edge) and np.all(np.diff(exact,axis=0)>0)
    case=dict(case,id='manufactured-reversal',coast_km=np.tile(np.linspace(97.,1.,22)[:,None],(1,6)))
    for provider,error in ((previous.native_grade,AssertionError),(native_grade,ShapeLimit)):
        try:provider(case,np.ones(120),f)
        except error:pass
        else:raise AssertionError('Falling coastal grade escaped its gate')
    sites=load_json(HERE/'survey_r1/out/CONTACTS.json')['contacts']
    rows=[]
    for site in groups(sites)[38]:
        declared.require_inside('lp',site['owner'],root=data)
        with np.load(store/site['source']['receiver_and_restart']) as packet:
            empirical=packet['land_height_m'][-1 if site['shore']=='N' else 0]
        frame=site['source']['frame']
        try:
            historical=previous.native_grade(site,empirical,frame);old='PASS'
        except AssertionError:old='ASSERTED'
        try:
            adjustment={}
            actual=native_grade(site,empirical,frame,grade_report=adjustment);new='PASS'
            assert np.array_equal(actual[0],empirical) and np.all(np.diff(actual,axis=0)>0)
            if old=='PASS':assert np.array_equal(actual,historical)
        except ShapeLimit as exc:new=str(exc)
        rows.append(dict(id=site['id'],historical=old,current=new,fit=adjustment,float32_anchor_exact=bool(np.array_equal(empirical.astype(np.float32),empirical))))
    assert any(v['historical']=='ASSERTED' for v in rows)
    return dict(historical_sha=sha,manufactured_exact_anchor=True,manufactured_reversal_held=True,real_group=rows)

def main(out):
    grade=grade_regression()
    write(out/'GRADE.json',grade)
    cases=[]
    for north in (True,False):
        for cells in (4,10):
            sy,sx=45,36
            n,w=cells*sy,4*sx
            distances=np.tile((15+np.arange(cells+2)*2.)[:,None],(1,6))
            if not north:distances=distances[::-1]
            case=dict(id='synthetic-'+str(north)+'-'+str(cells),shore='N' if north else 'S',
                owner=[10,12,10+cells,16],sub=[sy,sx],coast_km=distances.tolist())
            f=dict(H=135,W=w,lat_n=38.,lon_w=40.,dlat_deg=float(49/(1000*planet.KM_PER_DEG)),
                   dlon_deg=float(48./(1000*planet.KM_PER_DEG*np.cos(np.radians(38.)))))
            edge=1.1*np.linspace(.998,1.002,w)
            edge=edge.astype(np.float32).astype(float)
            z,fr,lat,panels,measures,dy,pitch=build_surface(case,edge,f)
            both=np.vstack([edge,z]) if north else np.vstack([z,edge])
            delta=f['dlat_deg'];west=fr['lon_w']
            edge_lat=lat[0]+delta if north else lat[-1]-delta
            all_lat=np.r_[edge_lat,lat] if north else np.r_[lat,edge_lat]
            dx=fr['dlon_deg']*planet.KM_PER_DEG*1000*np.cos(np.radians(all_lat))
            accept=np.zeros_like(both,bool);accept[0 if north else -1]=True
            rec=raw_receivers(both,~accept,dy,dx)
            assert np.all(rec[~accept]>=0)
            dest=np.where(accept,np.arange(rec.size).reshape(rec.shape),rec).ravel()
            for _ in range(rec.size.bit_length()):dest=dest[dest]
            assert accept.ravel()[dest].all()
            assert np.allclose(np.diff(all_lat),-delta,rtol=0,atol=1.e-12)
            cases.append(dict(shore=case['shore'],shape=list(z.shape),measures=measures,range_m=[float(z.min()),float(z.max())]))
    write(out/'FIXTURES.json',dict(status='PASS',cases=cases))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.out)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
