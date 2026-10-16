"""Read certified additional contexts, retaining actual saddle fields and owners."""
import numpy as np
from carrand_bounded_job_v1 import load_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_small_preparation_context_v1 import CASTS

PASS_KEYS=('ps_rel','ps_crest','ps_spur','ps_wapp','ps_uzone')
MAPPING=dict(z_start='zs',ceiling='ceil',u_shape='u',k_mult='km',d_mult='dmf',acc_crit_km2='accf',
             family='fam',driver_protect='prot',driver_outlets='outl',post_saddle_domain='dom')

def registration(cfg):
    closed=load_json(bound(cfg['inputs']['closed_contexts']))
    assert closed['passed'] and closed['preparation_inputs_complete']
    row=next(r for r in closed['regions'] if r['initial_region']==cfg['initial_region'])
    assert row['preparation_inputs_complete'] and row['spatial_context_complete'] and all(row['spatial_checks'].values())
    assert row['noises']==cfg['noises'] and row['context']==cfg['inputs']['regional_source']
    proof=load_json(bound(row['context']));assert proof['passed'] and all(proof['checks'].values())
    assert proof['payload']==row['payload'] and proof['geometry']==row['geometry']
    assert proof['native_bbox']==row['native_bbox'] and proof['core_bbox']==row['core_bbox']
    return row,proof

def context(cfg):
    row,proof=registration(cfg);b=row['native_bbox'];cb=row['core_bbox']
    assert b[0]<=cb[0]<cb[1]<=b[1] and b[2]<=cb[2]<cb[3]<=b[3]
    plan=load_json(bound(cfg['inputs']['plan']));assert plan['native_bbox']==cb and plan['initial_region']==row['initial_region']
    with np.load(bound(row['payload']),allow_pickle=False) as p:
        assert p['native_bbox'].tolist()==b
        fields={k:p[k] for k in p.files if k!='native_bbox'}
    shape=(b[1]-b[0],b[3]-b[2]);assert all(v.shape==shape for v in fields.values())
    assert int(fields['saved_own'].sum())==row['owned_cells']==plan['owned_cells']
    core=(slice(cb[0]-b[0],cb[1]-b[0]),slice(cb[2]-b[2],cb[3]-b[2]))
    assert int(fields['saved_own'][core].sum())==row['owned_cells']
    return fields,b,core,[row['context'],row['payload'],row['geometry']]

def operands(cfg):
    f,b,core,records=context(cfg);row,proof=registration(cfg);h,w=f['cls'].shape
    prot=f['driver_protect']|f['fixed'];dom=f['post_saddle_domain'].copy();um=dom&(f['upl_type']>0)
    core_mask=np.zeros((h,w),bool);core_mask[core]=True
    expected=((~f['driver_protect']&(f['u_shape']>0)&(np.isin(f['cls'],(4,5,6,11))|f['lem_extra']))|f['ps_rel'])&~f['ps_crest']&~f['ps_spur']
    checks=dict(complete_context_manifest_passed=True,same_original_context_binding=True,same_complete_noise_operands=True,
        post_saddle_domain_retained=np.array_equal(dom,expected) and not (dom&prot).any() and bool(dom[f['ps_rel']].all()),
        actual_local_transient_upland_present=bool(um.any()),all_measured_spatial_dependencies_closed=all(row['spatial_checks'].values()),
        original_saved_saddle_dtypes=all(f[k].dtype==np.bool_ for k in PASS_KEYS if k!='ps_wapp') and f['ps_wapp'].dtype==np.float64)
    with np.load(bound(row['geometry']),allow_pickle=False) as g:
        assert g['native_bbox'].tolist()==b
        checks['same_upland_mask_as_geometry_proof']=np.array_equal(um,np.unpackbits(g['packed_um'],axis=1,count=w,bitorder='little').astype(bool))
        up=(g['upland_row']-b[0],g['upland_col']-b[2]);density=g['stamp_density']
        wi=(g['water_row']-b[0],g['water_col']-b[2])
    if row['water_completion'] is not None:
        water=row['water_completion'];candidate=load_json(bound(water['candidate']));verified=load_json(bound(water['control']))
        assert candidate['passed'] and verified['passed'] and all(candidate['checks'].values()) and all(verified['checks'].values())
        assert verified['candidate']==water['candidate'] and candidate['payload']==water['payload'] and candidate['native_bbox']==b
        with np.load(bound(water['payload']),allow_pickle=False) as g:
            assert g['native_bbox'].tolist()==b
            wi=(g['water_row']-b[0],g['water_col']-b[2])
        checks['expanded_water_donors_independently_bound']=True
    assert all(a.shape==(h,w) for a in (*up,*wi,density))
    assert all(checks.values()),checks
    return f,b,core,checks,dom,um,core_mask,wi,up,density

def independently_verify_source_context(cfg,full):
    """Reconstruct saved post-saddle fields from raw arrays and original saddle output."""
    row,proof=registration(cfg);b=row['native_bbox']
    previous=load_json(bound(cfg['inputs']['candidate']))
    original=next(r for r in previous['regions'] if r['initial_region']==cfg['initial_region'])
    raw_ref=proof['raw_payload'] if 'raw_payload' in proof else original['raw_payload']
    with np.load(bound(raw_ref),allow_pickle=False) as p:raw={k:p[k] for k in p.files if k!='native_bbox'}
    checks={};saddle={};contacts=bool(original['held_passes'])
    if contacts:
        applied=load_json(bound(cfg['inputs']['saddle_application']));verified=load_json(bound(cfg['inputs']['saddle_verified']))
        assert applied['passed'] and verified['passed'] and verified['saddle_application_verified']
        assert verified['inputs']['saddle_application']==cfg['inputs']['saddle_application']
        pb=applied['native_bbox'];assert pb[0]<=b[0]<b[1]<=pb[1] and pb[2]<=b[2]<b[3]<=pb[3]
        sl=(slice(b[0]-pb[0],b[1]-pb[0]),slice(b[2]-pb[2],b[3]-pb[2]))
        with np.load(bound(applied['payload']),allow_pickle=False) as p:
            saddle={k:p[k][sl].copy() for k in (*MAPPING.values(),*PASS_KEYS)}
    for key,value in raw.items():
        expected=saddle[MAPPING[key]] if contacts and key in MAPPING else value.astype(CASTS[key]) if key in CASTS else value
        checks['independent_context_'+key]=full[key].dtype==expected.dtype and np.array_equal(full[key],expected,equal_nan=True)
    for key in PASS_KEYS:
        expected=saddle[key] if contacts else np.ones(full[key].shape,np.float64) if key=='ps_wapp' else np.zeros(full[key].shape,bool)
        checks['independent_context_'+key]=full[key].dtype==expected.dtype and np.array_equal(full[key],expected)
    return checks
