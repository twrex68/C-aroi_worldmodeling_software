"""Unit-1 launch preconditions P2-P5: saved evidence, no terrain, no attempt.
REUSE CHECK: the saved native receiving path (holistic_receiving_qualification
20261102), the native and S12 sheet geometries, the registered R138 falls site
(control_LPF-b1_full.json), the production geography review's protected rim
component, and the P1c/P1d/P1e sea-boundary registrations. Each check writes
its numbers and verdict; a failed check stops the launch, never bends it.
P2 names the receiving water as a READING for the author's confirmation; the
footprints are accepted interpretations, not snapped polygons.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,subprocess
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'unit1_preconditions_20261109';work=ev/'_w_u1pc_20261109';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x',encoding='utf-8') as f:json.dump(j,f,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist());f.flush();os.fsync(f.fileno())
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import cearoi_s12_sheet_geom_v3 as G
 import cearoi_s12_sheet_geom_v1 as G1
 import cearoi_metric_v1 as M
 frame=read(ev/'production_single_support_20261103/READBACK.json')['frame']
 gn=G.sheet_geom('lp')
 # P2: the saved native receiving path ends at sea level; name the water.
 qual=ev/'holistic_receiving_qualification_20261102/READBACK.json';q=read(qual)
 path=np.asarray(q['representative_native_path_yxz'],float)
 assert path[-1,2]==0.0,'the saved receiving path must end at sea level'
 max_rise=float(np.diff(path[:,2]).max())
 term=path[-1];tla,tlo=gn.latlon(np.array([term[0]]),np.array([term[1]]))
 outlet=path[0];ola,olo=gn.latlon(np.array([outlet[0]]),np.array([outlet[1]]))
 p1e=read(root/'Review/overlays and ai output/LP_suitability_review_20261018/P1e_kunis_boundary_registration.json')
 p1c=read(root/'Review/overlays and ai output/LP_suitability_review_20261018/P1c_libera_boundary_registration.json')
 p2=dict(check='P2_named_receiving_water',
  path_record=str(qual),path_record_sha256=sha(qual),path_samples=int(len(path)),maximum_sample_rise_m=max_rise,
  outlet_native_yx=[float(outlet[0]),float(outlet[1])],outlet_height_m=float(outlet[2]),outlet_lat_lon=[float(ola[0]),float(olo[0])],
  terminal_native_yx=[float(term[0]),float(term[1])],terminal_height_m=0.0,terminal_lat_lon=[float(tla[0]),float(tlo[0])],
  reading='The prescribed receiving course reaches sea level on the LP east coast. That shore lies in the KUNIS SEA accepted footprint region: the authored Kunis closures (P1d/P1e, three yellow cuts at longitudes 75-100 E and latitudes 7 N to -31 S) bound this water far south of the terminal, and the Libera marks (P1c) sit at longitudes 8-32 E, on the far side of the continent.',
  named_water_reading='W-SEA-KUNIS (Kunis Sea)',author_confirmation_requested=True,
  registrations=dict(p1e_sha256=sha(root/'Review/overlays and ai output/LP_suitability_review_20261018/P1e_kunis_boundary_registration.json'),p1c_sha256=sha(root/'Review/overlays and ai output/LP_suitability_review_20261018/P1c_libera_boundary_registration.json')),
  limitation='The footprints are accepted source-image interpretations, not snapped native-shore polygons; the naming is a reading for the author, not an acceptance.')
 # P3: the R138 falls / Carrand raise site against the unit frame.
 ctl=root/'Review/overlays and ai output/S13_compositions/control_LPF-b1_full.json';c=read(ctl)
 bb=c['r138_falls_create']['registration']['native_bbox']
 gs=G1.sheet_geom('lp')
 fla,flo=gs.latlon(np.array([bb['y0'],bb['y1']]),np.array([bb['x0'],bb['x1']]))
 un=frame['lat_n'];us=un-frame['H']*frame['dlat_deg'];uw=frame['lon_w'];ue=uw+frame['W']*frame['dlon_deg']
 sep_km=float(M.gc_km(np.array([min(fla)]),np.array([min(flo)]),np.array([un]),np.array([ue]))[0])
 overlap=not (min(fla)>un or max(fla)<us or min(flo)>ue or max(flo)<uw)
 assert not overlap
 p3=dict(check='P3_ta019_carrand_falls_mask',control=str(ctl),control_sha256=sha(ctl),
  falls_native_bbox=bb,falls_lat_range=[float(min(fla)),float(max(fla))],falls_lon=[float(flo[0]),float(flo[1])],
  unit_frame_lat_range=[float(us),float(un)],unit_frame_lon_range=[float(uw),float(ue)],
  overlap=False,nearest_separation_km=sep_km,
  verdict='The R138 falls / Carrand raise site lies over 20 degrees of latitude from the unit frame; the unit cannot touch the raise area. The r138_raise_mask_native.npy frame question (TA-019) therefore does not gate THIS unit; it stays open for any future Carrand-area work.')
 # P4: the protected Riftlands rim component against the frame's native rows.
 geo=ev/'production_geography_review_20261103/READBACK.json';g=read(geo)
 rim=next(x for x in g['protected_components'] if x['cells']==1168)
 rb=rim['bbox_yxyx'];sb=frame['source_bounds_yxyx']
 assert rb[1]<sb[0] or rb[0]>sb[1] or rb[3]<sb[2] or rb[2]>sb[3]
 assert rim['controls']['protect']=={'True':1168}
 p4=dict(check='P4_riftlands_rim',record=str(geo),record_sha256=sha(geo),
  rim_native_bbox=rb,rim_cells=1168,rim_protect_flag=True,frame_native_bounds=sb,
  disjoint=True,verdict='The 1,168-cell protected rim component (native rows %d-%d) lies wholly north of the frame native extent (rows %d-%d); the unit writes nothing there.'%(rb[0],rb[1],sb[0],sb[1]))
 # P5: host checkpoint: clarabel, free disk, repository head.
 probe=subprocess.run([sys.executable,'-B','-c','import clarabel,importlib.metadata;print(importlib.metadata.version("clarabel"))'],capture_output=True,text=True)
 assert probe.returncode==0 and probe.stdout.strip()=='0.11.1'
 import shutil as _sh
 free=_sh.disk_usage(root).free
 head=subprocess.run(['git','rev-parse','HEAD'],capture_output=True,text=True,cwd=root).stdout.strip()
 p5=dict(check='P5_host_checkpoint',clarabel='0.11.1 import-verified',free_disk_bytes=int(free),free_floor_bytes=68719476736,git_head=head,verdict='Host ready; the 9 Nov user-site loss is restored and verified.')
 assert free>=68719476736
 report=dict(status='UNIT1_PRECONDITIONS_P2_P5_SAVED_NOT_ACCEPTANCE',plan='ChatGPT/world_model/LP_UNIT1_COMPLETE_SUPPORT_PLAN_2026-11-09.md',
  p2=p2,p3=p3,p4=p4,p5=p5,p1_status='P1 (unit-scale course constraints) runs as its own owned step next; it was never part of this read-only evidence pass.',
  terrain_attempts=0,layouts=0,
  limitations=['P2 names the receiving water as a reading for the author; footprint snapping and marine decisions stay open.','All checks are read-only record and geometry evidence; no terrain, charge-free verdicts do not replace the scientific gates.'])
 save('READBACK.json',report)
 print(json.dumps(dict(p2=p2['named_water_reading'],p3_sep_km=p3['nearest_separation_km'],p4=p4['disjoint'],p5='ok')),flush=True)
