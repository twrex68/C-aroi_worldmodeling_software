"""Original C29 margin equations on the complete native sparse membership."""
import argparse
import ast
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from build_saral_margin_fields_v1 import original_equations
import build_carrand_families_v1 as families

def worker(report,profile):
    cfg=load_json(profile)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    doc=read(cfg['inputs']['donors']);assert read(cfg['inputs']['donor_verified'])['passed']
    donor=arrays(doc['payload']);h,w=doc['native_shape'];lo,hi=cfg['slice'];sl=slice(lo,hi)
    index=donor['margin_native_index'][sl].copy();gy,gx=np.divmod(index,w);hole=donor['hole_enclosed'][sl];table=donor['source_table_row'][sl]
    textures={}
    for key in ('seed','margin','start','warp_y','warp_x'):
        texture=read(cfg['inputs'][key]);assert texture['passed'];a=arrays(texture['payload'])
        assert np.array_equal(a['native_index'],donor['margin_native_index']);textures[key]=a['values'][sl].copy();del a
    district=families.districts.load_districts('lp',purpose='terrain')['district']
    frozen={k.replace('\\','/'):v for rows in read(cfg['inputs']['freeze'])['files'].values() for k,v in rows.items()}
    assert frozen[cfg['inputs']['district_data']['path']]==cfg['inputs']['district_data']['sha256']
    with np.load(ROOT/cfg['inputs']['district_data']['path'],allow_pickle=False) as f:assert np.array_equal(district,f['district'])
    lookup_y=np.clip(np.rint(gy+textures['warp_y']/doc['dy_km']),0,h-1).astype(np.intp)
    lookup_x=np.clip(np.rint(gx+textures['warp_x']/doc['dx_km']),0,w-1).astype(np.intp)
    dmf=families.block_lookup(district,lookup_y,lookup_x).astype(np.uint8)
    registry=read(cfg['inputs']['ranges']);ruled={r['range_id']:r for r in read(cfg['inputs']['ruled'])['ranges'] if r['sheet']=='lp'}
    stats={r['range_id']:r for r in registry['ranges']};owner=donor['source_owner'][table];back=np.zeros(len(index),bool)
    for rid in np.unique(owner):
        row=ruled.get(int(rid),{})
        if row.get('family_code')!=10 or row.get('front_bearing_deg') is None:continue
        sel=owner==rid;cy,cx=stats[int(rid)]['centroid_yx'];theta=np.radians(row['front_bearing_deg'])
        back[sel]=((gy[sel]-cy)*-np.cos(theta)+(gx[sel]-cx)*np.sin(theta))<0
    hint=(back|(dmf==5))&~hole
    reference=np.load(ROOT/cfg['inputs']['reference']['path'],mmap_mode='r',allow_pickle=False);ref=np.asarray(reference[gy,gx])
    shape=(1,len(index));my=np.zeros(len(index),np.int32);mx=np.arange(len(index),dtype=np.int32)
    scope=dict(np=np,my=my,mx=mx,z_rec=ref[None,:],dd=donor['range_distance_km'][sl],hint=hint,dmf=dmf,
        n_ceil=donor['source_ceiling'][table].astype(float),n_fam=donor['source_family'][table],
        nzm=textures['margin'][None,:],nz6=textures['start'][None,:],noise5=5.*textures['seed'][None,:],
        smoothstep=lambda t:np.clip(t,0,1)**2*(3.-2.*np.clip(t,0,1)))
    for key in ('u','k','acc','dm','zs','ceiling'):scope[key]=np.full(shape,np.nan,np.float32)
    scope['family']=np.zeros(shape,np.uint8)
    exec(original_equations(ROOT/cfg['inputs']['source']['path']),scope)
    names=dict(u='u_shape',k='k_mult',acc='acc_crit_km2',dm='d_mult',zs='z_start',ceiling='ceiling',family='family')
    fields={name:scope[key].ravel() for key,name in names.items()}
    checks=dict(all_numeric_fields_finite=all(np.isfinite(v).all() for v in fields.values()),
        nonnegative_u=bool((fields['u_shape']>=0).all()),nearest_range_family_exact=np.array_equal(fields['family'],donor['source_family'][table]),
        holes_excluded_from_hinterland=not bool(hint[hole].any()),frozen_terrain_district_gate=True)
    assert all(checks.values()),checks
    dest=report.parent/'CARRAND_MARGIN_FIELDS_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,native_index=index,hole_enclosed=hole,hinterland=hint,
        district_family_warped=dmf,**fields)
    assert dest.stat().st_size<7*1024*1024
    out=report.parent/'CARRAND_MARGIN_FIELDS_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,slice=[lo,hi],cells=len(index),hole_cells=int(hole.sum()),
        hinterland_cells=int(hint.sum()),ordinary_zero_u_cells=int(((fields['u_shape']==0)&~hole).sum()),
        payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        scope='Original C29 margin terms before enclosed-hole overrides. Includes exact nearest range, whole range centroid, native family warp and global noise. Hole smoothing, upland precedence, final blend and current carry remain.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))

if __name__=='__main__':
    parser=argparse.ArgumentParser(add_help=False);parser.add_argument('--report',type=Path,required=True);parsed,_=parser.parse_known_args()
    stem=parsed.report.parent.stem if parsed.report.name=='worker.json' else parsed.report.stem
    profile=PKG/'profiles'/(stem+'.json');assert stem.startswith('carrand_margin_fields_') and profile.exists()
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    seen.add(Path(families.districts.__file__))
    raise SystemExit(run(__file__,profile,lambda report:worker(report,profile),extra_sources=tuple(sorted(seen))))
