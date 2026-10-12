"""Actual whole-component C29 lone-summit rule over the complete fjord district."""
import faulthandler
faulthandler.enable(all_threads=True)
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.interpolate import PchipInterpolator
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from build_carrand_contact_fjord_fields_v1 import constants
import carrand_fjord_sparse_v1 as sparse
import carrand_fjord_source_v1 as geometry
PROFILE=PKG/'profiles/carrand_fjord_lone_targets_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    doc=read(cfg['inputs']['support']);raw=read(cfg['inputs']['raw_stamps']);summary=raw['stamps']['lone']['components'];a=arrays(raw['stamps']['lone']['payload'])
    h,w=doc['native_shape'];idx=a['native_index'];lab=a['stamp_label'];yy,xx=np.divmod(idx,w);bits=sparse.packed(doc,'region')
    inside=((bits[yy,xx//8]>>(xx%8))&1).astype(bool);sel=np.flatnonzero(inside)
    gy,gx=geometry.metric_rows(paths['transform'],paths['erosion_metric'],[h,w]);g=read(cfg['inputs']['provinces']);c=constants(paths['source'])
    coord=sparse.coordinate_t(doc['axis'],gy,gx,idx[sel],w);weight=sparse.taper(doc,idx[sel],g['dy_km'],g['dx_km'])
    product=np.zeros(len(idx),np.float32);product[sel]=weight*PchipInterpolator([0.,1./3.,1.],c['FJ_PEAK'])(np.abs(coord)).astype(np.float32)
    tops=np.zeros(summary['n_components']+1,np.float32)
    for r in summary['records']:tops[r['label']]=r['reference_max']
    tree=ast.parse(paths['source'].read_text(encoding='utf-8'));main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    branch=next(n for n in main.body if isinstance(n,ast.If) and ast.unparse(n.test)=='a.fjord_regions')
    rule=next(n for n in branch.body if isinstance(n,ast.If) and isinstance(n.test,ast.Name) and n.test.id=='n_l')
    # product holds the original ww9 * Pv at every lone cell; other native classes
    # cannot enter this component reduction and are excluded without crop fitting.
    scope=dict(np=np,ndimage=ndi,n_l=summary['n_components'],lab_l=lab,lone_c=np.ones(len(idx),bool),reg9=inside.astype(np.uint8),ww9=product,
        Pv=np.ones(len(idx),np.float32),lone_top9=tops,lone_target=tops[lab].copy(),ceiling=tops[lab].copy(),raised=0)
    exec(compile(ast.Module([rule],[]),str(paths['source'])+'[whole-lone-fjord-summits]','exec'),scope)
    labels=np.arange(1,len(tops));minimum=ndi.minimum(scope['lone_target'],lab,labels).astype(np.float32);maximum=ndi.maximum(scope['lone_target'],lab,labels).astype(np.float32)
    local=ndi.maximum(product,lab,labels).astype(np.float32);contacts=np.bincount(lab[inside],minlength=len(tops))[1:].astype(np.int32)
    checks=dict(every_complete_component_uniform=np.array_equal(minimum,maximum),ceiling_and_lone_target_exact=np.array_equal(scope['ceiling'],scope['lone_target']),
        source_summits_never_lowered=bool((minimum>=tops[1:]).all()),all_noncontact_components_unchanged=np.array_equal(minimum[contacts==0],tops[1:][contacts==0]),
        actual_source_targets_match_component_maximum=np.array_equal(minimum,np.maximum(tops[1:],local)),all_252_components_retained=len(labels)==252)
    assert all(checks.values()),checks
    dest=report.parent/'CARRAND_FJORD_LONE_TARGETS_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,component_id=labels.astype(np.int32),reference_peak_m=tops[1:],maximum_local_fjord_peak_m=local,target_peak_m=minimum,region_contact_cells=contacts)
    changed=labels[minimum>tops[1:]];affected=int(np.isin(lab,changed).sum())
    out=report.parent/'CARRAND_FJORD_LONE_TARGETS_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,components=len(labels),raw_lone_cells=len(idx),region_contact_cells=len(sel),
        contact_components=labels[contacts>0].tolist(),changed_components=changed.tolist(),raised_over_one_metre_components=int(scope['raised']),changed_component_cells=affected,
        maximum_peak_increment_m=float(np.max(minimum-tops[1:])),payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        scope='Original fjord summit rule applied over every complete raw lone component. Apply each target to all of that component, including protected/outside-district cells as the source does. Later stamp-base rise and current datum carry remain.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    cfg=load_json(PROFILE);r=cfg['inputs']['provenance_dependencies'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    manifest=load_json(ROOT/r['path']);extra=[]
    for row in manifest['sources']:
        p=ROOT/row['path'];assert file_identity(p)['sha256']==row['sha256'];extra.append(p)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(extra)))
