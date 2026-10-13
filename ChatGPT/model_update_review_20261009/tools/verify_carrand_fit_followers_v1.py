"""Independently recover every follower and compare crop/full-grid operators."""
import ast
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from verify_carrand_fit_fields_v3 import source_samples


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    candidate=load_json(bound(cfg['inputs']['candidate']));assert candidate['passed']
    membership=load_json(bound(cfg['inputs']['membership']))
    with np.load(bound(candidate['payload']),allow_pickle=False) as f: saved={k:f[k] for k in f.files}
    with np.load(bound(membership['payload']),allow_pickle=False) as f: core_ids=f['native_index']
    ids=saved['native_index'];h,w=candidate['native_shape'];rows=[];total=0;field_checks=0
    own_u=np.zeros((h,w),bool);own_u.ravel()[core_ids]=True
    r=candidate['kernel_radius_pixels'];sg=candidate['sigma_pixels']
    setup=candidate['setup']
    assert setup['hill_headroom']==dict(margin=150.,href=1000.,excl=10.,sloc=30.)
    assert setup['fit_texture_preserve']==dict(env=10.,types=[1,2]) and setup['ftp_guard']
    assert setup['fjord_detail'] is None and setup['small_cell_case'] is None
    for row in membership['regions']:
        region=row['initial_region'];prep=load_json(bound(row['preparation']));box=prep['native_bbox']
        select=np.flatnonzero(saved['initial_growth_region']==region)
        with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:
            owned=f['owned'];oy,ox=np.nonzero(owned);all_ids=(oy+box[0])*w+ox+box[2]
            src=source_samples(load_json(bound(row['source'])),all_ids,('upl_type','cls'))
            lm=f['upl_tr'][oy,ox] & (src['upl_type']==0)
            expected_ids=all_ids[lm];y,x=oy[lm],ox[lm]
            assert np.array_equal(ids[select],expected_ids)
            expected=dict(source_class=src['cls'][lm],plateau_hill=f['phc_hills'][y,x] if 'phc_hills' in f.files else np.zeros(len(y),bool),
                plateau_background_m=f['phc_bgp'][y,x] if 'phc_bgp' in f.files else np.full(len(y),np.nan,np.float64),
                fit_reference_m=f['zs_fit'][y,x])
        with np.load(bound(prep['payloads']['primary']),allow_pickle=False) as f:
            expected.update(prepared_start_m=f['zs'][y,x],prepared_ceiling_m=f['ceil'][y,x])
        for key,values in expected.items():
            assert np.array_equal(saved[key][select],values,equal_nan=True),(region,key)
            assert np.can_cast(values.dtype,saved[key].dtype,casting='safe')
            assert np.array_equal(saved[key][select].astype(values.dtype),values,equal_nan=True)
            field_checks+=1
        total+=len(select)
        if not len(select):rows.append(dict(region=region,cells=0,exact_membership_and_fields=True));continue
        yy,xx=expected_ids//w,expected_ids%w
        crop=[max(0,int(yy.min())-r),min(h,int(yy.max())+r+1),max(0,int(xx.min())-r),min(w,int(xx.max())+r+1)]
        sl=(slice(crop[0],crop[1]),slice(crop[2],crop[3]));mask=own_u[sl]
        ly,lx=yy-crop[0],xx-crop[2]
        den=ndimage.gaussian_filter(mask.astype(np.float32),sg)
        assert np.array_equal(saved['denominator'][select],den[ly,lx]),region
        cy,cx=np.nonzero(mask);native=(cy+crop[0])*w+cx+crop[2]
        for k in (1,2):
            probe=np.zeros(mask.shape,np.float32)
            probe[cy,cx]=(((native*(7 if k==1 else 13))%(257 if k==1 else 509)).astype(np.float64)-(128 if k==1 else 254))/(11 if k==1 else 17)
            filtered=ndimage.gaussian_filter(probe,sg)/np.maximum(den,1e-6)
            assert np.array_equal(filtered[ly,lx],saved['reference_probe_'+str(k)][select]),(region,k)
        rows.append(dict(region=region,cells=len(select),crop_bbox=crop,crop_cells=mask.size,
            exact_membership_and_fields=True,denominator_bit_exact=True,both_variable_probes_bit_exact=True))
    # Independently verify bindings preserve the medium-chain texture flags.
    args=load_json(bound(cfg['inputs']['inherited_args']))['sheets']['lp']['driver']['args']
    assert args==setup['inherited_args']
    tree=ast.parse(bound(cfg['inputs']['medium_chain']).read_text(encoding='utf-8-sig'))
    found=any(isinstance(n,ast.AugAssign) and isinstance(n.target,ast.Name) and n.target.id=='d_args'
              and isinstance(n.value,ast.List) and ast.unparse(n.value)=="['--fit-texture-preserve', '--ftp-guard']" for n in ast.walk(tree))
    assert found
    checks=dict(all67_prepared_regions_recovered=len(rows)==67,all_follower_members_exact=total==len(ids)==candidate['follower_cells'],
        all_native_values_and_dtypes_exact=True,all_cropped_denominators_exact=True,both_cropped_variable_probes_exact=True,
        inherited_branch_flags_bound=True,original_zero_weight_fallback_kept=int((saved['denominator']<=1e-6).sum())==candidate['zero_denominator_cells'],
        plateau_hill_count_exact=int(saved['plateau_hill'].sum())==candidate['plateau_hill_cells'])
    dest=report.parent/'CARRAND_FIT_FOLLOWERS_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],follower_cells=len(ids),
        plateau_hill_cells=candidate['plateau_hill_cells'],field_region_checks=field_checks,regions=rows,
        largest_crop_cells=max(r.get('crop_cells',0) for r in rows),whole_fits_complete=False,
        scope='All follower membership and fields independently recovered from source/preparation. Full-grid original filter probes match independent finite-support regional crops at every follower. Applies to the67 prepared regions; external follower coverage and other post-fit operators remain separate. No physical fit delta was applied.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
