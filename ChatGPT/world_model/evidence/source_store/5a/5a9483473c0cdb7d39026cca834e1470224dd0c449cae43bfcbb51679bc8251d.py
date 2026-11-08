"""Apply original v48 pass shaping on two buffers with whole-sheet operands."""
import sys
import numpy as np

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from build_carrand_final_growth_domain_v1 import original_pass_function

SHAPE=(7572,8192)
RICH=('cx','crest','q','gc','Hc','drop','w_app','spur','spur_floor','rim','rim_floor')


def overlap(box,other):
    q=[max(box[0],other[0]),min(box[1],other[1]),
       max(box[2],other[2]),min(box[3],other[3])]
    return q if q[0]<q[1] and q[2]<q[3] else None


def local(q,box):
    return np.s_[q[0]-box[0]:q[1]-box[0],q[2]-box[2]:q[3]-box[2]]


def noise_fields(cfg,ti,box):
    doc=load_json(bound(cfg['inputs'][f'tile{ti}_noise']))
    assert doc['passed'] and doc['native_bbox']==box
    rows={row['name']:row for row in doc['fields']}
    with np.load(bound(doc['payload']),allow_pickle=False) as d:
        assert d['native_bbox'].tolist()==box
        relp=np.zeros((box[1]-box[0],box[3]-box[2]),np.float32)
        for name,weight in (('start12',0.5),('start6',0.3),('start3',0.2)):
            raw=d[name].astype(np.float32)
            row=rows[name]
            relp+=weight*np.clip((raw-np.float32(row['driver_mean'])) /
                                  max(float(row['driver_std']),1e-9),-2.5,2.5)
        rim=d['rim6'].astype(np.float64)
        row=rows['rim6']
        rim=np.clip(0.5+0.25*(rim-row['driver_mean'])/
                    max(float(row['driver_std']),1e-9),0.0,1.0)
    return relp,rim


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    full=load_json(bound(cfg['inputs']['full_native_control']))
    rich=load_json(bound(cfg['inputs']['pass_rows_control']))
    donors=load_json(bound(cfg['inputs']['pass_donors_control']))
    inventory=load_json(bound(cfg['inputs']['branch_inventory']))
    assert all(doc['passed'] for doc in (full,rich,donors,inventory))
    fields={key:np.empty(SHAPE,dtype) for key,dtype in (
        ('cls',np.uint8),('protect',bool),('pcol',bool),('z_rec',np.float32),('zs',np.float32))}
    seen=np.zeros(SHAPE,bool)
    for batch in full['groups']:
        listing=load_json(bound(batch['producer_control']))
        for tile in listing['tiles']:
            y0,y1,x0,x1=tile['bbox'];part=np.s_[y0:y1,x0:x1]
            assert not seen[part].any()
            with np.load(bound(tile['payload']),allow_pickle=False) as d:
                fields['cls'][part]=d['legacy_cls']
                fields['protect'][part]=d['driver_protect']
                fields['pcol'][part]=d['pass_col']
                fields['z_rec'][part]=d['carrand_reference_m']
                fields['zs'][part]=d['z_start']
            seen[part]=True
    assert seen.all()
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as geometry
    nt=geometry.sheet_geom('lp',*SHAPE)
    text=bound(cfg['inputs']['driver_source']).read_text(encoding='utf-8')
    function=original_pass_function(text)
    rows=function(fields['cls'],fields['protect'],fields['pcol'],
                  fields['z_rec'],fields['zs'],nt,0,0)
    assert len(rows)==22
    g=function.__globals__
    saved_rows={row['id']:row for row in rich['selected_rows']}
    for row in rows:
        if row['id'] not in saved_rows:continue
        expected=saved_rows[row['id']]
        assert row['bbox']==expected['bbox']
        with np.load(bound(expected['payload']),allow_pickle=False) as d:
            for key in RICH:
                a,b=d[key],row[key]
                same=(np.array_equal(a,b,equal_nan=True) if np.issubdtype(a.dtype,np.inexact)
                      else np.array_equal(a,b))
                assert same,(row['id'],key)
    del fields,seen
    controls=[]
    with np.load(bound(donors['payload']),allow_pickle=False) as donated:
        for ti in (23,24):
            context=load_json(bound(cfg['inputs'][f'tile{ti}_context']))
            assert context['passed']
            box=context['native_bbox']
            prior=next(item for item in inventory['owners'] if item['tile_id']==ti)
            assert prior['counts']['pre_fix_on_fixed']==0
            relp,rimu=noise_fields(cfg,ti,box)
            with np.load(bound(context['payload']),allow_pickle=False) as d:
                cls=d['legacy_cls'];upl=d['upl_type']
                dom=(~d['driver_protect'] & (d['u_shape']>0) &
                     (np.isin(cls,(4,5,6,11))|d['lem_extra']))
                assert int(dom.sum())==prior['counts']['initial']
                zs=np.array(d['z_start'],np.float32)
                ceil=np.array(d['ceiling'],np.float64)
                u=np.array(d['u_shape'],np.float32)
                km=np.array(d['k_mult'],np.float32)
                dmf=np.array(d['d_mult'],np.float32)
                accf=np.array(d['acc_crit_km2'],np.float32)
                fam=np.array(d['family'])
                prot=np.array(d['driver_protect'])
                outl=np.array(d['driver_outlets'])
                assert np.array_equal(prot,d['protect']|d['saral_design_fixed'])
                ps_rel=np.zeros_like(dom);ps_crest=np.zeros_like(dom)
                ps_spur=np.zeros_like(dom);ps_wapp=np.ones(dom.shape,np.float64)
                target=donated[f'tile{ti}_native_index']
                assert target.size==context['counts']['buffered_pass_released']
                touched=[]
                for row in rows:
                    if row['skip']:continue
                    q=overlap(box,row['bbox'])
                    if q is None:continue
                    touched.append(int(row['id']))
                    dst=local(q,box);src=local(q,row['bbox'])
                    cx=row['cx'][src];cr=row['crest'][src]
                    rl=cx & ~cr
                    Hc=row['Hc'][src];drop=row['drop'][src]
                    shape=g['_smooth01'](row['q'][src])
                    z0=Hc-drop*shape
                    z0=z0+np.minimum(g['PASS_START_AMP_M'],g['PASS_START_FRAC']*drop)*\
                        g['_smooth01'](row['q'][src]/g['PASS_TAPER_Q'])*relp[dst]
                    z0=np.minimum(z0,Hc-g['PASS_GRADE_MIN']*row['gc'][src]*1000.0)
                    zsb=zs[dst];zsb[rl]=z0[rl].astype(np.float32)
                    zsb[cr]=Hc[cr].astype(np.float32)
                    ceb=ceil[dst];ceb[cx]=(Hc+row['tol'])[cx]
                    pb=prot[dst];pb[rl]=False;pb[cr]=True
                    ob=outl[dst];ob[cx]=False
                    ub=u[dst];ub[rl]=g['PASS_U']
                    yy,xx=np.nonzero(rl)
                    native=((yy+q[0])*SHAPE[1]+xx+q[2]).astype(target.dtype)
                    ix=np.searchsorted(target,native)
                    assert np.all(ix<len(target)) and np.array_equal(target[ix],native)
                    for key,array in (('k_mult',km),('d_mult',dmf),
                                      ('acc_crit_km2',accf),('family',fam)):
                        ab=array[dst];ab[rl]=donated[f'tile{ti}_donor_{key}'][ix]
                    kb=km[dst];kb[rl]=kb[rl]*g['PASS_APP_K']
                    ps_rel[dst]|=rl;ps_crest[dst]|=cr
                    wb=ps_wapp[dst];np.minimum(wb,row['w_app'][src],out=wb)
                    expected=saved_rows[row['id']]
                    with np.load(bound(expected['payload']),allow_pickle=False) as old:
                        sp=old['applied_spur'][src]
                        rm=old['applied_rim'][src]
                    assert np.array_equal(sp,row['spur'][src] & dom[dst] &
                                          ~ps_spur[dst] & ~ps_rel[dst])
                    sv=row['spur_floor'][src]
                    zsb[sp]=sv[sp].astype(np.float32);ceb[sp]=sv[sp];pb[sp]=True
                    ps_spur[dst]|=sp
                    should=row['rim'][src] & dom[dst] & ~ps_spur[dst] &\
                        ~ps_rel[dst] & ~ps_crest[dst] & (upl[dst]==0)
                    assert np.array_equal(rm,should)
                    rv=row['rim_floor'][src]+g['PASS_RIM_UND_M']*rimu[dst]
                    zsb[rm]=rv[rm].astype(np.float32);ceb[rm]=rv[rm];pb[rm]=True
                    ps_spur[dst]|=rm
                dom=(dom|ps_rel)&~ps_crest&~ps_spur
                mz=dom & (cls==11) & ~ps_rel & (ps_wapp<0.999) & (upl==0)
                u[mz]=(u[mz]*np.maximum(ps_wapp[mz],1e-3)).astype(np.float32)
                assert np.array_equal(dom,d['final_domain'])
                for key,actual in (('pass_released',ps_rel),('pass_crest',ps_crest),
                                   ('pass_held_spur_rim',ps_spur)):
                    assert np.array_equal(actual,d[key]),(ti,key)
                expected_ids=[16,20] if ti==23 else [19,20,21,22]
                assert touched==expected_ids
                payload=report.parent/f'CARRAND_GENERAL_OWNER_{ti:04d}_POSTPASS_v1.npz'
                with payload.open('xb') as stream:
                    np.savez_compressed(stream,native_bbox=np.asarray(box,np.int32),
                                        z_start=zs,ceiling=ceil,u_shape=u,k_mult=km,
                                        d_mult=dmf,acc_crit_km2=accf,family=fam,
                                        driver_protect=prot,driver_outlets=outl,
                                        domain=dom,ps_rel=ps_rel,ps_crest=ps_crest,
                                        ps_spur=ps_spur,ps_wapp=ps_wapp,ps_uzone=mz)
                controls.append(dict(tile_id=ti,native_bbox=box,pass_ids=touched,
                                     released=int(ps_rel.sum()),crest=int(ps_crest.sum()),
                                     held_spur_rim=int(ps_spur.sum()),
                                     approach_u_zone=int(mz.sum()),
                                     payload=dict(path=payload.relative_to(ROOT).as_posix(),
                                                  **file_identity(payload))))
    control=report.parent/'CARRAND_LARGE_OWNER_POSTPASS_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],owners=controls,
                                original_global_pass_geometry_reexecuted=True,
                                original_pass_height_equations_applied=True,
                                verified_global_donors_used=True,
                                original_final_domain_reproduced=True,
                                independent_height_check_pending=True,
                                transient_and_family_pre_growth_complete=False,
                                raw_growth_complete=False,
                                scope='Original pass saddle state for two original driver buffers; no later transient/family pre-growth or erosion.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
