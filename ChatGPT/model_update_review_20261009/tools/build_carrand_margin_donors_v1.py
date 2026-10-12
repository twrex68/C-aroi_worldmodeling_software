"""Global unique nearest ranges; source EDT resolves every ambiguous donor."""
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
PROFILE=PKG/'profiles/carrand_margin_donors_v1.json'

def worker(report):
    cfg=load_json(PROFILE)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    support=read(cfg['inputs']['support']);a=arrays(support['payload']);h,w=support['native_shape'];dy,dx=support['dy_km'],support['dx_km']
    idx=a['margin_native_index'];edge=a['range_boundary_native_index'];yy,xx=np.divmod(idx,w);ey,ex=np.divmod(edge,w)
    tree=cKDTree(np.column_stack((ey*dy,ex*dx)));distance,near=tree.query(np.column_stack((yy*dy,xx*dx)),k=2,workers=1)
    ambiguous=distance[:,1]-distance[:,0]<=1e-8;donor=edge[near[:,0]].copy()
    checks=dict(survey_ambiguous_cells_exact=np.array_equal(idx[ambiguous],a['candidate_tie_native_index']))
    columns=(w+127)//128;tile=(yy//128)*columns+xx//128;proofs=[]
    for rec in support['tiles']:
        if rec['ambiguous_cells']==0:continue
        sel=np.flatnonzero((tile==rec['tile'])&ambiguous);b=rec['complete_edt_bbox'];bh,bw=b[1]-b[0],b[3]-b[2]
        assert bh*bw<250000
        keep=(ey>=b[0])&(ey<b[1])&(ex>=b[2])&(ex<b[3]);mask=np.ones((bh,bw),bool);mask[ey[keep]-b[0],ex[keep]-b[2]]=False
        d,(iy,ix)=ndi.distance_transform_edt(mask,sampling=(dy,dx),return_indices=True)
        ly,lx=yy[sel]-b[0],xx[sel]-b[2];actual=d[ly,lx]
        sides=[]
        if b[0]>0:sides.append((ly+1)*dy)
        if b[1]<h:sides.append((bh-ly)*dy)
        if b[2]>0:sides.append((lx+1)*dx)
        if b[3]<w:sides.append((bw-lx)*dx)
        clearance=float(np.min(np.minimum.reduce(sides)-actual));assert clearance>0
        donor[sel]=(iy[ly,lx]+b[0])*w+ix[ly,lx]+b[2]
        proofs.append(dict(tile=rec['tile'],cells=len(sel),bbox=b,minimum_omitted_distance_clearance_km=clearance))
    sy,sx=np.divmod(donor,w);exact=np.sqrt(((yy-sy)*dy)**2+((xx-sx)*dx)**2)
    checks['nearest_distance_matches_global_tree']=bool(np.max(np.abs(exact-distance[:,0]))<1e-8)
    unique,inverse=np.unique(donor,return_inverse=True);fields={k:np.zeros(len(unique),dt) for k,dt in
        [('owner',np.uint16),('family',np.uint8),('ceiling',np.float32),('u_shape',np.float32),('k_mult',np.float32),('acc_crit_km2',np.float32),('d_mult',np.float32)]}
    assigned=np.zeros(len(unique),np.uint8)
    for i in range(1,7):
        doc=read(cfg['inputs'][f'prefix_{i}']);assert doc['passed']
        for row in doc['ranges']:
            p=arrays(row['payload']);native=p['native_index'];pos=np.searchsorted(native,unique);valid=pos<len(native)
            valid[valid]&=native[pos[valid]]==unique[valid]
            assigned[valid]+=1;fields['owner'][valid]=row['range_id']
            for key in fields:
                if key!='owner':fields[key][valid]=p[key][pos[valid]]
            del p
    checks['all_unique_source_fields_assigned_once']=bool((assigned==1).all())
    checks['all_935_ambiguous_cells_resolved_by_original_EDT']=sum(r['cells'] for r in proofs)==int(ambiguous.sum())==935
    assert all(checks.values()),checks
    dest=report.parent/'CARRAND_MARGIN_DONORS_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,margin_native_index=idx,hole_enclosed=a['hole_enclosed'],
        donor_native_index=donor,range_distance_km=exact,ambiguous_nearest=ambiguous,source_native_index=unique,
        source_table_row=inverse.astype(np.int32),**{'source_'+k:v for k,v in fields.items()})
    assert dest.stat().st_size<7*1024*1024
    out=report.parent/'CARRAND_MARGIN_DONORS_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,native_shape=[h,w],dy_km=dy,dx_km=dx,
        cells=len(idx),unique_source_cells=len(unique),ambiguous_cells=int(ambiguous.sum()),
        maximum_tree_distance_roundoff_km=float(np.max(np.abs(exact-distance[:,0]))),
        unique_nearest_certificate=dict(minimum_second_distance_gap_km=float(np.min((distance[:,1]-distance[:,0])[~ambiguous])),
            tolerance_km=1e-8,maximum_metric_coordinate_km=float(max((h-1)*dy,(w-1)*dx)),
            scope='KD-tree Euclidean distances use float64 scaled coordinates. A 1e-8 km gap greatly exceeds coordinate roundoff; closer pairs use exact source EDT.'),
        edt_proofs=proofs,payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        scope='All original margin and enclosed-hole nearest-range source indices and numeric source terms. All near ties resolved by original EDT in strictly complete context. Ordinary margin noise/warped background and enclosed-hole smoothing remain.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))

if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
