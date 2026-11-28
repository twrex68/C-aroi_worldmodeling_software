"""Index ordinary marine fork locations directly from the signed five-plate control network."""
import argparse
import json
import os
import traceback
from pathlib import Path

import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from chart import project
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
STORE = Path('F:/LP-terrain')
PROFILE = 'drainage/fjords/s13/carve-profiles-v1.npz'
MASTER = 'terrain/fjords/s13/combined-c7337ef845d11d/LP-northern-fjords-50m.vrt'
FRAME = 'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
POLICY = HERE.parent / 'rg28/EXTERNAL_RETENTION.json'
APPROVED = HERE.parent / 'fv32/export_r1/out/PUBLISHED.json'
SIZE = 320

def save(path, record):
    path.write_text(json.dumps(record, indent=2, allow_nan=False) + '\n', encoding='utf-8')

def dispatch(fn):
    parser = argparse.ArgumentParser()
    for arg in ('work', 'out', 'root'):
        parser.add_argument('--' + arg, type=Path, required=True)
    a = parser.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    a.work.mkdir(parents=True, exist_ok=True)
    try:
        fn(a)
    except Exception:
        (a.out / 'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise

def verify_production_inputs(plan):
    from world_model.lp_terrain_bindings import checked_sha
    reviewed=load_json(APPROVED)
    ref=Path(reviewed['terrain'])
    checked_sha(ref,'14a4da0f00781d08a03dc7971e70aba73b7f3358ba2dc44663f14784854b7d34')
    release=load_json(STORE/reviewed['manifest'])
    if release['files'][ref.relative_to(STORE).as_posix()]!=file_identity(ref):raise ValueError('Accepted fork changed')
    if file_identity(STORE/PROFILE)!=plan['source']:raise ValueError('Signed fork source queue changed')
    native=load_json(STORE/'releases/fjords-integrated-gis-c7337ef845d11d.json')
    if file_identity(STORE/MASTER)!=native['files'][MASTER]:raise ValueError('Northern predecessor changed')

def signed_profiles():
    receipt = load_json(STORE / 'releases/lp-fjord-carve-profiles-v1.json')
    assert file_identity(STORE / PROFILE) == receipt['files'][PROFILE]
    with np.load(STORE / PROFILE, allow_pickle=False) as src:
        return {k:src[k] for k in ('feature_offsets','feature_id','source_role','root_index','parent_index',
            'plate','stage_m','chainage_m','floor_m','width_m','status','parent_station_m','native_yx')}

def run(a):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0,0,7572,8192], root=root)
    p = signed_profiles()
    tf = NativeTransform.from_json(root / FRAME)
    offsets = p['feature_offsets']
    role = p['source_role']
    ids = p['feature_id']
    eligible = np.flatnonzero((role == 3) & (p['status'] == 0) & (p['stage_m'] == 0))
    grouped = {}
    known = load_json(HERE.parent/'fb28/plan_r5/out/JUNCTIONS.json')
    qualified = {item['branch']['id'] for item in known}
    for i in eligible:
        j = p['parent_index'][i]
        if j < 0 or role[j] != 1:
            continue
        start, stop = offsets[i:i+2]
        if p['floor_m'][start] >= -1 or stop-start < 2:
            continue
        native = p['native_yx'][start].astype(float).tolist()
        lat,lon = tf.latlon(*native)
        row,col,_ = project(lat,lon)
        key = (int(row//SIZE), int(col//SIZE))
        entry = dict(plate=int(p['plate'][i]), branch=str(ids[i]), parent=str(ids[j]), slot=int(i),
            native_yx=native, lat_lon=[float(lat),float(lon)], grid_rc=[float(row),float(col)],
            tile=list(key), source_pair_checked=bool(ids[i] in qualified),
            length_km=float(p['chainage_m'][stop-1]/1000), stage=float(p['stage_m'][i]))
        grouped.setdefault(key, []).append(entry)
    tiles = sorted(grouped)
    candidates = []
    # First wave deliberately spreads across five different plates and separates
    # adjacent sites. Keep every other real fork available to restart the queue.
    for key in tiles:
        records = grouped[key]
        picked = max(records, key=lambda v:(v['source_pair_checked'],v['length_km']))
        candidates.append(dict(**picked, attached_forks=len(records)))
    candidates.sort(key=lambda v:(not v['source_pair_checked'], -v['length_km'],v['branch']))
    ranked=[]
    for plate in range(1,6):
        options=[v for v in candidates if v['plate']==plate and v['parent']!='LP_trunk_531']
        selected=[]
        for rec in options:
            if any(max(abs(a-b) for a,b in zip(rec['tile'],p['tile']))<3 for p in selected):
                continue
            selected.append(rec)
            if len(selected)==4:break
        assert selected
        ranked.append(selected)
    wave=[v for group in zip(*ranked) for v in group]
    front={tuple(v['tile']) for v in wave}
    queue=wave+[v for v in candidates if tuple(v['tile']) not in front]
    assert len(queue)==len(candidates) and {x['plate'] for x in queue[:5]}==set(range(1,6))
    save(a.out/'SITES.json',dict(status='PASS',registry=declared.record()['registry_sha256'], pitch_m=50,
        size=SIZE, eligible_forks=sum(map(len,grouped.values())), distinct_tiles=len(queue),
        source=file_identity(STORE/PROFILE), grid='50 m northern LP LCC', queue=queue))

if __name__=='__main__':
    dispatch(run)
