"""Replay complete water supports and independently verify nearest distances."""
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_saral_terrain_reader_v14 import SaralSystemTerrain


def ref(p):return dict(path=p.relative_to(ROOT).as_posix(),**file_identity(p))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    candidate=load_json(bound(cfg['inputs']['candidate']));plan=load_json(bound(cfg['inputs']['water_plan']))
    assert candidate['passed'] and plan['passed'] and candidate['inputs']['water_plan']==cfg['inputs']['water_plan']
    binding=load_json(bound(cfg['inputs']['source_binding']));p=binding['inputs']['partition']
    assert file_identity(ROOT/p['path'])['sha256']==p['sha256']
    with np.load(ROOT/p['path'],allow_pickle=False) as f:cls=f['cls']
    terrain=SaralSystemTerrain(bound(cfg['inputs']['terrain']))
    checks={};rows=[];total_replayed=0
    by_id={r['initial_region']:r for g in plan['groups'] for r in g['regions']}
    for support in candidate['supports']:
        cb=support['bbox'];h=cb[1]-cb[0];w=cb[3]-cb[2]
        expected=np.isin(cls[cb[0]:cb[1],cb[2]:cb[3]],(0,1,2))
        sampled=0;wet_count=dry_count=0
        for y in range(cb[0],cb[1]):
            for x in range(cb[2],cb[3],2048):
                xx=np.arange(x,min(x+2048,cb[3]));yy=np.full(xx.shape,y)
                physical=terrain.sample_native(yy,xx)
                wet=physical['kind']==1;dry=(physical['kind']==2)|(physical['bank_core']&(physical['bank_contributors']>0))
                expected[y-cb[0],xx[wet]-cb[2]]=True;expected[y-cb[0],xx[dry]-cb[2]]=False
                sampled+=len(xx);wet_count+=int(wet.sum());dry_count+=int(dry.sum())
        with np.load(bound(support['payload']),allow_pickle=False) as f:
            saved=np.unpackbits(f['packed_water'],axis=1,count=w,bitorder='little').astype(bool)
            assert f['native_bbox'].tolist()==cb
        checks['support_%02d_every_corrected_water_cell'%support['id']]=bool(np.array_equal(expected,saved))
        checks['support_%02d_complete_independent_sampling'%support['id']]=(sampled==h*w==support['sampled_cells'] and wet_count==support['physical_water_cells'] and dry_count==support['dry_control_cells'])
        total_replayed+=sampled
        wy,wx=np.nonzero(expected);tree=cKDTree(np.column_stack((wy+cb[0],wx+cb[2])))
        _,indices=ndi.distance_transform_edt(~expected,return_indices=True)
        for row in candidate['regions']:
            doc=load_json(bound(row['control']))
            if doc['support_id']!=support['id']:continue
            source=by_id[row['initial_region']];p=load_json(bound(source['context_control']))
            b=doc['native_bbox'];old=p['native_bbox'];core=p['core_bbox']
            with np.load(bound(source['payload']),allow_pickle=False) as f:
                water=f['effective_water'];um=f['post_saddle_domain']&(f['upl_type']==1)
            # A rectangle expanded by20 cells is exactly eight-neighbour
            # dilation, computed here directly rather than by binary_dilation.
            yy,xx=np.indices(water.shape);gy,gx=yy+old[0],xx+old[2]
            need=um&(gy>=core[0]-20)&(gy<core[1]+20)&(gx>=core[2]-20)&(gx<core[3]+20)
            ny,nx=gy[need],gx[need]
            distance,_=tree.query(np.column_stack((ny,nx)),workers=1)
            with np.load(bound(row['payload']),allow_pickle=False) as f:wr=f['water_row'];wc=f['water_col'];registered=f['native_bbox'].tolist()
            dy=wr[ny-b[0],nx-b[2]].astype(np.int64)-ny;dx=wc[ny-b[0],nx-b[2]].astype(np.int64)-nx
            omitted=np.minimum.reduce((ny-cb[0]+1,cb[1]-ny,nx-cb[2]+1,cb[3]-nx))
            sl=(slice(b[0]-cb[0],b[1]-cb[0]),slice(b[2]-cb[2],b[3]-cb[2]))
            local=dict(source_context_binding_exact=doc['original_context']==source['context_control'] and doc['original_context_payload']==source['payload'],
                planned_context_and_core_exact=b==source['proposed_context_bbox']==registered and core==doc['core_bbox'],
                all_old_context_water_exact=np.array_equal(water,expected[old[0]-cb[0]:old[1]-cb[0],old[2]-cb[2]:old[3]-cb[2]]),
                independent_nearest_distances=np.allclose(distance*distance,dy*dy+dx*dx,rtol=0,atol=1e-8),
                original_edt_tied_coordinates_exact=np.array_equal(wr,indices[0][sl]+cb[0]) and np.array_equal(wc,indices[1][sl]+cb[2]),
                every_omitted_water_cell_strictly_farther=bool((omitted>distance).all()),
                all_selected_donors_are_current_water=bool(expected[wr-cb[0],wc-cb[2]].all()),
                required_query_count_exact=len(ny)==doc['needed_cells']==row['needed_cells'],
                source_numeric_proof_passed=p['passed'])
            local={k:bool(v) for k,v in local.items()}
            dest=report.parent/('texture_region_%03d_water_verified_v1.json'%row['initial_region'])
            write_new_json(dest,dict(passed=all(local.values()),checks=local,initial_region=row['initial_region'],candidate=row['control'],
                payload=row['payload'],native_bbox=b,needed_cells=len(ny),minimum_clearance_px=float((omitted-distance).min()),full_driver_prepared=False))
            rows.append(dict(initial_region=row['initial_region'],control=ref(dest),candidate=row['control'],payload=row['payload'],passed=all(local.values()),checks=len(local)))
            checks['region_%03d_independent_water_proof'%row['initial_region']]=all(local.values())
    checks['all24_expected_regions_verified']=sorted(r['initial_region'] for r in rows)==plan['regions'] and len(rows)==24
    dest=report.parent/'CARRAND_TEXTURE_WATER_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=rows,
        physical_cells_replayed=total_replayed,regional_checks=sum(r['checks'] for r in rows),
        full_driver_prepared=False,scope='Entire physical-water support independently sampled using different batching. KD-tree nearest distances and strict omitted-edge clearance prove all required queries; EDT replay preserves original donor tie coordinates. Hill extensions and preparation remain separate.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
