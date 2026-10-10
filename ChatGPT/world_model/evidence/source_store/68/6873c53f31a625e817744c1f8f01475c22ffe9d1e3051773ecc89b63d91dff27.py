"""Bounded read-only reproduction of the October 10 consulting area/mask checks.

This is a Cëaroi review adapter, not a new production area operator. It never
loads a whole mask/area grid, launches terrain, or changes the reference API.
"""
import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import importlib.metadata
import math
import os
from pathlib import Path
import random
import shutil
import sys
import time
import traceback
import zipfile

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / "ChatGPT/world_model"
sys.path.insert(0, str(PACKAGE.parent))
from world_model.contracts import GridSpec, WorldSpec
from world_model.cell_area import AreaLimits, finite_cell_area, degree_cell_frame_from_world_pixels
from world_model.registration import NativeRegistrationChain, FittedSouthPolarGrid
from world_model.provenance import snapshot_source, snapshot_config
from world_model.safe_io import file_identity, load_json, write_new_json
from world_model.supervisor import JobLimits, directory_usage
from world_model.windows_job import ExclusiveRunLock, WindowsJob

PROFILE = PACKAGE / "profiles/cearoi_registration_reference_v1.json"
RF = ROOT / "v3_new_world/modeling/intermediates/rf1"
SLUGS = tuple(k for k, v in load_json(PROFILE)["references"].items() if v["kind"] == "continuous_chain")


def worker(report):
    import numpy as np
    sys.path.insert(0, str(ROOT / "v3_new_world/modeling/scripts"))
    import cearoi_sheet_geom_v2 as legacy
    w = WorldSpec.from_dict(load_json(PACKAGE / "profiles/cearoi_v1.json"))
    refs = load_json(PROFILE)
    limits = AreaLimits(32, 1e-5, 1e-12, 256)
    rows, errors = [], []
    native_samples, polar_samples = [], []
    for slug in SLUGS:
        ref = refs["references"][slug]
        old = legacy.sheet_geom(slug)
        shape = tuple(ref["shape"])
        grid = GridSpec("native-"+slug, w.world_id, shape, "geographic_degrees", ref["registration_asset_id"], "center")
        b = refs["world_bounds_deg"]
        frame = degree_cell_frame_from_world_pixels(NativeRegistrationChain.from_dict(ref["metadata"]).world_pixels(grid),
            world_shape=tuple(ref["metadata"]["world_shape"]), north_deg=b["north"], south_deg=b["south"], west_deg=b["west"], east_deg=b["east"])
        t = frame.transform
        rad = math.pi/180
        exact_factor = float(np.sinc(t[4]/360)*np.sinc(t[5]/360))
        # Relative to exact area, midpoint error is 1/factor - 1 (not 1-factor).
        midpoint_error = 1/exact_factor - 1
        determinant = abs(t[1]*t[5]-t[2]*t[4])
        base = w.planet.radius_m**2 * rad**2 * determinant * exact_factor / 1e6
        rng = random.Random(20261010)
        for _ in range(24):
            r, c = rng.randrange(shape[0]//4, 3*shape[0]//4), rng.randrange(shape[1]//4, 3*shape[1]//4)
            reference = finite_cell_area(frame, r, c, world=w, limits=limits)
            phi = t[3]+t[4]*c+t[5]*r
            fast = base*math.cos(phi*rad)*1e6
            original = float(old.area_km2(float(r), float(c)))*1e6
            native_samples.append(dict(slug=slug,row=r,column=c,reference=reference,
                fast_area_m2=fast,fast_inside_reference_enclosure=reference['lower_bound_m2']<=fast<=reference['upper_bound_m2'],
                fast_relative_difference=abs(fast-reference["area_m2"])/reference["area_m2"],
                legacy_relative_difference=abs(original-reference["area_m2"])/reference["area_m2"]))
        partition = RF / f"partition_20260924_v17b_{slug}/{slug}_partition.npz"
        land_area = coast_area = 0.
        land_count = beyond90 = beyond_frame = 0
        corner_land = top_land = corner_block_land = None
        start = time.perf_counter()
        with zipfile.ZipFile(partition) as archive, archive.open("land_final.npy") as stream:
            version = np.lib.format.read_magic(stream)
            if version == (1, 0): hshape, fortran, dtype = np.lib.format.read_array_header_1_0(stream)
            elif version == (2, 0): hshape, fortran, dtype = np.lib.format.read_array_header_2_0(stream)
            else: raise ValueError("Unsupported mask header")
            if tuple(hshape) != shape or fortran or dtype != np.dtype('bool'): raise ValueError("Wrong mask shape/type/order")
            H, W = shape
            def take(n):
                data = stream.read(n*W)
                if len(data) != n*W: raise ValueError("Truncated mask")
                block = np.frombuffer(data,dtype=np.uint8).reshape(n,W)
                if np.any(block>1): raise ValueError("Nonboolean mask payload")
                return block.astype(bool)
            previous = None
            pending = take(1)
            x = np.arange(W,dtype=np.float64)[None,:]
            half = (abs(t[4])+abs(t[5]))/2
            for y0 in range(0,H,64):
                n = min(64,H-y0)
                land = np.concatenate((pending,take(n-1)),axis=0) if n>1 else pending
                pending = take(1) if y0+n<H else None
                phi = t[3]+t[4]*x+t[5]*np.arange(y0,y0+n,dtype=np.float64)[:,None]
                ext = np.abs(phi)+half
                count = int(land.sum())
                land_count += count
                beyond90 += int(np.count_nonzero(land & (ext>90)))
                beyond_frame += int(np.count_nonzero(land & (ext>84.375)))
                edge = np.zeros_like(land)
                edge[1:] |= ~land[:-1]; edge[:-1] |= ~land[1:]
                if previous is not None: edge[0] |= ~previous
                if pending is not None: edge[-1] |= ~pending[0]
                edge[:,1:] |= ~land[:,:-1]; edge[:,:-1] |= ~land[:,1:]
                area = base*np.cos(phi*rad)
                land_area += float(np.sum(area,where=land,dtype=np.float64))
                coast_area += float(np.sum(area,where=land & edge,dtype=np.float64))
                if slug=='kethara' and y0==0:
                    corner_land = bool(land[0,8155]); top_land = int(land[0].sum()); corner_block_land = int(land[:50,-50:].sum())
                previous = land[-1].copy()
            if stream.read(1): raise ValueError("Extra mask payload")  # also reaches ZIP CRC check
        rows.append(dict(slug=slug,shape=list(shape),partition=str(partition.relative_to(ROOT)),partition_identity=file_identity(partition),
            land_cells=land_count,land_footprints_beyond_90=beyond90,land_footprints_beyond_84_375=beyond_frame,
            midpoint_relative_error=midpoint_error,land_area_km2=land_area,inner_four_neighbor_boundary_area_km2=coast_area,
            inner_boundary_share=coast_area/land_area,kethara_corner_land=corner_land,kethara_top_row_land=top_land,
            kethara_50px_corner_land=corner_block_land,seconds=time.perf_counter()-start))
    ref = refs['references']['polnaria']; fit = ref['metadata']['fitted']
    grid = GridSpec('native-polnaria',w.world_id,tuple(ref['shape']),'fitted_south_polar',ref['registration_asset_id'],'center')
    polar = FittedSouthPolarGrid(grid,w.planet.radius_m,tuple(fit['center_xy']),fit['px_per_deg_colat'],fit['lon_rotation_deg'],fit['lon_flipped'],refs['polar_supported_colat_deg'])
    old = legacy.sheet_geom('polnaria')
    rng = random.Random(20261010)
    for r,c in [(4097,4032),(4098,4032)]+[(rng.randrange(1024,7168),rng.randrange(1024,7168)) for _ in range(22)]:
        exact = finite_cell_area(polar,r,c,world=w,limits=limits)
        value = float(old.area_km2(float(r),float(c)))*1e6
        polar_samples.append(dict(row=r,column=c,reference=exact,legacy_relative_difference=abs(value-exact['area_m2'])/exact['area_m2']))
    # Measure a whole native *calculation/reduction*, not allocation of a 534 MB grid.
    ref = refs['references']['kethara']; H,W = ref['shape']
    chain = NativeRegistrationChain.from_dict(ref['metadata'])
    grid = GridSpec('bench',w.world_id,(H,W),'geographic_degrees',ref['registration_asset_id'],'center')
    frame = degree_cell_frame_from_world_pixels(chain.world_pixels(grid),world_shape=tuple(ref['metadata']['world_shape']),
        north_deg=b['north'],south_deg=b['south'],west_deg=b['west'],east_deg=b['east'])
    t = frame.transform
    factor = w.planet.radius_m**2*rad**2*abs(t[1]*t[5]-t[2]*t[4])*np.sinc(t[4]/360)*np.sinc(t[5]/360)
    start = time.perf_counter(); total = 0.; evaluated = 0; unsupported = 0
    for y0 in range(0,H,64):
        phi = t[3]+t[4]*np.arange(W,dtype=np.float64)[None,:]+t[5]*np.arange(y0,min(H,y0+64),dtype=np.float64)[:,None]
        valid = np.abs(phi)+(abs(t[4])+abs(t[5]))/2<=90
        total += float(np.sum(factor*np.cos(phi*rad),where=valid,dtype=np.float64))
        evaluated += int(phi.size); unsupported += int(np.count_nonzero(~valid))
    benchmark=dict(evaluated_cells=evaluated,unsupported_ocean_canvas_cells=unsupported,seconds=time.perf_counter()-start,
        supported_canvas_sum_m2=total,mode='64-row vector calculation and reduction; no whole-grid array output')
    if any(v['land_footprints_beyond_90'] for v in rows): errors.append('Native land crosses a pole')
    if any(not v['fast_inside_reference_enclosure'] and v['fast_relative_difference']>1e-12 for v in native_samples):
        errors.append('Fast affine value outside enclosure and exceeds 1e-12')
    if max(v['legacy_relative_difference'] for v in native_samples)>3e-9: errors.append('Legacy native comparison exceeds 3e-9')
    if max(v['legacy_relative_difference'] for v in polar_samples)>1e-8: errors.append('Selected polar midpoint difference exceeds 1e-8')
    # Separate fast sphere/cap check; degree-affine raster edge semantics.
    R2=w.planet.radius_m**2
    latitude=np.radians(90-(np.arange(6)+.5)*30)
    bands=R2*math.radians(30)*math.radians(30)*np.cos(latitude)*np.sinc(30/360)
    sphere=float(np.sum(bands)*12)
    cap=float(bands[0]*12)
    closure=dict(sphere_relative_error=abs(sphere-4*math.pi*R2)/(4*math.pi*R2),
        cap_relative_error=abs(cap-2*math.pi*R2*(1-math.sin(math.radians(60))))/(2*math.pi*R2*(1-math.sin(math.radians(60)))))
    if max(closure.values())>1e-12: errors.append('Fast sphere/cap closure exceeds 1e-12')
    write_new_json(report,dict(schema='consulting-independent-worker-v1',passed=not errors,errors=errors,numpy=np.__version__,
        native_samples=native_samples,polar_samples=polar_samples,masks=rows,benchmark=benchmark,fast_sphere_cap_closure=closure,
        boundary_meaning='inner 4-neighbor mask edge diagnostic; not a certified half-cell coastline uncertainty',
        polar_scope='24 selected footprint comparisons; no global finite-area bound or polar land-mask scan',
        rerun_scope='No terrain/climate rerun justified by these selected area errors alone'))
    return int(bool(errors))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--report',type=Path,required=True); p.add_argument('--policy',type=Path,required=True)
    p.add_argument('--worker',action='store_true',help=argparse.SUPPRESS)
    args=p.parse_args()
    if args.report.exists(): p.error('Use fresh evidence name')
    if args.worker:
        try: return worker(args.report)
        except Exception:
            write_new_json(args.report,dict(passed=False,error=traceback.format_exc()))
            return 1
    policy=load_json(args.policy); limits=asdict(JobLimits(**policy['limits']))
    if policy['serial_jobs'] is not True or policy['automatic_retry'] is not False or limits['max_attempts']!=1: p.error('Serial no-retry policy required')
    report=args.report.resolve(); work=report.with_suffix('.work'); work.mkdir(parents=True,exist_ok=False)
    refs=load_json(PROFILE)
    sources=[Path(__file__)]+sorted(PACKAGE.glob('*.py'))+[ROOT/'v3_new_world/modeling/scripts'/s for s in ('cearoi_sheet_geom_v2.py','cearoi_native_geom_v1.py','cearoi_metric_v1.py')]
    configs=[PROFILE,args.policy.resolve(),PACKAGE/'profiles/cearoi_v1.json']
    original=[ROOT/r['original']['path'] for r in refs['references'].values()]
    masks=[RF/f'partition_20260924_v17b_{s}/{s}_partition.npz' for s in SLUGS]
    consulting=sorted((ROOT/'consulting - claude').glob('2026-10-10*.md'))+sorted((ROOT/'consulting - claude/2026-10-10_checks').glob('*'))
    paths=sources+configs+original+masks+consulting
    identities=[dict(path=str(path.relative_to(ROOT)),**file_identity(path)) for path in paths]
    snapshots=[snapshot_source(path,PACKAGE/'evidence/source_store') for path in sources]
    snapshots += [snapshot_config(path,PACKAGE/'evidence/config_store') for path in configs]
    for slug,ref in refs['references'].items():
        if file_identity(ROOT/ref['original']['path'])!={k:ref['original'][k] for k in ('sha256','bytes')}: p.error('Registration identity changed: '+slug)
    runtime=dict(python=sys.version,executable=file_identity(Path(sys.executable)),numpy_version=importlib.metadata.version('numpy'))
    argv=[sys.executable,'-B',str(Path(__file__).resolve()),'--worker','--report',str(work/'worker.json'),'--policy',str(args.policy.resolve())]
    env={k:v for k,v in os.environ.items() if k.upper() not in {'PYTHONPATH','PYTHONHOME','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'}}
    env.update(PYTHONNOUSERSITE='1',PYTHONHASHSEED='0',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
    write_new_json(work/'start.json',dict(argv=argv,identities=identities,snapshots=snapshots,limits=limits,runtime=runtime))
    reason=None; started=time.perf_counter()
    with ExclusiveRunLock(PACKAGE/'evidence/host_serial.lock'), WindowsJob(memory_bytes=limits['memory_bytes'],process_limit=limits['process_limit'],cpu_count=limits['cpu_count']) as job:
        job.start(argv,cwd=ROOT,environment=env)
        while True:
            accounting=job.accounting(); code=job.exit_code()
            if code is not None and accounting['active_processes']==0: break
            if time.perf_counter()-started>limits['wall_seconds']: reason='Wall budget exceeded'
            elif directory_usage(work,max_files=limits['max_files'])>limits['output_bytes']: reason='Output budget exceeded'
            elif shutil.disk_usage(work).free<limits['min_free_bytes']: reason='Free disk floor exceeded'
            if reason: job.terminate(); break
            time.sleep(limits['poll_seconds'])
        if reason: job.wait_stopped(seconds=5)
        accounting=job.accounting(); code=job.exit_code()
    changed=[r['path'] for r in identities if file_identity(ROOT/r['path'])!={k:r[k] for k in ('sha256','bytes')}]
    result=load_json(work/'worker.json') if (work/'worker.json').exists() else None
    passed=code==0 and not reason and not changed and accounting['active_processes']==0 and result and result.get('passed') is True
    write_new_json(report,dict(schema='bounded-consulting-review-v1',written_utc=datetime.now(timezone.utc).isoformat(),passed=bool(passed),
        exit_code=code,reason=reason,accounting=accounting,seconds=time.perf_counter()-started,limits=limits,identities=identities,
        changed_during_review=changed,runtime=runtime,worker=str((work/'worker.json').relative_to(ROOT)),result=result,
        scope='Read-only area comparisons and ten exact-mask scans; no model operator migration, forcing adoption or new terrain'))
    print(dict(passed=bool(passed),exit_code=code,reason=reason,seconds=time.perf_counter()-started,active=accounting['active_processes']))
    return 0 if passed else 1


if __name__=='__main__': raise SystemExit(main())
