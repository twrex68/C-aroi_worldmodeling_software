"""Inspect the previously assigned six-cell Carrand bay and its accepted bed."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from inspect_carrand_context_lake_gap_v2 import legacy_bound
from carrand_saral_terrain_reader_v13 import SaralSystemTerrain


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    reaches=load_json(bound(cfg['inputs']['pocket_assignment']))
    pockets=reaches['lake_side_pockets'];assert len(pockets)==1 and pockets[0]['lake_code']==1
    cells=np.asarray(pockets[0]['native_cells_yx'],dtype=np.int64)
    b=[int(cells[:,0].min()-3),int(cells[:,0].max()+4),int(cells[:,1].min()-3),int(cells[:,1].max()+4)]
    y,x=np.mgrid[b[0]:b[1],b[2]:b[3]]
    mp=load_json(bound(cfg['inputs']['individual_mask_profile']));mb=mp['crop_bbox_y0_y1_x0_x1']
    bed=load_json(bound(cfg['inputs']['accepted_bed']))
    with np.load(legacy_bound(bed['inputs']['mask']),allow_pickle=False) as f:codes=f['water_feature_id'][y-mb[0],x-mb[2]]
    terrain=SaralSystemTerrain(bound(cfg['inputs']['terrain']));values=terrain.sample_native(y,x)
    assert np.all(codes[cells[:,0]-b[0],cells[:,1]-b[2]]==5)
    assert np.all(values['kind'][cells[:,0]-b[0],cells[:,1]-b[2]]==0)
    payload=report.parent/'CARRAND_POCKET_SUPPORT_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,native_y=y,native_x=x,original_code=codes,**values)
    def clean(a):return [[None if not np.isfinite(v) else float(v) for v in row] for row in a]
    doc=report.parent/'CARRAND_POCKET_SUPPORT_v1.json'
    write_new_json(doc,dict(passed=True,inputs=cfg['inputs'],native_bbox=b,pocket=cells.tolist(),
        original_code=codes.tolist(),current_feature=values['feature_id'].tolist(),current_kind=values['kind'].tolist(),
        depth_m=clean(values['depth_m']),water_m=clean(values['water_m']),
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        repair_implemented=False,scope='Read-only local evidence for existing Carrand water omitted at an ownership cut.'))
    write_new_json(report,dict(passed=True,control=dict(path=doc.relative_to(ROOT).as_posix(),**file_identity(doc))))
