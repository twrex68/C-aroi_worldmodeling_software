"""Read the LP production footprint, build a dispatch inventory, and measure retained volume."""
import argparse
from collections import Counter, defaultdict
import json
import math
import os
from pathlib import Path
import shutil
import traceback
from zipfile import ZipFile

import numpy as np

import cearoi_metric_v1 as metric
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_district_window import INPUTS
from world_model.lp_sheet_capacity import land_work_windows, row_areas_km2, storage_scenario
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parent
MODEL = EVIDENCE.parent
BBOX = [0,0,7572,8192]
TRANSFORM = 'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
RESERVE = 68_719_476_736
INVENTORY = EVIDENCE / 'xp27/current_r1/out/BLOCK_BINDINGS.json'
CAPACITY_POLICY = MODEL/'LP_BUILD_PLAN_UPDATE_2026-11-24.md'


def checked(path, expected):
    assert file_identity(path)['sha256'] == expected, path
    return path


def measure_checkpoint(name):
    directory = EVIDENCE/'lv27'/name/'out/terrain/journal'
    journal = load_json(directory/'commit-000001.json')
    blob = directory/journal['blob']['path']
    checked(blob,journal['blob']['sha256'])
    with np.load(blob,allow_pickle=False) as fields, ZipFile(blob) as archive:
        areas = [fields[k].size for k in fields.files if 'height' in k and fields[k].ndim == 2]
        assert areas and len(set(areas)) == 1
        cell_count = areas[0]
        members = {i.filename:dict(compressed=i.compress_size,raw=i.file_size) for i in archive.infolist()}
    return dict(source=name,cells=cell_count,bytes=blob.stat().st_size,
                retained_bytes_per_cell=blob.stat().st_size/cell_count,members=members)


def run(args):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',BBOX,root=data)
    registry = MODEL/'obligations/REGISTRY.json'
    lookup = Registry(str(data),str(registry)).check(dict(bbox=BBOX))
    ids = {r['obligation_id'] for r in lookup['hits']}
    assert 'OBL-D115-LEVEL-PLAIN-BLOCK-ACCEPTANCE' in ids
    assert declared.record()['registry_sha256'] == file_identity(registry)['sha256']
    partition = checked(data/INPUTS['partition'][0],INPUTS['partition'][1])
    tpath=checked(data/TRANSFORM,'c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d')
    table=load_json(checked(INVENTORY,'60d956657f2ff7cb011a330386d53ab0c12481ea91e366fb3f03d9b16e1f5d4c'))
    provenance = {str(p.relative_to(data) if p==partition or p==tpath else p.relative_to(MODEL)):file_identity(p)['sha256']
                  for p in (partition,tpath,INVENTORY,registry)}
    terrain_rows = [dict(zip(table['columns'],r,strict=True)) for r in table['rows']]
    rows = {(r['block_y'],r['block_x']):r for r in terrain_rows}
    transform = NativeTransform.from_json(tpath)
    areas = row_areas_km2(transform,metric.RADIUS_KM)
    height, width = BBOX[2:]
    assert list(map(int,transform.source)) == [height,width]
    with np.load(partition,allow_pickle=False) as fields:
        cls, lake_id, legacy_land = (fields[k] for k in ('cls','lake_id','land_final'))
    dry=(cls>=4) & (lake_id==0)
    assert dry.shape == lake_id.shape == legacy_land.shape == (height,width)
    aggregates = defaultdict(lambda:[0,0.,0])
    work=[]
    def add(map_id,cells,area):
        totals=aggregates[map_id]
        totals[0]+=cells
        totals[1]+=area
        totals[2]+=1
    for box,n,area in land_work_windows(dry,areas,table['block_width']):
        y,x=box[:2]
        by,bx=y//table['block_width'],x//table['block_width']
        r=rows[by,bx]
        assert n==r['dry_binding_cells'], (box,n,r['dry_binding_cells'])
        aggregates_key = r['class'] or 'outside instanced blocks'
        add(aggregates_key,n,area)
        work.append(dict(block=f'{by}/{bx}',bbox_yx=box,instance=r['instance'],class_id=r['class'],
                         native_land_cells=n,land_km2=area,estimated_fine_cells=area*400.))
    assert len(work) == sum(r['dry_binding_cells']>0 for r in rows.values())
    native_land=sum(r['native_land_cells'] for r in work)
    assert native_land==table['totals']['dry_binding_cells']
    total_area=float(areas.sum()*width)
    marine=cls==0
    def mask_measure(mask):
        counts=np.count_nonzero(mask,axis=1)
        return dict(native_cells=int(counts.sum()),area_km2=float(counts@areas))
    land=mask_measure(dry)
    assert abs(land['area_km2']-sum(r['land_km2'] for r in work))<.1
    sea=mask_measure(marine)
    interior=mask_measure(~(dry|marine))
    assert land['native_cells']+sea['native_cells']+interior['native_cells']==height*width
    shapes={}
    latmid=transform.latlon((height-1)/2,(width-1)/2)[0]
    lats=transform.latlon(np.arange(height),0)[0]
    for label,lat in [('north',lats[0]),('centre',latmid),('south',lats[-1])]:
        dy,dx=transform.step_km(lat)
        shapes[label]=dict(latitude_deg=float(lat),parallel_width_km=float(dx*width),meridian_height_km=float(dy*height),
                           cells_wide_50m=float(dx*width*20),cells_tall_50m=float(dy*height*20))
    # Independent check via north/south world centre extents and the full spherical strip.
    nw=transform.latlon(-.5,-.5);se=transform.latlon(height-.5,width-.5)
    area_rect=metric.RADIUS_KM**2*math.radians(float((se[1]-nw[1])%360))*(math.sin(math.radians(nw[0]))-math.sin(math.radians(se[0])))
    assert math.isclose(total_area,area_rect,rel_tol=1e-11)
    wet_km2=sea['area_km2']
    measured=[measure_checkpoint(n) for n in ('small_r1','large_r1')]
    rates={'float32_height_only':4,'float32_height_and_one_uint8_receiver':5,'planning_case_existing_100_B':100}
    scenarios={k:storage_scenario(land['area_km2'],50,rate) for k,rate in rates.items()}
    snapshot=load_json(EVIDENCE/'hc27/checkpoint/CHECKPOINT.json')
    budget=snapshot['remaining_output_bytes']
    drives={}
    for drive in ['C:/','D:/','E:/','F:/']:
        if Path(drive).is_dir():
            usage=shutil.disk_usage(drive)
            drives[drive]=dict(free_bytes=usage.free,available_after_64_GiB_reserve=max(0,usage.free-RESERVE))
    ops={'land_height_dispatch':'Current public native binding operation returns a geography checkpoint. The whole-window carve operation needs physical operators and drainage controls.',
         'rooted_tiles':'P12 and P14 carry verified trunk-rooted ownership on native trial corridors. District block extents in the inventory remain dispatch addresses with no hydrologic ownership assigned by this preflight.',
         'sea':'Only native class 0 is counted in the marine envelope. Final sea boundaries, shelf break and separate shelf/deep province masks determine the actual 250 m and 1 km counts.',
         'output':'Land count is area divided by 2500 m². Final coastline fitting, tile boundaries, overlaps, masks and local refinement change exact stored sample counts.'}
    summary=dict(status='MEASURED',native_shape=[height,width],radius_km=metric.RADIUS_KM,area_km2=total_area,
                 land=land,marine_class_zero=sea,other_water=interior,
                 legacy_land=mask_measure(legacy_land.astype(bool)),extent_nwse=[float(nw[0]),float(nw[1]),float(se[0]),float(se[1])],
                 scale_cross_sections=shapes,area_equivalent_50m_land_cells=land['area_km2']*400,
                 dry_work_windows=len(work),instances=len({r['instance'] for r in work if r['instance']}),
                 class_totals=dict(sorted(aggregates.items())),byte_scenarios=scenarios,
                 all_marine_if_250m_float32_bytes=storage_scenario(wet_km2,250,4),
                 all_marine_if_1000m_float32_bytes=storage_scenario(wet_km2,1000,4),
                 measured_50m_plain_fixture_blobs=measured,resource_snapshot='hc27/checkpoint/CHECKPOINT.json',retained_bytes_available_at_snapshot=budget,
                 volumes_readonly=drives,scope=ops,lookup_count=len(ids),provenance_sha256=provenance)
    args.out.mkdir(parents=True,exist_ok=True)
    (args.out/'WORK_WINDOWS.json').write_text(json.dumps(dict(schema='lp-native-dry-work-windows-v1',metric_spacing_m=50,provenance_sha256=provenance,
            operation='District binding requests use schema district-carver-lp-bindings-v1, operation bind and native_bbox from bbox_yx.',windows=work),separators=(',',':'))+'\n',encoding='utf-8')
    (args.out/'CAPACITY.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for name in ['root','work','out']:
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
