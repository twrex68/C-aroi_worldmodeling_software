"""Small read-only algorithm probes for the detail proposal review.

Executes AST-extracted production function bodies without @njit decorators on tiny
arrays in bundled NumPy. This tests algorithm semantics, NOT Numba compilation,
production performance, or the full terrain. Sources are hashed and never edited.
"""
import ast
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / 'v3_new_world/modeling/scripts'
OUT = ROOT / 'ChatGPT/physical_model/outputs/reference_detail_review_20260920_01'
engine_path = SCRIPTS / 'cearoi_erosion_v2.py'
engine_text = engine_path.read_text(encoding='utf-8')
names = {'_heap_push', '_heap_pop', 'fill_and_route', 'route_sediment', 'diffuse_nonlinear'}
tree = ast.parse(engine_text)
nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
for node in nodes:
    node.decorator_list = []
ns = dict(np=np, D8_DY=np.array([-1,-1,-1,0,0,1,1,1]),
          D8_DX=np.array([-1,0,1,-1,1,-1,0,1]))
exec(compile(ast.Module(body=nodes, type_ignores=[]), str(engine_path), 'exec'), ns)

# The flood parent is not necessarily the steepest D8 neighbour.
z = np.full((3,3), 50.0)
z[1,1] = 10.0
z[0,1] = 0.0
z[0,0] = -1.0
outlets = np.ones((3,3), bool)
outlets[1,1] = False
df = np.array([np.sqrt(2),1,np.sqrt(2),1,1,np.sqrt(2),1,np.sqrt(2)])
zf, recv, order = ns['fill_and_route'](z, outlets, 1e-4, df)
routing = dict(center_receiver=int(recv[4]), steepest_receiver=1,
               selected_drop_per_grid_step=11/np.sqrt(2), steepest_drop_per_grid_step=10.0)

# A receiver deposits after its donor and can rise above it despite the outgoing cap.
zs = np.array([30.0,29.0,0.0])
budget = ns['route_sediment'](np.array([2,1,0]), np.array([1,2,-1]), zs,
    np.array([1.0,2.0,3.0]), np.ones(3), np.full(3,1000.0),
    np.zeros(3, bool), np.array([100.0,0.0,0.0]), 1e-9, .5, 1.0, .15)
deposition = dict(initial_z=[30,29,0], final_z=zs.tolist(),
                  receiver_above_donor_m=float(zs[1]-zs[0]),
                  deposited=float(budget[0]), exported=float(budget[1]),
                  fluvial_balance_error=float(100-budget[0]-budget[1]))

# Current pilot diffusion params are unsafe if copied unchanged to a finer tile.
zfine = np.zeros((5,5)); zfine[2,2] = 10.0
fine = ns['diffuse_nonlinear'](zfine.copy(), np.zeros(25, bool),
                             250.0,250.0,2.4,1.0,600000.0,8)
stability = dict(spacing_m=250, initial_min=0, initial_max=10,
                 final_min=float(fine.min()), final_max=float(fine.max()),
                 D_dt_sub_dx2=2.4*600000/8/250**2,
                 note='Prospective reuse counterexample, not a claim the 2 km pilot exploded')

# Pairwise height conservation does not imply volume conservation at unequal area.
za = np.array([[10.0,0.0]])
ar = np.array([[1.0,2.0]])
after = ns['diffuse_nonlinear'](za.copy(), np.zeros(2,bool), 100.0,100.0,
                              1.0,1.0,100.0,1)
volume = dict(areas_km2=ar.tolist(), initial_z=za.tolist(), final_z=after.tolist(),
              height_sum_change=float((after-za).sum()),
              weighted_volume_change_m_km2=float(((after-za)*ar).sum()))

# Production transform class alone has no scipy dependency.
gp = SCRIPTS / 'cearoi_native_geom_v1.py'
gt = ast.parse(gp.read_text(encoding='utf-8'))
klass = next(n for n in gt.body if isinstance(n, ast.ClassDef) and n.name=='NativeTransform')
gns = dict(np=np, M=SimpleNamespace(WORLD_LAT_MAX=84.375, KM_PER_DEG=2*np.pi*10509/360))
exec(compile(ast.Module(body=[klass],type_ignores=[]),str(gp),'exec'),gns)
tp = ROOT / 'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
transform = gns['NativeTransform'](json.loads(tp.read_text(encoding='utf-8')))
H,W = map(int, transform.source)
sample_y = np.array([0,(H-1)/2,H-1])
sample_x = np.full(3,(W-1)/2)
lat = transform.latlon(sample_y,sample_x)[0]
sy,sx = transform.step_km(lat)
area = transform.cell_area_km2(lat)
geometry = dict(source_shape=[H,W], sample='top/middle/bottom sheet frame, not land-only',
                latitude_deg=lat.tolist(), y_step_km=np.asarray(sy).tolist(),
                x_step_km=np.asarray(sx).tolist(), cell_area_km2=np.asarray(area).tolist(),
                pilot_scalar_area_km2=float(area[1]))

pilot_dir = ROOT / 'v3_new_world/modeling/intermediates/rf1/erosion_lp_pilot_20260920_v1'
pilot = json.loads((pilot_dir/'lp_pilot_report.json').read_text(encoding='utf-8'))
steps=pilot['engine_steps']
total_ero=sum(s['eroded_m_km2'] for s in steps)
total_dep=sum(s['deposited'] for s in steps)
records=json.loads((pilot_dir/'lp_pilot_components.json').read_text(encoding='utf-8'))
summary=dict(crest=pilot['crest_diagnostic'], timings=pilot['timings'],
             redeposited_fraction=total_dep/total_ero,
             components=len(records),
             components_physical_crest_drop_above_12pct=sum(r['physical_frac']>.12 for r in records),
             note='component fractions use component maxima; distinct from fixed-window site diagnostic')

source_paths=[engine_path, gp, tp,
 ROOT/'CEAROI_TERRAIN_DETAIL_PROPOSAL_2026-09-20.md',
 ROOT/'CEAROI_CURRENT_STATE_MANIFEST.md',
 ROOT/'AUTHOR_RULINGS_2026-09-20_R28.md',
 SCRIPTS/'l3_erosion_pilot_lp_v1.py',
 SCRIPTS/'test_cearoi_erosion_v2.py',
 SCRIPTS/'l3_heights_v13_v1.py',
 ROOT/'v3_new_world/modeling/derivations/20_erosion_v2_engine.md',
 ROOT/'v3_new_world/CEAROI_L3_LESSONS_LEARNED.md',
 pilot_dir/'lp_pilot_report.json',pilot_dir/'lp_pilot_components.json']
hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in source_paths}
report=dict(method=__doc__,routing=routing,deposition=deposition,
            fine_grid_stability=stability,unequal_area_diffusion=volume,
            lp_geometry=geometry,pilot_summary=summary,source_sha256=hashes)
with (OUT/'engine_review_probes_v1.json').open('x',encoding='utf-8') as f:
    json.dump(report,f,indent=2)
print(json.dumps({k:v for k,v in report.items() if k!='source_sha256'},indent=2))
