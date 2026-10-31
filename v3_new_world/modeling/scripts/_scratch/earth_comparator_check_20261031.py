"""REUSE CHECK: exercises the installed comparator, runner and owner line.

Read-only real Earth/native-array comparison, checkpoint/restart and adverse
input checks; no synthetic bank is certified as scientific reference evidence.
Extends the prior lifecycle check with actual CLI and file-byte operations.
All project specifics enter via the --config file. No terrain shaping.
"""
from pathlib import Path
import argparse
import ast
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time

import numpy as np


def write_new(path, obj):
    with path.open('x',encoding='utf-8') as f:
        json.dump(obj,f,indent=2,ensure_ascii=False)


def expect_hold(function, label, checks):
    try:
        function()
    except (ValueError, FileNotFoundError, KeyError) as exc:
        checks.append({'case':label,'held':True,'reason':str(exc)})
    else:
        raise AssertionError('expected hold: '+label)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--config',required=True)
    cfg_path=Path(ap.parse_args().config);cfg=json.loads(cfg_path.read_text())
    started=time.perf_counter();out=Path(cfg['out']);work=Path(cfg['work'])
    if out.exists():raise ValueError('fresh qualification output required')
    if work.exists() and {p.name for p in work.iterdir()}-{'launch.log'}:
        raise ValueError('qualification work may contain only its owner launch log')
    work.mkdir(exist_ok=True);out.mkdir()
    # Keep compiler temporary filenames below Windows' inherited path-length limit.
    os.environ['NUMBA_CACHE_DIR']=str(work/'nc')
    import cearoi_f5_metrics_v1 as OLD
    MET=importlib.import_module(cfg.get('metric_module','cearoi_f5_metrics_v2'))
    ANCHOR=importlib.import_module(cfg.get('anchor_module','c1_dem_anchors_v2'))
    COMPLETE=importlib.import_module(cfg.get('completion_module','s13_complete_v7'))
    import cearoi_provenance_v1 as PV
    checks=[]
    scripts=Path(__file__).resolve().parents[1]
    spec=importlib.util.spec_from_file_location('patch',scripts/'_s12_patchers'/cfg.get('patcher','make_earth_comparator_v2.py'))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    for name,data in module.render().items():
        assert (scripts/name).read_bytes()==data
    checks.append({'case':'frozen-parent deterministic regeneration','passed':True})
    # Unchanged scalar F5 branch must reproduce its parent exactly.
    y,x=np.mgrid[:96,:96];z=50+.3*x+.1*y+np.sin(x/3)*2
    mask=np.ones(z.shape,bool)
    assert OLD.band_rms(z,.5,[(3,6),(6,15)],mask)==MET.band_rms(z,.5,[(3,6),(6,15)],mask)
    assert OLD.ridge_continuity(z,mask)==MET.ridge_continuity(z,mask)
    checks.append({'case':'existing F5 null arithmetic exact','passed':True})
    # Physical plane derivative, anisotropic axes and diagonal edge lengths.
    y,x=np.mgrid[:120,:160];dy,dx=.5,.25
    z=100+.012*(x*dx*1000)+.004*(y*dy*1000)
    metric=MET.physical_diagnostics(z,(dy,dx),15)
    expected=float(np.degrees(np.arctan(np.hypot(.012,.004))))
    assert np.allclose(metric['slope_deg_p10_p50_p90'],expected,rtol=0,atol=1e-10)
    swapped=MET.physical_diagnostics(z.T,(dx,dy),15)
    for key in ('slope_deg_p10_p50_p90','local_relief_10km_m_p10_p50_p90'):
        assert np.allclose(metric[key],swapped[key],rtol=1e-12,atol=1e-10)
    for key in metric['raw_network_by_geometric_area_km2']:
        assert np.isclose(metric['raw_network_by_geometric_area_km2'][key]['edge_length_km'],
                          swapped['raw_network_by_geometric_area_km2'][key]['edge_length_km'])
    checks.append({'case':'analytic physical plane and swapped anisotropic axes','passed':True})

    manifest_path=Path(cfg['discovery_manifest']);manifest=json.loads(manifest_path.read_text())
    zip_path=manifest_path.with_name('earth_reference_raw.zip');zip_sha=PV.sha256(zip_path)
    refs=[{'id':r['id'],'format':'copernicus_point_tiff_zip','path':str(zip_path.resolve()),
           'sha256':zip_sha,'member':r['id']+'.tif','member_sha256':r['sha256'],
           'centre_wgs84':[r['south']+.5,r['west']+.5],
           'candidate_subclasses':r['candidate_subclasses'],'source_url':r['url'],
           'vertical_datum':'EGM2008 per Copernicus product; not independently tied to local surveys'}
          for r in manifest['examples']]
    model={}
    for phase in ('before','after'):
        row=dict(cfg['terrain'][phase]);row['sha256']=PV.sha256(Path(row['path']));model[phase]=row
    task={'schema':'earth-saved-comparison-v2','scope':'discovery-readback-only','references':refs,
          'terrain':model,'spacing_km':2.5,'support_km':50.,'collar_km':15.,'render':True}
    task_path=out/'matched_sources.contract.json';write_new(task_path,task)
    runner=scripts/cfg.get('runner','c1_s12_medium_chain_v45.py');cycle=out/'comparison'
    command=[sys.executable,'-B',str(runner),'--compare-saved',str(task_path),'--out',str(cycle)]
    with (work/'workflow.log').open('x',encoding='utf-8',buffering=1) as log:
        subprocess.run(command+['--stop-after-before'],cwd=scripts,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=180)
        assert (cycle/'PENDING_COMPARISON.json').is_file()
        assert not (cycle/'after.json').exists() and not (cycle/'COMPLETE.json').exists()
        before_hash=PV.sha256(cycle/'before.json')
        subprocess.run(command,cwd=scripts,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=180)
        assert PV.sha256(cycle/'before.json')==before_hash
        assert (cycle/'COMPARISON_READBACK.json').is_file() and not (cycle/'COMPLETE.json').exists()
        checks.append({'case':'real CLI pending before after -> resumed saved comparison; no terrain COMPLETE','passed':True})
        final_hash=PV.sha256(cycle/'COMPARISON_READBACK.json')
        subprocess.run(command,cwd=scripts,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=30)
        assert PV.sha256(cycle/'COMPARISON_READBACK.json')==final_hash
        checks.append({'case':'idempotent readback of exact completed comparisons','passed':True})
        denied=subprocess.run([sys.executable,'-B',str(runner),'--downstream-review','absent.json'],
                              cwd=scripts,capture_output=True,text=True,timeout=20)
        assert denied.returncode and 'EARTH_WORKFLOW_HOLD' in denied.stderr
        checks.append({'case':'legacy scientific launch still refused before compute','passed':True})

    before=COMPLETE.validate_comparison_readback(cycle/'before.json',task_path,'before')
    after=COMPLETE.validate_comparison_readback(cycle/'after.json',task_path,'after')
    assert all(r['geometry']['spacing_km']==[2.5,2.5] for r in before['records']+after['records'])
    # Fine source resolution is measured from Earth itself, never a model upsample.
    fine=dict(task,spacing_km=.25,terrain={'before':None,'after':None},render=False)
    fine_path=out/'fine_sources.contract.json';write_new(fine_path,fine)
    fine_report=out/'fine_sources.json'
    subprocess.run([sys.executable,'-B',str(Path(ANCHOR.__file__)),
                    '--comparison-task',str(fine_path),'--phase','before','--report',str(fine_report)],
                   cwd=scripts,check=True,timeout=180)
    fine_data=COMPLETE.validate_comparison_readback(fine_report,fine_path,'before')
    expect_hold(lambda:ANCHOR.source_grid(model['before'],50,.25,{}),'coarse model cannot masquerade as 250 m evidence',checks)
    if cfg.get('excluded_centre_yx'):
        wrong=dict(model['before'],centre_yx=cfg['excluded_centre_yx'])
        expect_hold(lambda:ANCHOR.source_grid(wrong,50,2.5,{}),'protected rift floor cannot masquerade as editable plain',checks)
        assert before['records'][-1]['geometry']['class_inventory']['eligible_core_cells']==64
        assert before['records'][-1]['metrics']['raw_network_by_geometric_area_km2']['1.0']['resolved'] is False
        assert before['records'][-1]['metrics']['laplacian_1km_m_per_km2_p10_p50_p90'] is None
        checks.append({'case':'subcell drainage and curvature marked unresolved','passed':True})
    invalid=dict(refs[0],member_sha256='0'*64)
    expect_hold(lambda:ANCHOR.source_grid(invalid,50,2.5,{}),'wrong retained ZIP member digest',checks)
    invalid=dict(refs[0],centre_wgs84=[89.,0.])
    expect_hold(lambda:ANCHOR.source_grid(invalid,50,2.5,{}),'out-of-footprint Earth sample',checks)
    invalid_task=dict(task,scope='shaping-qualified')
    invalid_path=out/'unqualified_shaping.contract.json';write_new(invalid_path,invalid_task)
    expect_hold(lambda:COMPLETE.execute_saved_comparisons(invalid_path,out/'never_created'),
                'relabelling discovery does not qualify a shaping bank',checks)
    assert not (out/'never_created').exists()
    # Retain deliberately corrupt evidence as a failed fixture; never mutate originals.
    stale=json.loads((cycle/'after.json').read_text());stale['records']=stale['records'][:-1]
    stale_path=out/'omitted_terrain.fixture.json';write_new(stale_path,stale)
    expect_hold(lambda:COMPLETE.validate_comparison_readback(stale_path,task_path,'after'),
                'omitted terrain refused on saved readback',checks)
    differences={}
    for row in fine_data['records']:
        coarse=next(r for r in before['records'] if r['id']==row['id'])
        differences[row['id']]={'slope_p90_250m':row['metrics']['slope_deg_p10_p50_p90'][2],
            'slope_p90_2500m':coarse['metrics']['slope_deg_p10_p50_p90'][2],
            'raw_network_40km2_250m':row['metrics']['raw_network_by_geometric_area_km2']['40.0'],
            'raw_network_40km2_2500m':coarse['metrics']['raw_network_by_geometric_area_km2']['40.0']}
    report={'status':'READ_ONLY_COMPARATOR_QUALIFIED_NOT_TERRAIN_READY','checks':checks,
            'seconds':time.perf_counter()-started,'config_sha256':PV.sha256(cfg_path),
            'physical_support_km':50,'fine_and_coarse_earth_measurements':differences,
            'model_before':before['records'][-1],'model_after':after['records'][-1],
            'code_sha256':{name:hashlib.sha256(data).hexdigest() for name,data in module.render().items()},
            'remaining':['qualified banks and scientific imagery','semantic footprint/taxonomy',
                         'producer -> comparator -> terrain COMPLETE integration',
                         'legacy/direct tracker admission','Earth-seeded 250 m terrain and full-domain hydrology']}
    write_new(out/'QUALIFICATION.json',report)
    print(json.dumps({'checks':len(checks),'seconds':report['seconds'],'out':str(out)}),flush=True)


if __name__=='__main__':main()
