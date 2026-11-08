"""Execute unchanged original whole-sheet pass block and compare both crops."""
import sys
import textwrap
from types import SimpleNamespace

import numpy as np
from scipy import ndimage

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from build_carrand_final_growth_domain_v1 import original_pass_function

SHAPE=(7572,8192)
SOURCES=(('u','u_shape',np.float32),('km','k_mult',np.float32),
         ('dmf','d_mult',np.float32),('accf','acc_crit_km2',np.float32),
         ('fam','family',np.uint8),('zs','z_start',np.float32),
         ('ceil','ceiling',np.float64),('prot','driver_protect',bool),
         ('outl','driver_outlets',bool),('cls','legacy_cls',np.uint8),
         ('upl','upl_type',np.uint8),('pcol','pass_col',bool),
         ('z_rec','carrand_reference_m',np.float32),('extra','lem_extra',bool))
COMPARE=(('zs','z_start'),('ceil','ceiling'),('u','u_shape'),
         ('km','k_mult'),('dmf','d_mult'),('accf','acc_crit_km2'),
         ('fam','family'),('prot','driver_protect'),('outl','driver_outlets'),
         ('dom','domain'),('ps_rel','ps_rel'),('ps_crest','ps_crest'),
         ('ps_spur','ps_spur'),('ps_wapp','ps_wapp'),('ps_uzone','ps_uzone'))


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    full=load_json(bound(cfg['inputs']['full_native_control']))
    produced=load_json(bound(cfg['inputs']['postpass_control']))
    assert full['passed'] and produced['passed']
    fields={name:np.empty(SHAPE,dtype) for name,_,dtype in SOURCES}
    seen=np.zeros(SHAPE,bool)
    for batch in full['groups']:
        listing=load_json(bound(batch['producer_control']))
        for tile in listing['tiles']:
            y0,y1,x0,x1=tile['bbox'];sl=np.s_[y0:y1,x0:x1]
            assert not seen[sl].any()
            with np.load(bound(tile['payload']),allow_pickle=False) as d:
                assert d['native_bbox'].tolist()==tile['bbox']
                for name,key,_ in SOURCES:
                    fields[name][sl]=d[key]
            seen[sl]=True
    assert seen.all()
    del seen
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_noise_v1 as NZ
    import cearoi_s12_sheet_geom_v2 as SGEO
    source_text=bound(cfg['inputs']['driver_source']).read_text(encoding='utf-8')
    first=source_text.index('    dom = ~prot & (u > 0) &')
    last=source_text.index('    fam_over = []',first)
    block=textwrap.dedent(source_text[first:last])
    original=original_pass_function(source_text)
    nt=SGEO.sheet_geom('lp',*SHAPE)
    env=dict(original.__globals__)
    env.update(fields)
    env.update(np=np,ndimage=ndimage,NZ=NZ,nt=nt,slug='lp',
               H=SHAPE[0],W=SHAPE[1],Hf=SHAPE[0],Wf=SHAPE[1],
               sw=(slice(None),slice(None)),y0w=0,x0w=0,
               step=float(np.mean(nt.mean_step_km())),
               a=SimpleNamespace(pass_saddles=True),pass_geometry=original)
    exec(compile(block,'<unchanged original v48 pass block>','exec'),env)
    assert len(env['ps_all'])==22
    results=[]
    for item in produced['owners']:
        ti=item['tile_id'];box=item['native_bbox']
        sl=np.s_[box[0]:box[1],box[2]:box[3]]
        with np.load(bound(item['payload']),allow_pickle=False) as d:
            assert d['native_bbox'].tolist()==box
            for original_name,saved_name in COMPARE:
                actual=env[original_name][sl]
                retained=d[saved_name]
                assert actual.dtype==retained.dtype,(ti,saved_name,'dtype',actual.dtype,retained.dtype)
                same=(np.array_equal(actual,retained,equal_nan=True)
                      if np.issubdtype(actual.dtype,np.inexact)
                      else np.array_equal(actual,retained))
                assert same,(ti,saved_name)
        results.append(dict(tile_id=ti,native_bbox=box,
                            arrays_checked=[name for _,name in COMPARE],
                            every_cell_original_block_exact=True))
    control=report.parent/'CARRAND_LARGE_OWNER_POSTPASS_VERIFIED_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],owners=results,
                                unchanged_original_whole_sheet_block_executed=True,
                                all_saved_tile_arrays_exact=True,
                                transient_and_family_pre_growth_complete=False,
                                raw_growth_complete=False))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
