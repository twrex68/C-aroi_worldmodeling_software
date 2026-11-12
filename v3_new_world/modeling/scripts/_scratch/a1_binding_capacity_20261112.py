"""Measure registered admitted support before target placement or fitting.
Reuse v128's explicit 5x5 observation collar; merge only exact common frames.
These are path-specific capacity diagnostics, never a new eligibility law.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from scipy.ndimage import binary_erosion,binary_dilation,label
import cearoi_s12_sheet_geom_v3 as G
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
approval_path=B/'a1_binding_confirmation_20261112/out/APPROVAL.json';approval=read(approval_path)
groups={};rows=[]
for frame in approval['registered_frames']:
    t=frame['transform'];assert t[0]==25 and t[4]==-25 and t[1]==t[3]==0
    key=(frame['source_id'],frame['crs_wkt'],round(t[2]%25,6),round(t[5]%25,6))
    groups.setdefault(key,[]).append(frame)
for index,(key,frames) in enumerate(groups.items()):
    left=min(r['transform'][2] for r in frames);top=max(r['transform'][5] for r in frames)
    right=max(r['transform'][2]+r['shape'][1]*25 for r in frames);bottom=min(r['transform'][5]-r['shape'][0]*25 for r in frames)
    shape=(round((top-bottom)/25),round((right-left)/25));assert np.prod(shape)<16000000
    admitted=np.zeros(shape,bool)
    for r in frames:
        assert sha(R/r['mask_path'])==r['mask_sha256']
        with np.load(R/r['mask_path']) as f:m=f[r['mask_key']]
        y=(top-r['transform'][5])/25;x=(r['transform'][2]-left)/25;assert y==int(y) and x==int(x)
        view=admitted[int(y):int(y)+m.shape[0],int(x):int(x)+m.shape[1]];assert not (view&m).any();view|=m
    safe=binary_erosion(admitted,np.ones((5,5),bool))
    phases=[dict(phase_yx=[dy,dx],centres=int(safe[dy::2,dx::2].sum()),nominal_target_area_km2=int(safe[dy::2,dx::2].sum())*.0025) for dy in (0,1) for dx in (0,1)]
    # Optimistic continuous physical footprint envelope for v128 quarter-turns.
    # Safe centres are nearest-neighbour cells of width 25 m. A target <=50 m
    # wide expands that domain by <=25 m per axis. One source-cell dilation
    # therefore bounds every consumed height-cell footprint, ignoring all
    # packing/core/derivative and reuse losses. The actual fine geometry is
    # checked below; row-dependent x shear is bounded separately, not assumed.
    envelope=binary_dilation(safe,np.ones((3,3),bool))&admitted
    labs,n=label(safe,np.ones((3,3),bool));sizes=np.bincount(labs.ravel())[1:]
    p=O/(str(index)+'_support.npz');np.savez_compressed(p,admitted=admitted,observed_safe=safe,axis_aligned_50m_envelope=envelope)
    rows.append(dict(source_id=key[0],frames=[r['frame_id'] for r in frames],shape=list(shape),transform=[25,0,left,0,-25,top],crs_wkt=key[1],admitted_km2=int(admitted.sum())/1600,observed_safe_centre_area_km2=int(safe.sum())/1600,axis_aligned_50m_envelope_km2=int(envelope.sum())/1600,components=int(n),largest_safe_component_km2=float(sizes.max())/1600 if n else 0,nominal_50m_phases=phases,payload=str(p.relative_to(R)),sha256=sha(p)))
support=B/'unit1_50m_support_20261111/out';receipt=read(support/'READBACK.json');assert sha(support/'read_support.npz')==receipt['payload_sha256']
geom=G.sheet_geom('lp',frame=receipt['frame']);lat,_=geom.latlon(np.arange(receipt['frame']['H']),np.zeros(receipt['frame']['H']));dy,dx=geom.nt.step_km(lat);dx=np.broadcast_to(dx,lat.shape)*1000;dy=float(np.max(np.asarray(dy)))*1000
with np.load(support/'read_support.npz') as f:locator=f['native_basin_locator'];protected=int(f['authored_protected'].sum());water=int(f['water'].sum())
target=dict(shape=list(locator.shape),locator_cells=int(locator.sum()),locator_area_km2=float(np.sum(locator.sum(axis=1)*dx*dy)/1e6),full_frame_area_km2=float(np.sum(dx)*dy*locator.shape[1]/1e6),east_step_range_m=[float(dx.min()),float(dx.max())],north_step_m=dy,maximum_adjacent_row_east_step_change_m=float(np.abs(np.diff(dx)).max()),authored_protected_cells=protected,water_cells=water,receiving_shore_registration_verified=receipt['receiving_shore_registration_verified'])
result=dict(status='REGISTERED_CAPACITY_DIAGNOSTIC_NOT_ARRANGEMENT',approval_sha256=sha(approval_path),producer='v3_new_world/modeling/scripts/l3_plains_stage_v128.py',producer_sha256=sha(R/'v3_new_world/modeling/scripts/l3_plains_stage_v128.py'),groups=rows,target=target,admitted_km2=sum(r['admitted_km2'] for r in rows),observed_safe_centre_area_km2=sum(r['observed_safe_centre_area_km2'] for r in rows),nominal_best_50m_phase_area_km2=sum(max(p['nominal_target_area_km2'] for p in r['nominal_50m_phases']) for r in rows),axis_aligned_50m_envelope_km2=sum(r['axis_aligned_50m_envelope_km2'] for r in rows),source_use_note='v128 distinct-unit refusal checks reference_id and branch label only; repeated surrounding source support is measured but not rejected.',layouts=0,terrain_attempts=0,limitations=['Separate CRS frames are not resampled or fused.','5x5 safe-centre and nominal-phase areas are sampler-specific, not revised admissions or exhaustive packing.','The axis-aligned envelope ignores row-dependent target-cell shear; verify an independent conservative bound before using it as a coverage impossibility proof.','Complete branch selection, target footprint coverage, physical single-use and adaptation are unproven.'])
assert abs(result['admitted_km2']-approval['admitted_area_km2'])<1e-9
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k not in ('groups','limitations')}))
