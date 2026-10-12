"""Finish source blend/base-rise on interiors with certified finite context."""
import ast
import io
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from build_carrand_source_cores_v3 import finish

PROFILE=PKG/'profiles/carrand_contact_source_cores_v3.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    docs={k:read(cfg['inputs'][k]) for k in ('support','fields','regions','provinces','base_support')}
    assert docs['support']['passed'] and docs['fields']['passed'] and all(c['passed'] for c in docs['regions']['checks'])
    dy=docs['provinces']['dy_km'];dx=docs['provinces']['dx_km'];guard=int(4*12/((dy+dx)/2)+.5)
    assert guard==23
    checks={};rows=[];encoded=[]
    for win in docs['fields']['domains']:
        name=win['id'];saved=arrays(win['payload']);raw=arrays(next(r for r in docs['support']['domains'] if r['id']==name)['payload'])
        box=win['bbox'];shape=raw['cls'].shape
        # Earlier complete regional-support evidence names every support bbox;
        # no bound region intersects either contact source domain.
        region_rows=docs['regions']['all_region_bounds']
        for r in region_rows:
            b=r['native_bbox']
            assert not (b[0]<box[1] and box[0]<b[1] and b[2]<box[3] and box[2]<b[3]),r
        target={'region_m':np.zeros(shape,np.float32),'region_id':np.zeros(shape,np.int32)}
        plain=('source_protect','glacial','pass_col')
        before={k if k in plain else k+'_before_final_blend':v for k,v in saved.items()
            if k not in ('native_bbox','pass_donor_y','pass_donor_x','hole_enclosed')}
        assert docs['base_support']['passed']
        support=arrays(next(r for r in docs['base_support']['domains'] if r['id']==name)['payload'])
        out,local,stats=finish(before,raw,target,dy,dx,guard,support)
        bbox=[box[0]+guard,box[1]-guard,box[2]+guard,box[3]-guard]
        core=(slice(guard,shape[0]-guard),slice(guard,shape[1]-guard))
        out['native_bbox']=np.asarray(bbox,np.int32)
        out['lone_stamp_label']=raw['lone_stamp_label'][core].copy()
        out['inventory_land_label']=raw['inventory_land_label'][core].copy()
        out['pass_donor_y']=saved['pass_donor_y'][core].copy();out['pass_donor_x']=saved['pass_donor_x'][core].copy()
        out['hole_enclosed']=saved['hole_enclosed'][core].copy()
        for c in local:checks[name+'_'+c['check']]=c['passed']
        checks[name+'_finite_source_start']=bool(np.isfinite(out['z_start']).all())
        above=out['z_start']>out['ceiling']
        checks[name+'_nonpass_source_peak_order']=not bool((above&~out['pass_col']).any())
        stats['source_pass_start_above_copied_ceiling_cells']=int(above.sum())
        stats['source_pass_start_max_excess_m']=float((out['z_start'][above]-out['ceiling'][above]).max()) if above.any() else 0.
        stats['source_pass_ceiling_requires_driver_preparation']=bool(above.any())
        checks[name+'_original_protected_heights']=np.array_equal(out['z_start'][out['protect']],raw['reference'][core][out['protect']])
        buf=io.BytesIO();np.savez_compressed(buf,**out);encoded.append(buf.getvalue())
        rows.append(dict(id=name,bbox=bbox,input_bbox=box,guard_native_cells=guard,source_checks=local,**stats,
            completed_target_lones=[j for j in (100,103,108) if any(r['label']==j and r['bbox'][0]>=bbox[0] and r['bbox'][1]<=bbox[1] and r['bbox'][2]>=bbox[2] and r['bbox'][3]<=bbox[3] for r in docs['support']['components']['lone_stamp']['records'])]))
    assert all(checks.values()),checks
    assert sum(map(len,encoded))<7*1024*1024
    for row,data in zip(rows,encoded):
        dest=report.parent/(row['id']+'_pre_carry_source_v3.npz')
        with dest.open('xb') as f:f.write(data)
        row['payload']=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))
    control=report.parent/'CARRAND_CONTACT_PRE_CARRY_SOURCE_v3.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],checks=checks,domains=rows,
        source_equations_through_stamp_base_rise_complete_for_cores=True,current_datum_carry_complete=False,driver_ready=False,
        source_start_order_note='Released passes copy neighbouring upland ceilings while retaining local reference starts. D47 reconciles finite transient-upland ceilings after pre-raise; the final pass profile still needs the full driver/fits. No source heights or targets changed to satisfy the former overbroad gate.',
        scope='Certified interiors through original family blending and R135 stamp-base rise. All three target mountains remain whole. Original lake identities and old source datums remain; separate lake carry, complete driver groups and current summit clearance are not yet proven.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=control.relative_to(ROOT).as_posix(),**file_identity(control))))


if __name__=='__main__':
    roots=(Path(__file__).parent,ROOT/'v3_new_world/modeling/scripts');seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=next((r/(name.split('.')[0]+'.py') for r in roots if (r/(name.split('.')[0]+'.py')).exists()),None)
                if child is not None and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
