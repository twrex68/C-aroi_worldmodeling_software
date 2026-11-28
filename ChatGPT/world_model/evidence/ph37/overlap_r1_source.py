"""Separate the one inherited dry receiver from the newly emitted ordinary terrain."""

import csv
from collections import defaultdict
import os
from pathlib import Path
import tempfile

import numpy as np

from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE=Path(__file__).resolve().parent
CATALOG='restart/whole-LP/catalog-c83b7fb8984c/BUILD.json'


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    chart=load_json(HERE/'export_r4/out/PUBLISHED.json'); independent=load_json(HERE/'partialview_r1/out/CHECK.json')
    assert chart['ordinary_only_partial'] and independent['ordinary_only_partial']
    new=store/chart['restart'];assert file_identity(new)==chart['restart_identity']
    old=chart['downstream'];read=store/old['inherited_restart']
    prior_charts=store/old['current_release']['manifest'];assert file_identity(prior_charts)['sha256']==old['current_release']['sha256']
    ht=load_json(HERE.parent/'ht35/export_r1/out/PUBLISHED.json');assert file_identity(read)==ht['restart_identity']
    with np.load(new) as f:
        p=f['coords'];z=f['height']; nz=f['chart']; box=f['bbox']; subdivision=f['subdivision']
        end=int(f['terminal_index']);tr,tc=map(int,f['terminal_rc'])
    declared.require_inside('lp',box.tolist(),root=root)
    with np.load(read) as f:
        q=f['coords'];original=f['height'];original_chart=np.asarray([float(f[k]) for k in ('lat','lon','dy','dx')]);
        prior_subdivision=f['subdivision']; prior_water_index=int(f['terminal_index']);prior_wet=f['terminal_wet'];prior_valid=f['terminal_valid']
    np.testing.assert_array_equal(nz,original_chart);np.testing.assert_array_equal(subdivision,prior_subdivision)
    h,w=map(int,subdivision)
    old_index={tuple(loc):k for k,loc in enumerate(q)}
    shared=[(i,old_index[tuple(loc)]) for i,loc in enumerate(p) if tuple(loc) in old_index]
    assert len(shared)==1 and shared[0][0]==end and np.isfinite(z[end]).sum()==1
    j=shared[0][1];assert j!=prior_water_index or (prior_valid[tr,tc] and not prior_wet[tr,tc])
    assert old['native_yx']==p[end].tolist() and old['fine_rc']==[tr,tc]
    assert original[j,tr,tc]==z[end,tr,tc]==old['terminal_ground_m']
    emitted=np.arange(len(p))!=end
    assert np.isfinite(z[emitted]).all() and int(emitted.sum()*h*w)==chart['dry_samples']==independent['verified_dry_samples']
    counts=defaultdict(int);areas=defaultdict(float)
    lat,_,dy,dx=nz; radius_km=10512.070
    for py,px in p[emitted]:
        report=f'{py//96}/{px//96}'; y_top=lat-(py-.5)*h*dy-np.arange(h)*dy
        area=radius_km**2*np.radians(dx)*np.sum(np.sin(np.radians(y_top))-np.sin(np.radians(y_top-dy)))
        counts[report]+=h*w;areas[report]+=float(area*w)
    assert set(counts)==set(chart['physical_blocks'])
    for key in counts:
        assert counts[key]==chart['physical_blocks'][key]['samples']
        assert abs(areas[key]-chart['physical_blocks'][key]['area_km2'])<1.e-6
    prior=load_json(store/CATALOG)
    occupied={}
    with (store/prior['land_coverage_table']).open(encoding='utf8',newline='') as handle:
        for row in csv.DictReader(handle):
            n=int(row['distinct_50m_dry_samples']);k=row['block']
            if k in counts and n:
                assert n==ht['physical_blocks'][k]['samples']
                occupied[k]=n
    proof=dict(status='PASS',partial_only=True,new_distinct_dry_samples=sum(counts.values()),new_area_km2=sum(areas.values()),
               reused_dry_samples_in_restart=1,reused_dry_samples_in_gis=0,new_physical_overlap_samples=0,
               exact_inherited_receiver=dict(native_yx=p[end].tolist(),fine_rc=[tr,tc],height_m=float(z[end,tr,tc])),
               identical_geographic_spacing=True,prior_catalog=file_identity(store/CATALOG),prior_receiver_release=ht['release'],
               partial_restart_identity=file_identity(new),partial_chart_release=chart['release'],shared_reporting_blocks=occupied,
               physical_blocks={k:dict(samples=n,area_km2=areas[k]) for k,n in counts.items()},registry=declared.record()['registry_sha256'])
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp=Path(folder); raw=tmp/'OVERLAP.json';write(raw,proof); ident=file_identity(raw)
        path=f'restart/hill-country/19-58-and-19-59-ordinary-{ident["sha256"][:12]}/census-overlap.json'
        release=publish(store,'lp-d111-ordinary-hills-census-'+ident['sha256'][:12],{path:(raw,ident)},proof,policy,tmp)
        assert file_identity(store/path)==ident
    write(args.out/'OVERLAP.json',dict(**proof,retained_path=path,retained_identity=ident,release=release))
    checked=HERE/'partialview_r1/out/CHECK.json'
    write(args.out/'INTEGRABLE.json',dict(status='PASS',registry=proof['registry'],terrain=chart['terrain'],
          dry_samples=proof['new_distinct_dry_samples'],dry_area_km2=proof['new_area_km2'],
          physical_blocks=proof['physical_blocks'],release=chart['release'],
          prior_catalog=dict(file=CATALOG,**proof['prior_catalog']),zero_fine_overlap_with_prior=True,
          reused_dry_samples_in_restart=1,reused_dry_samples_in_gis=0,
          shared_reporting_blocks=occupied,overlap_proof=dict(release=release,path=path,identity=ident),
          source_CHECK=dict(file='partialview_r1/out/CHECK.json',**file_identity(checked)),
          scope='Complete D-111 signed hills and ordinary approach as a distinct partial release.'))


if __name__=='__main__':dispatch(main)
