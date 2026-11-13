# REUSE CHECK: opt-in native bindings only; see make_drainage_integrity_v8.py.
#!/usr/bin/env python3
# v7: optional selected post-fit closure; default v6 scientific path preserved.
"""
l3_drainage_integrity_v6.py -- v5 with an optional Stage C dry-shore floor
included in the breach/fill solver's lower bound. With no source markers, the
numerical path is v5.

l3_drainage_integrity_v5.py (2026-10-01, agent_K; Stage H) -- v4 with --h13 DIR (the record protection bits; unset =
v4's table by slug); every other sheet == v4.
l3_drainage_integrity_v4.py (2026-09-29, agent_J) -- v3 with the sheet geometry through cearoi_s12_sheet_geom_v1 (the window's
frame and the flood kernel's step vector from the adapter; the kernel gains an azeq branch), so Polnaria (the azeq sheet)
runs; the ten sheets == v3 bit-exact.

l3_drainage_integrity_v3.py -- v2 with caps by terrain: mountain barriers may be cut to --mountain-max-cut (800 m;
water gaps through ranges drain the deep intermontane basins), the trench limit 80 km, gorges > 150 m listed.

l3_drainage_integrity_v2.py -- the DRAINAGE-INTEGRITY stage after Stage F (the author's fidelity specification of
2026-09-25, point 8: "a network connected only after depression filling does not establish that the displayed terrain
contains its river valley ... correct artificial barriers or explicitly account for the sanctioned basin").

v1 (window test only, 2026-09-25) carved along the steepest-descent paths of the epsilon-filled surface with a 150 m cap
and a V widening. It left 1.76% of the land in closed depressions: the Riftlands floor, lake-margin basins dammed by the
locked R12 seal ring, and deep mountain basins; its widening touched no cell (the half-width never exceeded one cell).
v2 replaces the method.

    python l3_drainage_integrity_v2.py --slug lp --heights <npy> [--origin Y0 X0] --partition <dir> --out <new dir>

1. OUTLETS (base level, as in Stages C-F): the sea, fjords and lakes, the LP crater windows (the Riftlands aquifer
   windows, R80-2), and the window edge in a window run.
2. TINY PITS (depth <= PIT_FILL_M) are filled: noise, not landform.
3. SANCTIONED BASINS. Every remaining closed depression is labelled on the epsilon-filled surface.
   - A depression lying mostly (>= 50% of its cells) in the L8 Riftlands catchment (dest_kind 3) is a Riftlands floor
     sub-basin that drains underground to the aquifer (R80-2: "underground river/lake systems").
   - One lying mostly in an L8 endorheic catchment (dest_kind 2), or holding an L8 endorheic terminal cell, is an
     endorheic terminal basin.
   Each gets a sink at its lowest cell and is reported. Nothing is forced to the sea.
4. HYBRID BREACH-FILL FLOOD (a compiled priority flood on the raw surface, after Lindsay 2016's hybrid breaching). When
   the flood enters a cell lower than the cell it came from, the depression is resolved along the flood tree, the lowest
   route across the barrier, with the SMALLEST raise of the entry cell that keeps every cut within MAX_CUT_M of the
   original surface, above the land floor, and off locked cells. So the terrain is cut wherever the caps allow and filled
   only where they require it; the resolved path falls >= EPS_PER_KM toward its outlet. A trace needing a raise above
   MAX_FILL_M is abandoned: that depression stays a closed basin and is listed for review (it is never partly notched).
   LOCKED (never changed): water; authored channels (class 3); the record protections: passes, the Riftlands
   floor/rim/walls, the R23-3 cliff arcs and craters (the margin bit released, R91). The R12 lake SEAL RING (bit 1 on
   land) may be lowered, but only to 1 m above its lake's surface, so a river can enter its lake while the seal holds.
5. NO WIDENING. At 0.9-2.3 km cells, a breach of <= 150 m is already as wide as a natural gorge or wider: walls of
   25-35 deg give half-widths <= 0.3 km. The notch therefore stays one flood-path cell wide, and v1's V widening is
   dropped.
6. RESIDUALS. The result is re-filled. Every remaining depression is reported as sanctioned (inside a sanctioned
   basin) or unresolved (a trace was abandoned), with location, area, depth and volume.

Outputs:
- <slug>_elev_integrity.npy;
- <slug>_integrity_cut.npy (lowering, m) and <slug>_integrity_fill.npy (raising, m);
- <slug>_integrity_basins.npy (uint8: 1 Riftlands sub-basin, 2 endorheic basin, 3 unresolved);
- <slug>_integrity_sinks.npy (bool: the sanctioned sinks, for the routing QA);
- integrity.json and a plate.
"""
import argparse
import json
import time
from datetime import date
from pathlib import Path

import numpy as np
from numba import njit
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_erosion_v6 as E5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
import cearoi_s12_sheet_geom_v1 as SGEO     # v4: the sheet geometry adapter (the ten sheets' NativeTransform; Polnaria's azeq frame)
import cearoi_sheet_geom_v2 as SG
import l3_source_support_v1 as SOURCE
from cearoi_erosion_v4 import D8_DX, D8_DY, _heap_pop, _heap_push

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PIT_FILL_M, EPS_PER_KM, MAX_CUT_M, MAX_FILL_M, LAND_MIN_M, RING_MARGIN_M = 3.0, 0.001, 150.0, 150.0, 1.0, 1.0
MAX_BREACH_KM, CUT_LEN_MIN_M = 80.0, 2.0
MOUNTAIN_MAX_CUT_M, MOUNTAIN_CLS = 800.0, (4, 5, 6, 11)   # v3
SANCTION_FRAC = 0.5
P_LAKE, P_MARGIN = 1, 64
PATH_MAX = 4_000_000


@njit(cache=False)
def _step_m(y, x, dyi, dxi, geo):
    """Physical length (m) of the step (dyi, dxi) at native cell (y, x) of the window: the E4 frame
    col_y = (ns J00, ew J10), col_x = (ns J01, ew J11), ew = ew_eq cos(lat), lat affine in the SHEET indices.
    v4: geo[11] = the frame mode -- 0 the affine frame above (v3's arithmetic, unchanged); 1 the azeq sheet (Polnaria):
    geo = (cx, cy, px per deg colat, radial km, 0 x 5, y0w, x0w, 1); the step's radial / tangential components at the cell
    (the frame of l3_detail_sheets_v1.geom_from_azeq), tangential x sin(c)/c."""
    if geo.shape[0] > 11 and geo[11] == 1.0:
        py = (y + geo[9]) - geo[1]
        px = (x + geo[10]) - geo[0]
        r = max(np.sqrt(py * py + px * px), 1e-9)
        uy = py / r
        ux = px / r
        c = np.radians(r / geo[2])
        s = np.sin(c) / c if c > 1e-12 else 1.0
        rc = dyi * uy + dxi * ux
        tc = s * (dxi * uy - dyi * ux)
        return geo[3] * np.sqrt(rc * rc + tc * tc) * 1000.0
    J00, J01, J10, J11, ns, ew_eq, c0, cyl, cxl, y0w, x0w = geo[0], geo[1], geo[2], geo[3], geo[4], geo[5], geo[6], geo[7], geo[8], geo[9], geo[10]
    lat = c0 + cyl * (y + y0w) + cxl * (x + x0w)
    ew = ew_eq * np.cos(np.radians(lat))
    a = ns * (J00 * dyi + J01 * dxi)
    b = ew * (J10 * dyi + J11 * dxi)
    return np.sqrt(a * a + b * b) * 1000.0


@njit(cache=False)
def hybrid_flood(z, z0, outlet, locked, floorabs, H, W, geo, eps_per_m, max_cut, max_fill, max_breach_m, path, spath, repair_trigger=None, isolate_abandoned=False, barriers=None, adapt_grade=False, grade_floor=0.0):
    """z (flat float64) is modified in place. Returns (traces, raised entry cells, cut cells, abandoned, overlong)."""
    N = H * W
    visited = np.zeros(N, np.uint8)
    if barriers is not None:
        for i in range(N):
            if barriers[i]: visited[i] = 1
    back = np.full(N, -1, np.int32)
    hz = np.empty(N, np.float64)
    hi = np.empty(N, np.int32)
    n = 0
    for c in range(N):
        if outlet[c]:
            visited[c] = 1
            y = c // W
            x = c - y * W
            for d in range(8):
                yn = y + D8_DY[d]
                xn = x + D8_DX[d]
                if yn >= 0 and yn < H and xn >= 0 and xn < W and outlet[yn * W + xn] == 0:
                    n = _heap_push(hz, hi, n, z[c], c)
                    break
    n_trace = 0
    n_fill = 0
    n_cut = 0
    n_abandon = 0
    n_long = 0
    PM = path.size
    while n > 0:
        zc_, c, n = _heap_pop(hz, hi, n)
        yc = c // W
        xc = c - yc * W
        for d in range(8):
            yn = yc + D8_DY[d]
            xn = xc + D8_DX[d]
            if yn < 0 or yn >= H or xn < 0 or xn >= W:
                continue
            nb = yn * W + xn
            if visited[nb]:
                continue
            visited[nb] = 1
            back[nb] = c
            needs_repair = z[nb] < z[c]
            if adapt_grade:
                # Equal or sub-resolution positive drops can be raw pits after
                # retention. The existing grade floor already reserves four
                # ULPs; enforce it at entry as well as along a repaired trace.
                step = _step_m(yn, xn, yc-yn, xc-xn, geo)
                needs_repair = z[nb] <= z[c] + grade_floor * step
            if (repair_trigger is None or repair_trigger[nb]) and locked[nb] == 0 and needs_repair:
                n_trace += 1
                grade = eps_per_m
                if adapt_grade:
                    # The first lower endpoint on this existing flood route
                    # bounds the feasible physical grade. Retain half its drop
                    # as headroom, never fabricate a raise at the pit.
                    probe = c
                    last = nb
                    length = 0.0
                    found = False
                    while probe >= 0:
                        length += _step_m(last // W, last % W,
                            probe // W - last // W, probe % W - last % W, geo)
                        if z[probe] < z[nb]:
                            candidate_grade = min(eps_per_m, 0.5 * (z[nb] - z[probe]) / length)
                            if candidate_grade >= grade_floor:
                                grade = candidate_grade
                                found = True
                                break
                            # A shallow editable endpoint need not terminate
                            # the trace. Seek representable descent farther
                            # along this same route; fixed endpoints still stop.
                        if locked[probe] or outlet[probe]: break
                        last = probe
                        probe = back[probe]
                    if not found or grade < grade_floor:
                        n_abandon += 1
                        if isolate_abandoned: continue
                        n = _heap_push(hz, hi, n, z[nb], nb)
                        continue
                # the smallest feasible entry level L: walk the flood tree (non-increasing toward its outlet)
                lneed = z[nb]
                best = 1e300
                kbest = 0
                k = 0
                s = 0.0
                cut_len = 0.0
                prev = nb
                cur = c
                overlong = False
                while cur >= 0:
                    yp = prev // W
                    xp = prev - yp * W
                    yq = cur // W
                    xq = cur - yq * W
                    st = _step_m(yp, xp, yq - yp, xq - xp, geo)
                    s += st
                    lstop = z[cur] + grade * s
                    if lneed >= lstop:              # the path drops away naturally here
                        if lneed < best:
                            best = lneed
                            kbest = k
                        break
                    if locked[cur] != 0 or outlet[cur] != 0:   # cannot be cut: the entry must rise to pass it
                        if lstop < best:
                            best = lstop
                            kbest = k
                        break
                    if lstop < best:                # candidate: raise the entry until the walk stops here
                        best = lstop
                        kbest = k
                    if z[cur] - (lneed - grade * s) > 2.0:
                        cut_len += st
                        if cut_len > max_breach_m:  # a trench this long is not a breach: the entry must rise instead
                            break
                    lim = z0[cur] - max_cut
                    if floorabs[cur] > lim:
                        lim = floorabs[cur]
                    lcap = lim + grade * s
                    if lcap > lneed:
                        lneed = lcap
                    if lneed >= best:
                        break
                    if k >= PM:
                        overlong = True
                        break
                    path[k] = cur
                    spath[k] = s
                    k += 1
                    prev = cur
                    cur = back[cur]
                if overlong:
                    n_long += 1
                elif best - z[nb] > max_fill:
                    n_abandon += 1
                    # ALL terrain subclasses require 6-12 fine GIS/image
                    # references before and after shaping. A failed depression
                    # is not a qualified receiving branch. Optional isolation
                    # leaves its heights intact and lets other flood fronts
                    # reach unvisited upstream terrain. Actual D8/Dinf checks
                    # must still detect capture by the untouched low basin.
                    if isolate_abandoned:
                        continue
                else:
                    if best > z[nb]:
                        z[nb] = best
                        n_fill += 1
                    for j in range(kbest):
                        cc = path[j]
                        t = best - grade * spath[j]
                        if z[cc] > t:
                            z[cc] = t
                            n_cut += 1
            n = _heap_push(hz, hi, n, z[nb], nb)
    return n_trace, n_fill, n_cut, n_abandon, n_long


def fill_eps(z, seeds):
    H, W = z.shape
    return np.asarray(E5.fill_epsilon(z, np.ascontiguousarray(seeds), 1e-4, np.ones(8, np.float64), False)).reshape(H, W)



def repair_selected(a):
    """Local post-fit repair only; complete source feature and two-context proof.
    Trigger the inherited flood only at the selected connected closed basin.
    A repaired breach may join a downstream basin; repeat on that connected
    residual, always against the ORIGINAL height/cut/fill bounds. Do not infer
    whole-catchment acceptance from a local escape to the context boundary.
    """
    import hashlib,os
    import l3_mountain_lem_v63 as D
    import l3_drainage_integrity_v6 as PARENT
    def sha(path):
        h=hashlib.sha256()
        with Path(path).open('rb') as f:
            for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
        return h.hexdigest()
    out=Path(a.out)
    if out.exists() or not a.field or not a.raw_heights or not a.domain:
        raise SystemExit('REFUSED v7: fresh output, field, raw heights and domain required')
    before=np.load(a.heights,mmap_mode='r');raw=np.load(a.raw_heights,mmap_mode='r');dom=np.load(a.domain,mmap_mode='r')
    assert before.shape==raw.shape==dom.shape and before.dtype==np.float32
    sy,sx=a.repair_point;assert 0<=sy<before.shape[0] and 0<=sx<before.shape[1]
    field=Path(a.field)/f'{a.slug}_uplift_field.npz'
    with np.load(field) as f:
        cls=f['source_cls'];lake=f['source_lake_id'];prot=f['protect'];minimum=f['source_minimum_land_height_m'];ceiling=f['ceiling']
        fixed=f['source_fixed_bank']|f['source_selected_water']|f['source_valley_active']|f['outlets']
    labels,n=ndimage.label(cls==cls[sy,sx],np.ones((3,3),bool));ident=int(labels[sy,sx]);obj=ndimage.find_objects(labels)[ident-1]
    assert cls[sy,sx] in MOUNTAIN_CLS and a.repair_pad>1
    geometry=SGEO.sheet_geom(a.slug,*before.shape);runs=[];start=time.perf_counter()
    for pad in (a.repair_pad,2*a.repair_pad):
        y0=max(0,obj[0].start-pad);y1=min(before.shape[0],obj[0].stop+pad);x0=max(0,obj[1].start-pad);x1=min(before.shape[1],obj[1].stop+pad)
        sl=np.s_[y0:y1,x0:x1];base=np.asarray(before[sl],float);rr=np.asarray(raw[sl],float);H,W=base.shape;ly,lx=sy-y0,sx-x0
        edge=np.zeros(base.shape,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True;water=np.isin(cls[sl],(0,1,2))|(lake[sl]>0)
        seeds=edge|water;locked=prot[sl]|fixed[sl]|~dom[sl]|water|(cls[sl]==3)|edge
        region=np.ones(base.shape,bool);raw_depth=D._fill_from_edge(rr,region)-rr
        assert raw_depth[ly,lx]<.01,'Selected closure already exists in raw growth'
        cap=np.where(np.isin(cls[sl],MOUNTAIN_CLS),a.mountain_max_cut,a.max_cut)
        floor=np.maximum(np.minimum(base,LAND_MIN_M),base-cap);floor=np.where(np.isfinite(minimum[sl]),np.maximum(floor,minimum[sl]),floor)
        args=(base.ravel(),seeds.ravel().astype(np.uint8),locked.ravel().astype(np.uint8),floor.ravel(),H,W,geometry.kernel_params(y0,x0),EPS_PER_KM/1000,1e9,float(a.max_fill),a.max_breach_km*1000)
        if not runs:
            ptest=base.ravel().copy();ntest=base.ravel().copy();sz=min(H*W,PATH_MAX)
            rp=PARENT.hybrid_flood(ptest,*args,np.empty(sz,np.int32),np.empty(sz,float))
            rn=hybrid_flood(ntest,*args,np.empty(sz,np.int32),np.empty(sz,float))
            assert rp==rn and np.array_equal(ptest,ntest),'Disabled-trigger parent regression'
        current=base.copy();history=[]
        for iteration in range(H*W):
            if time.perf_counter()-start>120:raise RuntimeError('Selected repair time stop')
            dep=D._fill_from_edge(current,region)-current
            if dep[ly,lx]<.01:break
            lab,count=ndimage.label(dep>.01,np.ones((3,3),bool));trigger=lab==lab[ly,lx]
            assert not (trigger&edge).any(),'Selected basin reaches context boundary'
            previous=current.copy();sz=min(H*W,PATH_MAX)
            result=hybrid_flood(current.ravel(),*args,np.empty(sz,np.int32),np.empty(sz,float),trigger.ravel())
            current=current.astype(np.float32).astype(float);delta=current-base;changed=delta!=0
            assert not (changed&locked).any() and not (changed&edge).any()
            assert (delta<=a.max_fill+1e-3).all() and (current>=floor-1e-3).all()
            upper=np.where(np.isfinite(ceiling[sl]),np.maximum(base,ceiling[sl]),np.inf)
            assert (current[changed]<=upper[changed]+1e-3).all()
            history.append(dict(iteration=iteration,trigger_cells=int(trigger.sum()),kernel=[int(v) for v in result],changed=int(changed.sum())))
            if np.array_equal(previous,current):raise RuntimeError('Unresolved closure: no further bounded progress')
        dep=D._fill_from_edge(current,region)-current;assert dep[ly,lx]<.01
        yy,xx=np.where(current!=base);values=current[yy,xx].astype(np.float32);points=np.column_stack((yy+y0,xx+x0)).tolist()
        runs.append(dict(pad_cells=pad,bbox=[y0,x0,y1,x1],history=history,points=points,values=values.tolist(),before=base[yy,xx].tolist(),
            target_before_m=float(base[ly,lx]),target_after_m=float(current[ly,lx]),closure_after_m=float(dep[ly,lx]),
            initial_closure_m=float((D._fill_from_edge(base,region)-base)[ly,lx]),raw_closure_m=float(raw_depth[ly,lx])))
    assert runs[0]['points']==runs[1]['points'] and runs[0]['values']==runs[1]['values'],'Context-sensitive repair refused'
    q=runs[0];dy=np.array(q['points'],int);result=np.array(before,copy=True);result[dy[:,0],dy[:,1]]=np.array(q['values'],np.float32)
    out.mkdir();height=out/f'{a.slug}_elev_integrity.npy'
    D._publish_durable_v50(height,lambda f:np.save(f,result,allow_pickle=False))
    report=dict(producer=Path(__file__).name,mode='SELECTED_POSTFIT_CLOSURE_REVIEW',terrain_accepted=False,slug=a.slug,point=[sy,sx],
        input_sha256={str(Path(p).resolve()):sha(p) for p in (a.heights,a.raw_heights,a.domain,field)},output_sha256=sha(height),
        parameters=dict(max_fill_m=a.max_fill,max_cut_m=a.max_cut,mountain_max_cut_m=a.mountain_max_cut,max_breach_km=a.max_breach_km),
        runs=runs,changed_cells=len(q['points']),disabled_trigger_parent_bit_exact=True,two_contexts_bit_exact=True,seconds=time.perf_counter()-start,
        limitations='Repairs only the selected connected closure; not whole-sheet integrity, final catchment acceptance or erosion recalibration.')
    with (out/'integrity.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps({k:report[k] for k in ('mode','changed_cells','disabled_trigger_parent_bit_exact','two_contexts_bit_exact','seconds')}))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--native-source", action="store_true")
    ap.add_argument("--preserve-source-routes",action="store_true")
    ap.add_argument("--lem", help="Verified pass metadata")
    ap.add_argument("--no-plate", action="store_true")
    ap.add_argument("--heights", required=True)
    ap.add_argument("--origin", nargs=2, type=int, default=[0, 0])
    ap.add_argument("--partition", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--h13", default=None, help="v5: the heights-v13 folder holding <slug>_elev_v13_aux.npz; unset = v4's table by slug")
    ap.add_argument("--max-cut", type=float, default=MAX_CUT_M)
    ap.add_argument("--max-fill", type=float, default=MAX_FILL_M)
    ap.add_argument("--max-breach-km", type=float, default=MAX_BREACH_KM)
    ap.add_argument("--mountain-max-cut", type=float, default=MOUNTAIN_MAX_CUT_M, help="v3: cut cap on mountain-class cells (water gaps)")
    ap.add_argument("--field", default=None, help="Stage C dir: lock with its protect field (released features such as upland pass cols unlock)")
    ap.add_argument("--repair-point", nargs=2, type=int, help="v7: selected post-fit closure in full-sheet coordinates")
    ap.add_argument("--repair-pad", type=int, default=48)
    ap.add_argument("--raw-heights")
    ap.add_argument("--domain")
    a = ap.parse_args()
    if a.repair_point is not None:
        return repair_selected(a)
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    t0 = time.perf_counter()
    log = []

    def say(s_):
        print(s_, flush=True); log.append(f"{time.perf_counter() - t0:7.0f}s {s_}")
    z_in = np.load(a.heights)
    z0 = z_in.astype(np.float64)
    H, W = z0.shape
    y0w, x0w = a.origin
    sw = (slice(y0w, y0w + H), slice(x0w, x0w + W))
    P = np.load(RF / a.partition / f"{a.slug}_partition.npz")
    Hf, Wf = P["cls"].shape
    windowed = (H, W) != (Hf, Wf)
    cls, lake_id = P["cls"][sw], P["lake_id"][sw]
    native = None
    if a.native_source:
        if not a.field or not a.lem: raise ValueError("Native integrity needs field and pass metadata")
        import l3_source_support_v16 as NATIVE
        with np.load(Path(a.field)/f"{a.slug}_uplift_field.npz") as field:
            native=NATIVE.native_downstream_field(field,sw,z0)
            if a.preserve_source_routes:
                NATIVE.bind_native_routes(native,field,sw,z0,a.slug,(y0w,x0w))
            hard=native["water"]|native["island"]|field["outlets"][sw]|field["source_fixed_bank"][sw]|field["source_valley_active"][sw]
        if a.preserve_source_routes: hard |= native["route_support"]
        cls,lake_id=native["cls"],native["lake"]
        routes=Path(a.lem)/"pass_routes_v19.json"
        if routes.exists():
            for r in json.loads(routes.read_text(encoding="utf8")):
                yy,xx=np.asarray(r["y"])-y0w,np.asarray(r["x"])-x0w
                take=(yy>=0)&(yy<H)&(xx>=0)&(xx<W);hard[yy[take],xx[take]]=True
        frame=Path(a.lem)/"pass_frame_v19.npz"
        if frame.exists():
            with np.load(frame) as f:hard|=(f["crest"]|f["released"])[sw]
    water = np.isin(cls, (0, 1, 2)) | (lake_id > 0)
    if native is not None: water |= native["water"]
    land = ~water & (cls != 3)
    source_minimum = None
    source_water = None
    if a.field:
        with np.load(Path(a.field) / f"{a.slug}_uplift_field.npz") as source_field:
            source_minimum = SOURCE.minimum_from_field(source_field, sw)
            if source_minimum is not None:
                source_water = source_field["source_selected_water"][sw]
                if np.any(source_water & ~water) or np.any(np.isfinite(source_minimum) & water):
                    raise ValueError("Source water/dry-shore masks disagree with the partition")
                source_water_datum = source_field["z_start"][sw]
                if not np.array_equal(z0[source_water], source_water_datum[source_water]):
                    raise ValueError("Selected-water datum was lost before integrity")
                if np.any(z0[np.isfinite(source_minimum)] < source_minimum[np.isfinite(source_minimum)]):
                    raise ValueError("Dry-shore minimum was lost before integrity")
    h13 = Path(a.h13) if a.h13 else RF / {"polnaria": "heights_v13_20260920_v4", "ela_tarem": "heights_v13_20260921_v5"}.get(a.slug, "heights_v13_20260920_v3")   # v5
    bits = np.load(h13 / f"{a.slug}_elev_v13_aux.npz")["protect"][sw] & np.uint8(0xFF ^ P_MARGIN)   # R91: margin released
    ring = ((bits & P_LAKE) > 0) & ~water & (cls != 3)
    locked = water | (cls == 3) | (((bits & np.uint8(0xFF ^ P_LAKE)) > 0) & ~water)
    field_lock = None
    if a.field:
        # the stages' own protection (Stage C): its releases (the R91 margins, upland pass cols) are honoured; the lake
        # seal ring stays lowerable to its lake surface + RING_MARGIN_M
        fp = np.load(Path(a.field) / f"{a.slug}_uplift_field.npz")["protect"][sw]
        locked = water | (cls == 3) | (fp & ~ring & ~water)
        field_lock = Path(a.field).name
        del fp
    if native is not None:
        locked |= hard
        native["held"]=(native["held"]&~ring)|hard
    # ---- 1 outlets
    outlets = water.copy()
    if windowed:
        outlets[0, :] = outlets[-1, :] = outlets[:, 0] = outlets[:, -1] = True
    crater_px = 0
    if a.slug == "lp":
        for c in json.loads(SG.elev_path("lp").with_suffix(".json").read_text(encoding="utf-8"))["craters"]:
            a_, b_, c2, d_ = c["window"]
            a_, c2, b_, d_ = a_ - y0w, c2 - y0w, b_ - x0w, d_ - x0w
            if c2 >= 0 and d_ >= 0 and a_ < H and b_ < W:
                box = (slice(max(a_, 0), c2 + 1), slice(max(b_, 0), d_ + 1))
                crater_px += int((~outlets[box]).sum())
                outlets[box] = True
    # ---- geometry
    nt = SGEO.sheet_geom(a.slug, Hf, Wf)     # v4: the adapter (the ten sheets: v3's NativeTransform arithmetic; Polnaria: azeq)
    geo = nt.kernel_params(y0w, x0w)         # v4: the ten sheets: v3's 11 values + the mode 0; azeq: its parameters + the mode 1
    geom = nt.geom_grid(np.arange(y0w, y0w + H, dtype=np.float64), np.arange(x0w, x0w + W, dtype=np.float64))
    area = np.asarray(geom["area_km2"], np.float64)
    step_y = np.hypot(geom["gyy"], geom["gxy"]); step_x = np.hypot(geom["gyx"], geom["gxx"])
    del geom
    land_km2 = float(area[land].sum())
    # ---- floors: the land floor, the seal ring's lake-level floor; the Riftlands catchment may lie below sea level
    l8 = np.load(RF / f"l8_routing_20260924_v16_p2d_{a.slug}/{a.slug}_l8.npz", mmap_mode="r")
    dk = np.asarray(l8["dest_kind"][sw])
    rcvF = np.asarray(l8["rcv"])
    ys_, xs_ = np.mgrid[y0w:y0w + H, x0w:x0w + W]
    term = (rcvF[(ys_ * Wf + xs_).ravel()].reshape(H, W) == -2) & land
    del ys_, xs_, rcvF
    floorabs = np.minimum(z0, LAND_MIN_M)
    floorabs[(dk == 3) | (cls == 10)] = -1e9
    lake_lvl = ndimage.maximum_filter(np.where(water & (cls == 2) | (lake_id > 0), z0, -1e9), size=7)
    ring_floor = np.minimum(z0, np.maximum(LAND_MIN_M, lake_lvl + RING_MARGIN_M))
    floorabs = np.where(ring, np.maximum(floorabs, ring_floor), floorabs)
    # v3: the cut caps by terrain, carried in the floor (the kernel's own cap is lifted)
    mtn_c = np.isin(cls, MOUNTAIN_CLS) & land
    floorabs = np.maximum(floorabs, np.where(mtn_c, z0 - a.mountain_max_cut, z0 - a.max_cut))
    if source_minimum is not None:
        floorabs = np.maximum(floorabs, source_minimum)
    del lake_lvl, ring_floor
    say(f"window {H}x{W} at {y0w},{x0w}; land {land_km2:,.0f} km2; locked {int((locked & ~water).sum())} land/channel px; seal ring {int(ring.sum())} px")
    # ---- 2 tiny pits
    zc = fill_eps(z0, outlets)
    dep = zc - z0
    lab_d, n_d = ndimage.label((dep > 0.01) & ~water, np.ones((3, 3), bool))
    z = z0.copy()
    pits = 0
    before = dict(depressions=int(n_d), area_km2=round(float(area[(dep > 0.5) & land].sum())),
                  share_of_land=round(float(area[(dep > 0.5) & land].sum()) / max(land_km2, 1e-9), 5))
    if n_d:
        mxd = np.asarray(ndimage.maximum(dep, lab_d, np.arange(n_d + 1)))
        small = mxd <= PIT_FILL_M
        small[0] = False
        sm = small[lab_d] & ~locked
        z[sm] = zc[sm]
        pits = int(small[1:].sum())
    del lab_d, dep, zc
    say(f"before: {before}; tiny pits filled {pits}")
    # ---- 3 sanctioned basins
    zc = fill_eps(z, outlets)
    dep = zc - z
    dmask = (dep > 0.05) & ~water
    lab, n_l = ndimage.label(dmask, np.ones((3, 3), bool))
    basins = np.zeros((H, W), np.uint8)
    sinks = np.zeros((H, W), bool)
    sanc = []
    if n_l:
        idx = np.arange(1, n_l + 1)
        lr = lab.ravel()
        cnt = np.bincount(lr, minlength=n_l + 1)[1:].astype(np.float64)
        f3 = np.bincount(lr, weights=(dk == 3).ravel(), minlength=n_l + 1)[1:] / cnt
        f2 = np.bincount(lr, weights=(dk == 2).ravel(), minlength=n_l + 1)[1:] / cnt
        t2 = np.bincount(lr, weights=(term & (dk == 2)).ravel(), minlength=n_l + 1)[1:]
        del lr
        kind = np.where(f3 >= SANCTION_FRAC, 1, np.where((f2 >= SANCTION_FRAC) | (t2 > 0), 2, 0)).astype(np.uint8)
        kk = np.concatenate([[0], kind])
        basins = kk[lab]
        mins = ndimage.minimum_position(np.where(dmask, z, np.inf), lab, idx)
        ar = np.bincount(lab.ravel(), weights=area.ravel(), minlength=n_l + 1)[1:]
        mx = np.asarray(ndimage.maximum(dep, lab, idx))
        for i in np.flatnonzero(kind > 0):
            yy, xx = mins[i]
            sinks[yy, xx] = True
            sanc.append((int(kind[i]), float(ar[i]), float(mx[i]), int(yy) + y0w, int(xx) + x0w))
        n_rift = int((kind == 1).sum()); n_endo = int((kind == 2).sum())
    else:
        n_rift = n_endo = 0
    sanc.sort(key=lambda q: -q[1])
    term_outside = int((term & (dk == 2) & (basins == 0)).sum())
    say(f"depressions after the pit fill {n_l}; sanctioned Riftlands sub-basins {n_rift}, endorheic basins {n_endo}; "
        f"L8 endorheic terminal px outside any sanctioned basin {term_outside}")
    del dep, zc, dmask
    # ---- 4 the hybrid flood
    outl = outlets | sinks
    zf = z.ravel().copy()
    pm = min(H * W, PATH_MAX)
    res = hybrid_flood(zf, z0.ravel(), outl.ravel().astype(np.uint8), locked.ravel().astype(np.uint8), floorabs.ravel(), H, W, geo,
                       EPS_PER_KM / 1000.0, 1e9, float(a.max_fill), float(a.max_breach_km) * 1000.0,
                       np.empty(pm, np.int32), np.empty(pm, np.float64))
    n_trace, n_raise, n_cutc, n_abandon, n_long = (int(v) for v in res)
    z = zf.reshape(H, W)
    say(f"flood: traces {n_trace}, entry raises {n_raise}, cut cell-updates {n_cutc}, abandoned {n_abandon}, overlong {n_long}")
    # ---- 6 residuals
    zc2 = fill_eps(z, outl)
    dep2 = zc2 - z
    resid = (dep2 > 0.5) & ~water
    lab_r, n_r = ndimage.label(resid, np.ones((3, 3), bool))
    worst = []
    unresolved_km2 = sanctioned_km2 = 0.0
    if n_r:
        idx = np.arange(1, n_r + 1)
        vol = np.asarray(ndimage.sum(dep2 * area * 1e6, lab_r, idx))
        mxr = np.asarray(ndimage.maximum(dep2, lab_r, idx))
        ar = np.asarray(ndimage.sum(area, lab_r, idx))
        insanc = np.asarray(ndimage.maximum(basins > 0, lab_r, idx)) > 0
        com = ndimage.center_of_mass(resid, lab_r, idx)
        unresolved_km2 = float(ar[~insanc].sum()); sanctioned_km2 = float(ar[insanc].sum())
        un = np.concatenate([[False], ~insanc])
        basins = np.where(un[lab_r] & (basins == 0), np.uint8(3), basins)
        for j in np.argsort(-vol)[:40]:
            worst.append(dict(y=int(com[j][0]) + y0w, x=int(com[j][1]) + x0w, area_km2=round(float(ar[j]), 1), max_depth_m=round(float(mxr[j]), 1),
                              volume_km3=round(float(vol[j]) / 1e9, 3), kind="inside a sanctioned basin" if insanc[j] else "UNRESOLVED",
                              cls=int(cls[int(com[j][0]), int(com[j][1])]), dest_kind=int(dk[int(com[j][0]), int(com[j][1])])))
    del zc2, dep2
    cut = np.clip(z0 - z, 0.0, None).astype(np.float32)
    fill = np.clip(z - z0, 0.0, None).astype(np.float32)

    def sites(field, thr, top=30):
        lb, nn = ndimage.label(field > thr, np.ones((3, 3), bool))
        if not nn:
            return []
        ii = np.arange(1, nn + 1)
        v = np.asarray(ndimage.sum(field * area * 1e6, lb, ii)); mxs = np.asarray(ndimage.maximum(field, lb, ii))
        npx = np.asarray(ndimage.sum(np.ones((H, W)), lb, ii)); cm = ndimage.center_of_mass(field > thr, lb, ii)
        return [dict(y=int(cm[j][0]) + y0w, x=int(cm[j][1]) + x0w, px=int(npx[j]), max_m=round(float(mxs[j]), 1), volume_km3=round(float(v[j]) / 1e9, 3))
                for j in np.argsort(-v)[:top]]
    cm_ = cut > 0.01
    fm_ = fill > 0.01
    ring_cut = ring & cm_
    by_cls = {int(k_): int(v_) for k_, v_ in zip(*np.unique(cls[cm_ & (cut > 1.0)], return_counts=True))}
    sy = step_y[cm_ & (cut > 1.0)]; sx = step_x[cm_ & (cut > 1.0)]
    rep = dict(producer=Path(__file__).name, slug=a.slug, date=str(date.today()), heights=a.heights, origin=[y0w, x0w], shape=[H, W],
               authority="the author's fidelity specification (2026-09-25), point 8; R80-2 (Riftlands aquifer); R12 (lake seal)",
               partition=a.partition, hydrology="l8_routing_20260924_v16_p2d (pass 2, experiment status: provisional)", lock_source=field_lock or "record bits (v13 aux)",
               params=dict(pit_fill_m=PIT_FILL_M, eps_per_km=EPS_PER_KM, max_cut_m=a.max_cut, max_fill_m=a.max_fill, max_breach_km=a.max_breach_km,
                           land_min_m=LAND_MIN_M,
                           ring_margin_m=RING_MARGIN_M, sanction_frac=SANCTION_FRAC, widening="none (v2)"),
               outlets=dict(water_px=int(water.sum()), crater_window_px=crater_px, window_edge=windowed, sanctioned_sinks=int(sinks.sum())),
               before=before, tiny_pits_filled=pits,
               sanctioned=dict(riftlands_subbasins=n_rift, endorheic_basins=n_endo, l8_endorheic_terminal_px_outside=term_outside,
                               largest=[dict(kind={1: "Riftlands sub-basin (aquifer)", 2: "endorheic basin"}[k_], area_km2=round(ar_, 1),
                                             max_depth_m=round(md_, 1), sink=[yy_, xx_]) for k_, ar_, md_, yy_, xx_ in sanc[:25]]),
               flood=dict(traces=n_trace, entry_raises=n_raise, cut_cell_updates=n_cutc, abandoned=n_abandon, overlong=n_long),
               cut=dict(px=int(cm_.sum()), px_over_1m=int((cut > 1.0).sum()), p50=round(float(np.median(cut[cm_])), 2) if cm_.any() else 0.0,
                        p99=round(float(np.percentile(cut[cm_], 99)), 1) if cm_.any() else 0.0, max=round(float(cut.max()), 1),
                        volume_km3=round(float((cut * area * 1e6).sum()) / 1e9, 3), by_class_over_1m=by_cls,
                        notch_width="one flood-path cell", cell_km_at_cuts=dict(ns_p50=round(float(np.median(sy)), 3) if sy.size else None,
                                                                             ew_p50=round(float(np.median(sx)), 3) if sx.size else None),
                        top_sites=sites(cut, 5.0)),
               fill=dict(px=int(fm_.sum()), px_over_1m=int((fill > 1.0).sum()), p50=round(float(np.median(fill[fm_])), 2) if fm_.any() else 0.0,
                         p99=round(float(np.percentile(fill[fm_], 99)), 1) if fm_.any() else 0.0, max=round(float(fill.max()), 1),
                         volume_km3=round(float((fill * area * 1e6).sum()) / 1e9, 3), top_sites=sites(fill, 1.0)),
               seal_ring=dict(px=int(ring.sum()), lowered_px=int(ring_cut.sum()), lowered_max_m=round(float(cut[ring_cut].max()), 1) if ring_cut.any() else 0.0),
               after=dict(residual_depressions=int(n_r), sanctioned_km2=round(sanctioned_km2), unresolved_km2=round(unresolved_km2),
                          unresolved_share_of_land=round(unresolved_km2 / max(land_km2, 1e-9), 6), worst=worst),
               locked_bitexact=bool(np.array_equal(z[locked], z0[locked])),
               floors_respected=bool(not ((z < floorabs - 1e-6) & ~locked).any()),
               cut_cap_respected=bool(float(cut[~mtn_c].max() if (~mtn_c).any() else 0.0) <= float(a.max_cut) + 1e-6 and float(cut[mtn_c].max() if mtn_c.any() else 0.0) <= float(a.mountain_max_cut) + 1e-6),
               gorges_gt_150m=sites(np.where(cut > 150.0, cut, 0.0), 150.0, top=40), mountain_max_cut_m=a.mountain_max_cut,
               seconds=round(time.perf_counter() - t0, 1), log=log)
    if source_minimum is not None:
        finite_source_floor = np.isfinite(source_minimum)
        rep["source_minimum_respected"] = bool((z[finite_source_floor] >= source_minimum[finite_source_floor]).all())
        rep["source_selected_water_bitexact"] = bool(np.array_equal(z[source_water], z0[source_water]))
    if native is not None:
        rep["native_source"]=native["summary"]
        if a.preserve_source_routes: rep["prescribed_routes"]=native["route_report"]
        rep["native_source_gates"]=NATIVE.check_native_downstream(native,z0,z.astype(np.float32))
        rep["native_effective_ring_release_cells"]=int((ring&~hard).sum())
    out.mkdir(parents=True)
    np.save(out / f"{a.slug}_elev_integrity.npy", z.astype(z_in.dtype if z_in.dtype == np.float64 else np.float32))
    np.save(out / f"{a.slug}_integrity_cut.npy", cut)
    np.save(out / f"{a.slug}_integrity_fill.npy", fill)
    np.save(out / f"{a.slug}_integrity_basins.npy", basins)
    np.save(out / f"{a.slug}_integrity_sinks.npy", sinks)
    (out / "integrity.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    # ---- plate
    f = max(1, int(np.ceil(max(H, W) / 1400)))
    zz = z[::f, ::f]
    dyk = float(np.median(step_y)) * f * 1000; dxk = float(np.median(step_x)) * f * 1000
    gy_, gx_ = np.gradient(zz, dyk, dxk)
    s_ = np.clip((0.7071 + 0.7071 * (gx_ * 0.7071 + gy_ * 0.7071)) / np.sqrt(1 + gx_ ** 2 + gy_ ** 2), 0, 1)
    rgb = (np.stack([s_] * 3, -1) * 225).astype(np.float32)
    bs = basins[::f, ::f]
    rgb[bs == 1] = rgb[bs == 1] * 0.55 + np.array([0, 110, 0]) * 0.45
    rgb[bs == 2] = rgb[bs == 2] * 0.55 + np.array([160, 140, 0]) * 0.45
    rgb = rgb.astype(np.uint8)
    rgb[water[::f, ::f]] = (150, 180, 215)
    rgb[ndimage.maximum_filter(fill[::f, ::f], size=2) > 1.0] = (40, 200, 230)
    rgb[ndimage.maximum_filter(cut[::f, ::f], size=2) > 1.0] = (235, 100, 30)
    rgb[ndimage.maximum_filter((bs == 3).astype(np.uint8), size=2) > 0] = (210, 0, 210)
    im = Image.fromarray(rgb)
    d = ImageDraw.Draw(im)
    d.text((6, 6), f"drainage integrity v2 {a.slug}: orange cut, cyan fill, green Riftlands sub-basins (aquifer), olive endorheic basins, "
                   f"magenta UNRESOLVED; residual unresolved {unresolved_km2:,.0f} km2", fill=(255, 255, 0))
    if not a.no_plate: im.save(out / f"{a.slug}_integrity_plate.png")
    print(json.dumps({k_: rep[k_] for k_ in ("before", "tiny_pits_filled", "flood", "seal_ring", "locked_bitexact", "floors_respected", "cut_cap_respected", "seconds")}))
    print(json.dumps({k_: {kk_: vv_ for kk_, vv_ in rep[k_].items() if kk_ not in ("top_sites", "worst", "largest")} for k_ in ("sanctioned", "cut", "fill", "after")}))
    for w_ in worst[:15]:
        print(w_)



@njit(cache=False)
def _inherited_profile_support(order, receiver, required):
    support = required.copy()
    for c in order[::-1]:
        if support[c] and receiver[c] >= 0:
            support[receiver[c]] = True
    return support


@njit(cache=False)
def _required_profile_terminals(order, r1, r2, w1, w2, d8, required, expected):
    """Follow ALL current positive branches, carrying required destination IDs."""
    label = np.full(len(order), -1, np.int32)
    label[required] = expected[required]
    conflict = -1
    for c in order[::-1]:
        if label[c] < 0:
            continue
        for r, active in ((r1[c], w1[c] > 0), (r2[c], w2[c] > 0), (d8[c], True)):
            if r < 0 or not active:
                continue
            if label[r] >= 0 and label[r] != label[c]:
                conflict = r
            label[r] = label[c]
    bad = (label >= 0) & (r1 < 0) & (r2 < 0) & (d8 < 0)
    for c in range(len(order)):
        if bad[c] and c == label[c]:
            bad[c] = False
    return label, bad, conflict


@njit(cache=False)
def _breach_inherited_profiles(z, reference, receiver, roots, locked, floor):
    """Cut an inherited descending course, never a numerical-epsilon trench.

    Seek a receiver whose process increment is no higher than the pit's.
    Affine scaling of the inherited vertical profile connects the two actual
    endpoints. At a held endpoint, choose the earlier endpoint with greatest
    positive normalized drop, so the complete intervention remains cut-only.
    A blocked held point or floor is reported without a partial branch cut.
    """
    path = np.empty(len(z), np.int32)
    records = np.zeros((len(roots), 5), np.float64)
    failure = np.full(len(roots), -1, np.int32)
    for ri in range(len(roots)):
        start = roots[ri]
        current = receiver[start]
        count = 0
        end_index = -1
        best_ratio = 0.0
        while current >= 0:
            path[count] = current
            denominator = reference[start] - reference[current]
            ratio = (z[start] - z[current]) / denominator
            if ratio > best_ratio:
                best_ratio = ratio
                end_index = count
            count += 1
            if ratio >= 1.0 or locked[current] or receiver[current] < 0:
                break
            current = receiver[current]
        if end_index < 0:
            failure[ri] = current if current >= 0 else start
            continue
        end = path[end_index]
        blocked = -1
        for j in range(end_index):
            c = path[j]
            value = z[start] - best_ratio * (reference[start] - reference[c])
            if value < floor[c] or (locked[c] and value != z[c]):
                blocked = c
                break
            if value >= z[start] or value <= z[end] or value > z[c]:
                blocked = c
                break
        if blocked >= 0:
            failure[ri] = blocked
            continue
        maximum_cut = 0.0
        for j in range(end_index):
            c = path[j]
            value = z[start] - best_ratio * (reference[start] - reference[c])
            maximum_cut = max(maximum_cut, z[c] - value)
            z[c] = value
        records[ri, 0] = start
        records[ri, 1] = end
        records[ri, 2] = end_index
        records[ri, 3] = best_ratio
        records[ri, 4] = maximum_cut
    return records, failure


def repair_required_profiles(reference_m, surface_m, required, expected_terminals,
                             protected, floor_m, metric, reference_ids, *, max_rounds=8):
    """Optional saved-bed reconciliation, NOT a replacement physical process.

    ALL terrain families require 6-12 varied qualified GIS/image comparisons
    before and after shaping. This API does not turn IDs into qualified data:
    the calling production contract must bind accepted evidence and readback.
    Caller supplies actual obligations and terminal IDs, including permitted
    sinks. Incidental pits outside their complete receiving paths are untouched.
    Reference paths are numerical repair guides, not newly authored geography.
    Returns pending-review terrain even when all mechanical checks pass.
    """
    import cearoi_erosion_v7 as engine
    import l3_source_support_v23 as support
    b = np.asarray(reference_m, dtype=np.float64)
    z = np.asarray(surface_m, dtype=np.float64).copy()
    required = np.asarray(required)
    held = np.asarray(protected)
    floor = np.asarray(floor_m, dtype=np.float64)
    targets = np.asarray(expected_terminals)
    if b.ndim != 2 or any(a.shape != b.shape for a in (z, required, held, floor, targets)):
        raise ValueError('Complete registered frame and explicit destination field required')
    if required.dtype.kind != 'b' or held.dtype.kind != 'b' or targets.dtype.kind not in 'iu':
        raise ValueError('Boolean masks and integer destination IDs required')
    if not np.isfinite(b).all() or not np.isfinite(z).all() or np.isnan(floor).any() or np.isposinf(floor).any():
        raise ValueError('Finite terrain and valid lower bounds required; -inf means no floor')
    if not 6 <= len(set(reference_ids)) <= 12 or type(max_rounds) is not int or max_rounds < 1:
        raise ValueError('Reference coverage and finite iteration guard required')
    if not required.any() or np.any(targets[required] < 0) or np.any(targets[required] >= b.size):
        raise ValueError('Explicit in-frame required destinations required')
    if (z < floor).any():
        raise ValueError('Input already violates its floor; do not hide it in drainage repair')
    valid = np.ones(b.shape, bool)
    prior = support.raw_drainage_transfer(b, valid, metric)
    if not np.array_equal(prior['terminals'][required], targets[required]):
        raise ValueError('Accepted reference does not prove the required connections')
    h, w = b.shape
    args = [np.ascontiguousarray(metric[k], np.float32).ravel()
            for k in ('gyy', 'gxy', 'gyx', 'gxx')]
    routes = njit(cache=False)(engine.dinf_receivers.py_func)
    # Only true expected terminal cells are seeds; a numerical frame is not a sea.
    seed = np.zeros(b.size, bool)
    seed[np.unique(targets[required])] = True
    if not held.ravel()[seed].all():
        raise ValueError('Required destination heights must be preserved')
    history = []
    reached = False
    active = required.ravel().copy()
    destinations = targets.ravel()
    for iteration in range(max_rounds + 1):
        raw = support.raw_drainage_transfer(z, valid, metric)
        r = routes(z.ravel(), seed, *args, h, w, False,
                   engine._F_CDY, engine._F_CDX, engine._F_DDY, engine._F_DDX)
        labels, bad, conflict = _required_profile_terminals(
            np.argsort(z.ravel()).astype(np.int32), *r[:4], raw['receivers'].ravel(),
            active, destinations)
        roots = np.flatnonzero(bad)
        if conflict >= 0:
            history.append(dict(conflicting_destination_cell=int(conflict)))
            break
        if not len(roots):
            reached = True
            break
        if iteration == max_rounds:
            break
        if iteration == 0:
            # The proposed guide may expose a downstream pit that was not on
            # today's blocked flow graph. Include its COMPLETE reference
            # receiving dependency before correction, not one new pit/round.
            active = _inherited_profile_support(np.argsort(b.ravel()).astype(np.int32),
                prior['receivers'].ravel(), required.ravel())
            destinations = prior['terminals'].ravel()
            labels, bad, conflict = _required_profile_terminals(
                np.argsort(z.ravel()).astype(np.int32), *r[:4], raw['receivers'].ravel(), active, destinations)
            roots = np.flatnonzero(bad)
            if conflict >= 0:
                history.append(dict(conflicting_destination_cell=int(conflict)))
                break
        if np.any(prior['terminals'].ravel()[roots] != labels[roots]):
            history.append(dict(unqualified_capture_roots=roots[
                prior['terminals'].ravel()[roots] != labels[roots]].tolist()))
            break
        records, blocked = _breach_inherited_profiles(
            z.ravel(), b.ravel(), prior['receivers'].ravel(),
            roots[np.argsort(z.ravel()[roots])], held.ravel(), floor.ravel())
        history.append(dict(round=iteration + 1, roots=len(roots),
                            profiles=records.tolist(), blocked_cells=blocked[blocked >= 0].tolist()))
        if (blocked >= 0).any() or not (records[:, 4] > 0).any():
            break
    delta = z - np.asarray(surface_m)
    area = np.asarray(metric['area_km2'])
    assert np.array_equal(z[held], np.asarray(surface_m)[held])
    assert (delta <= 0).all() and (z >= floor).all()
    return z, dict(status='PROFILE_RECONCILIATION_PENDING_INDEPENDENT_REVIEW',
        required_connections_pass=reached, required_cells=int(required.sum()),
        receiving_support_cells=int(active.sum()), remaining_blocked_terminals=int(len(roots)),
        changed_cells=int(np.count_nonzero(delta)), maximum_cut_m=float(-delta.min()),
        geometric_removed_m_km2=float(-np.sum(delta * area)),
        physical_sediment_export_claimed=False, protected_exact=True, history=history,
        limitations=['Geometric reconciliation is separate from timed erosion and its sediment budget.',
                     'Complete independent routes, source fidelity and profile/bank review remain required.',
                     'No new lakes, prescribed features, source sampling or terrain acceptance.'])


def receiving_reference_coverage(reference_m, surface_m, required, expected_terminals,
                                 profile_coverage, bank_coverage, rejected_profile,
                                 metric, *, closure_limit=16):
    """Read-only numerical coverage gate, never a morphology classifier.

    ALL terrain families require 6-12 qualified GIS/imagery examples before
    and after shaping. Coverage masks must be bound by the calling producer
    to actually reviewed profile/bank evidence, not synthesized from source IDs.
    Authored features and permitted sink identities remain explicit. Numerical
    frame edges are not rivers or outlets; only declared terminal cells may be
    receiving boundary ports. Missing banks cannot be inferred from a dry route.
    """
    import cearoi_erosion_v7 as engine
    import l3_source_support_v23 as support
    from scipy import ndimage
    b=np.asarray(reference_m);z=np.asarray(surface_m);need=np.asarray(required)
    targets=np.asarray(expected_terminals);pc=np.asarray(profile_coverage)
    bc=np.asarray(bank_coverage);rejected=np.asarray(rejected_profile)
    if b.ndim!=2 or any(a.shape!=b.shape for a in (z,need,targets,pc,bc,rejected)):
        raise ValueError('Registered receiving-evidence arrays required')
    if any(a.dtype.kind!='b' for a in (need,pc,bc,rejected)) or targets.dtype.kind not in 'iu':
        raise ValueError('Boolean evidence masks and integer destinations required')
    if not np.isfinite(b).all() or not np.isfinite(z).all() or not need.any():
        raise ValueError('Finite beds and nonempty obligations required')
    if np.any(targets[need]<0) or np.any(targets[need]>=b.size) or type(closure_limit) is not int or closure_limit<1:
        raise ValueError('Explicit terminal identities and finite closure guard required')
    h,w=b.shape;valid=np.ones(b.shape,bool);seed=np.zeros(b.size,bool);seed[np.unique(targets[need])]=True
    args=[np.ascontiguousarray(metric[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
    routes=njit(cache=False)(engine.dinf_receivers.py_func);graphs=[]
    for bed in (b,z):
        raw=support.raw_drainage_transfer(bed,valid,metric)
        rec=routes(bed.ravel(),seed,*args,h,w,False,engine._F_CDY,engine._F_CDX,engine._F_DDY,engine._F_DDX)
        graphs.append((np.argsort(bed.ravel()).astype(np.int32),rec,raw))
    prior=graphs[0][2];reference_destination_pass=bool(np.array_equal(prior['terminals'][need],targets[need]))
    active=need.ravel().copy();expected=prior['terminals'].ravel().copy();expected[need.ravel()]=targets[need]
    conflicts=[];closed=False;reference_bad=0
    for iteration in range(closure_limit):
        before=active.copy()
        for gi,(order,rec,raw) in enumerate(graphs):
            labels,bad,conflict=_required_profile_terminals(order,*rec[:4],raw['receivers'].ravel(),active,expected)
            if conflict>=0:conflicts.append(int(conflict))
            reached=labels>=0
            if gi==0:reference_bad=int(bad.sum())
            active|=reached;expected[reached]=labels[reached]
        if np.array_equal(active,before):closed=True;break
    active=active.reshape(b.shape);ports=seed.reshape(b.shape)
    edge=np.zeros(b.shape,bool);edge[[0,-1],:]=True;edge[:,[0,-1]]=True
    # This one-cell stencil is only the minimum numerical read support.
    # A bound reviewed bank mask must ALSO contain its complete geomorphic extent.
    stencil=ndimage.binary_dilation(active&~ports,structure=np.ones((3,3),bool))
    boundary=active&edge&~ports;missing_profile=active&~pc
    missing_bank=stencil&~bc;bad_profile=active&rejected
    reasons=[]
    for failed,name in ((not reference_destination_pass or reference_bad>0,'reference_destination'),
                        (bool(conflicts),'conflicting_destinations'),(not closed,'incomplete_closure'),
                        (boundary.any(),'receiving_path_on_unqualified_frame_edge'),
                        (missing_profile.any(),'missing_profile_evidence'),
                        (missing_bank.any(),'missing_bank_evidence'),
                        (bad_profile.any(),'known_unqualified_profile')):
        if failed:reasons.append(name)
    report=dict(status='RECEIVING_NUMERICAL_COVERAGE_PASS' if not reasons else 'RECEIVING_ADMISSION_REFUSED',
        passed=not reasons,reasons=reasons,required_cells=int(need.sum()),dependency_cells=int(active.sum()),
        receiving_only_cells=int(np.sum(active&~need)),read_stencil_cells=int(stencil.sum()),
        nonterminal_boundary_cells=int(boundary.sum()),missing_profile_cells=int(missing_profile.sum()),
        missing_bank_cells=int(missing_bank.sum()),known_unqualified_profile_cells=int(bad_profile.sum()),
        closure_rounds=iteration+1,closure_complete=closed,reference_destination_pass=reference_destination_pass,
        reference_bad_terminals=reference_bad,conflicting_destination_cells=sorted(set(conflicts)),
        limitations=['Numerical coverage does not independently certify geomorphic bank width or naturalness.',
                     'Coverage/approval/hash bindings and GIS data must be validated by the producer.',
                     'Changed outputs require independent whole-context readback and visual review.'])
    return report,dict(dependencies=active,read_stencil=stencil,unqualified_boundary=boundary,
                       missing_profile=missing_profile,missing_bank=missing_bank,rejected_profile=bad_profile)

def iter_raw_route_blocks(surface_m, seeds, metric, block_shape):
    """Yield exact whole-frame receiver IDs from bounded numerical blocks.

    One-cell read overlap supplies ONLY the existing local kernel stencil;
    it does not qualify banks, physical-process support, or geographic extent.
    All terrain families still need 6-12 qualified varied GIS/imagery examples
    before/after shaping. This function changes no terrain or acceptance gate.
    metric may be registered arrays or a callable(y0,y1,x0,x1) for bounded reads.
    Current graph indices remain int32, matching inherited integrity code.
    """
    import cearoi_erosion_v4 as d8_engine
    import cearoi_erosion_v7 as dinf_engine
    z=np.asarray(surface_m);s=np.asarray(seeds)
    if z.ndim!=2 or s.shape!=z.shape or s.dtype.kind!='b' or not all(z.shape):raise ValueError('Registered nonempty terrain/seeds required')
    if len(block_shape)!=2 or any(type(n) is not int or n<1 for n in block_shape):raise ValueError('Positive integer block shape required')
    h,w=z.shape
    if z.size>np.iinfo(np.int32).max:raise ValueError('Inherited int32 graph extent exceeded')
    d8=njit(cache=False)(d8_engine.steepest_receivers.py_func);dinf=njit(cache=False)(dinf_engine.dinf_receivers.py_func)
    for y0 in range(0,h,block_shape[0]):
        y1=min(h,y0+block_shape[0])
        for x0 in range(0,w,block_shape[1]):
            x1=min(w,x0+block_shape[1]);a=max(0,y0-1);b=min(h,y1+1);c=max(0,x0-1);d=min(w,x1+1)
            bed=np.ascontiguousarray(z[a:b,c:d],np.float64);seed=np.ascontiguousarray(s[a:b,c:d]);bh,bw=bed.shape
            if not np.isfinite(bed).all():raise ValueError('Nonfinite read support')
            vectors=metric(a,b,c,d) if callable(metric) else {k:metric[k][a:b,c:d] for k in ('gyy','gxy','gyx','gxx')}
            args=[]
            for k in ('gyy','gxy','gyx','gxx'):
                v=np.asarray(vectors[k]);
                if v.shape!=bed.shape or not np.isfinite(v).all():raise ValueError('Registered finite metric required')
                args.append(np.ascontiguousarray(v,np.float32).ravel())
            if np.any(args[0]*args[3]-args[1]*args[2]==0):raise ValueError('Degenerate metric')
            raw,_=d8(bed.ravel(),np.zeros(bed.size,bool),*args,bh,bw,False)
            rec=dinf(bed.ravel(),seed.ravel(),*args,bh,bw,False,dinf_engine._F_CDY,dinf_engine._F_CDX,dinf_engine._F_DDY,dinf_engine._F_DDX)
            core=np.s_[y0-a:y1-a,x0-c:x1-c]
            def take(q,remap=False):
                v=q.reshape(bed.shape)[core].copy()
                if remap:
                    valid=v>=0;v[valid]=(v[valid]//bw+a)*w+(v[valid]%bw+c)
                return v
            yield (y0,y1,x0,x1),take(raw,True),tuple(take(q,i<2) for i,q in enumerate(rec))



def audit_receiving_sections(surface_m, required, section, metric, *, block_shape=(256,256)):
    """Trace actual D8/all-positive-Dinf branches to a receiving section.

    ALL terrain families need 6-12 varied fine GIS/imagery examples before
    and after shaping. A computational cut is neither a lake nor a mouth.
    This diagnostic NEVER grants bank, downstream or terrain admission.
    Complete banks and a bound downstream continuation remain separate gates.
    """
    from scipy import ndimage
    z=np.asarray(surface_m);need=np.asarray(required);cut=np.asarray(section)
    if z.ndim!=2 or any(a.shape!=z.shape or a.dtype.kind!='b' for a in (need,cut)):
        raise ValueError('Registered boolean obligations and section required')
    if not np.isfinite(z).all() or not need.any() or not cut.any():
        raise ValueError('Finite surface and nonempty obligations/section required')
    h,w=z.shape;n=z.size
    receivers=np.full((3,n),-1,np.int32)
    fractions=np.zeros((2,n),np.float64)
    for box,d8,di in iter_raw_route_blocks(z,np.zeros(z.shape,bool),metric,block_shape):
        y0,y1,x0,x1=box;sl=np.s_[y0:y1,x0:x1]
        receivers[0].reshape(z.shape)[sl]=d8
        for j in range(2):
            receivers[j+1].reshape(z.shape)[sl]=di[j]
            fractions[j].reshape(z.shape)[sl]=di[j+2]
    @njit(cache=False)
    def trace(order,rec,frac,initial,section):
        active=initial.copy();bad=np.zeros(len(initial),np.bool_)
        edges=np.zeros((3,len(initial)),np.bool_)
        for p in order:
            if not active[p]:continue
            has=False;dinf_weight=0.
            for k in range(3):
                q=rec[k,p]
                if k>0 and frac[k-1,p]<=0:continue
                if q<0:continue
                if k>0:dinf_weight+=frac[k-1,p]
                has=True
                if section[p] and not section[q]:edges[k,p]=True
                else:active[q]=True
            if not has or rec[0,p]<0 or abs(dinf_weight-1.)>1e-6:bad[p]=True
        return active,bad,edges
    active,bad,cross=trace(np.argsort(z.ravel())[::-1].astype(np.int32),receivers,
                           fractions,need.ravel(),cut.ravel())
    kinds,src=np.nonzero(cross);dst=receivers[kinds,src]
    weights=np.ones(len(src));sel=kinds>0
    weights[sel]=fractions[kinds[sel]-1,src[sel]]
    active=active.reshape(z.shape);bad=bad.reshape(z.shape)
    edge=np.zeros(z.shape,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True
    exitmask=np.zeros(z.shape,bool);exitmask.ravel()[dst]=True
    touched=active|exitmask
    stencil=ndimage.binary_dilation(touched,np.ones((3,3),bool))
    boundary=touched&edge
    positive_drop=bool(len(src) and np.all(z.ravel()[src]>z.ravel()[dst]))
    passed=bool(not bad.any() and not boundary.any() and positive_drop)
    rows=np.column_stack((kinds,src,dst))
    report=dict(status='SECTION_TRANSFER_NUMERICAL_PASS_EXTERNAL_CONTINUATION_PENDING' if passed else 'SECTION_TRANSFER_INCOMPLETE',
        numerical_pass=passed,physical_admission=False,required_cells=int(need.sum()),
        dependency_cells=int(active.sum()),section_cells_reached=int(np.sum(active&cut)),
        outgoing_links_by_kernel=[int(np.sum(kinds==k)) for k in range(3)],
        unresolved_sink_cells=int(bad.sum()),missing_outside_stencil_cells=int(boundary.sum()),
        all_crossings_strictly_descending=positive_drop,terrain_changed=False,forced_outlet_seeds=0,
        limitations=['Raw section crossings are not proof of the external receiving destination.',
                    'One-cell stencil is numerical support, not complete geomorphic banks.',
                    'Caller must bind reviewed bank/profile evidence and independently verified continuation before production.'])
    return report,dict(dependencies=active,unresolved_sinks=bad,read_stencil=stencil,
                       crossing_kernel_source_receiver=rows,crossing_weights=weights)

if __name__ == "__main__":
    main()
