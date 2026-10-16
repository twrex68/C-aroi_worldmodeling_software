"""Check source ownership, original tile extents and exact missing-ring partitions."""
import gc
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound

def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    batch=load_json(bound(cfg['inputs']['support']));sources=load_json(bound(cfg['inputs']['candidate']))
    held=load_json(bound(cfg['inputs']['held_passes']));checks={};rows=[]
    assert batch['passed'] and sources['passed']
    assert [r['initial_region'] for r in batch['regions']]==[r['initial_region'] for r in sources['regions']]
    for row,original in zip(batch['regions'],sources['regions']):
        region=row['initial_region'];d=load_json(bound(row['control']));s=load_json(bound(original['control']))
        assert d['passed'] and s['passed'] and len(s['components'])==1
        b=s['native_bbox'];c=s['components'][0]['bbox']
        expected=[max(0,c[0]-24),min(7572,c[1]+24),max(0,c[2]-24),min(8192,c[3]+24)]
        assert d['native_bbox']==expected
        outer=[max(0,expected[0]-96),min(7572,expected[1]+96),max(0,expected[2]-96),min(8192,expected[3]+96)]
        assert d['proposed_context_bbox']==outer
        with np.load(bound(s['payload']),allow_pickle=False) as f:
            own=f['candidate_growth_own'];dom=f['post_saddle_domain'];up=f['upl_type']
        with np.load(bound(d['payload']),allow_pickle=False) as f:
            cropped=np.unpackbits(f['packed_owned'],axis=1,count=expected[3]-expected[2],bitorder='little').astype(bool)
            upland=np.unpackbits(f['packed_upland'],axis=1,count=expected[3]-expected[2],bitorder='little').astype(bool)
        cut=(slice(expected[0]-b[0],expected[1]-b[0]),slice(expected[2]-b[2],expected[3]-b[2]))
        assert np.array_equal(cropped,own[cut]) and np.array_equal(upland,(dom&(up>0))[cut])
        assert int(own.sum())==d['owned_cells']==s['counts']['post_saddle_candidate_cells']
        # Independent dense coverage on the finite context proves no gaps,
        # duplicate exports, source overwrite or out-of-rectangle coordinates.
        coverage=np.zeros((outer[1]-outer[0],outer[3]-outer[2]),np.uint8)
        rectangles=[b]+[t['bbox'] for t in d['tiles']]
        for rect in rectangles:
            assert outer[0]<=rect[0]<rect[1]<=outer[1] and outer[2]<=rect[2]<rect[3]<=outer[3]
            view=coverage[rect[0]-outer[0]:rect[1]-outer[0],rect[2]-outer[2]:rect[3]-outer[2]]
            assert not view.any();view[:]=1
        assert coverage.all()
        assert [t for p in d['parts'] for t in p['tiles']]==d['tiles']
        assert all(len(p['tiles'])<=8 for p in d['parts'])
        assert all(t['cells']==(t['bbox'][1]-t['bbox'][0])*(t['bbox'][3]-t['bbox'][2]) and t['bbox'][1]-t['bbox'][0]<=128 and t['bbox'][3]-t['bbox'][2]<=384 for t in d['tiles'])
        contacts=[p for p in held['components'] if max(outer[0],p['padded_bbox'][0])<min(outer[1],p['padded_bbox'][1]) and max(outer[2],p['padded_bbox'][2])<min(outer[3],p['padded_bbox'][3])]
        assert contacts==d['held_pass_overlaps']
        assert d['computation_only'] and not d['expanded_saddle_context_verified'] and not d['full_driver_prepared'] and not d['new_erosion_admitted']
        rows.append(dict(initial_region=region,candidate_cells=int(own.sum()),native_bbox=expected,context_bbox=outer,missing_context_cells=int(coverage.size-own.size),tiles=len(d['tiles']),pass_labels=[p['label'] for p in contacts]))
        checks['region_%03d_exact_context_partition_and_candidate'%region]=True
        del own,dom,up,cropped,upland,coverage;gc.collect()
    counts=dict(regions=len(rows),candidate_cells=sum(r['candidate_cells'] for r in rows),missing_context_cells=sum(r['missing_context_cells'] for r in rows),tiles=sum(r['tiles'] for r in rows))
    assert counts==batch['counts'] and counts['regions']==52
    dest=report.parent/'CARRAND_GROWTH_PREPARATION_SUPPORT_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=True,checks=checks,inputs=cfg['inputs'],counts=counts,regions=rows,expanded_context_exported=False,whole_operands_verified=False,full_driver_prepared=False,new_erosion_admitted=False,existing_fitting_targets_unchanged=True))
    write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
