"""Validate the scoped real adapter against the frozen wrapper before consuming attempt 24."""
import argparse
import ctypes
import shutil
import traceback
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from candidate import (D, RC, FORM, metric, plains, sheet_geom, construct_plain, inputs,
                       load_chart, read, sha, write)
from world_model.manufactured_join import fixture
from world_model.district_carver import NETWORK_FORM_CODE_PATHS


def distances(context, geo):
    # The nearest member of a fixed region to an exterior query is on its
    # boundary. Include the entire 8-neighbor boundary; index on the sphere.
    border=context & ~ndimage.binary_erosion(context,structure=np.ones((3,3),bool))
    by,bx=np.where(border)
    tree=cKDTree(metric.unit_xyz(*geo.latlon(by,bx)))
    result=np.zeros(context.shape,float)
    editable=np.flatnonzero(~context)
    for chunk in np.array_split(editable, max(1, (len(editable)+32767)//32768)):
        y,x=np.divmod(chunk,context.shape[1])
        chord,_=tree.query(metric.unit_xyz(*geo.latlon(y,x)),workers=1)
        result[y,x]=2000.*metric.RADIUS_KM*np.arcsin(np.clip(chord/2.,0,1))
    return result


def scope_for(frame):
    east,north,_=plains.district_metric_chart(frame)
    shape=(frame["H"],frame["W"])
    _,g=plains.district_latlon_geometry(frame,shape)
    pitch=1000.*min(np.hypot(g["gyy"],g["gxy"]).min(),np.hypot(g["gyx"],g["gxx"]).min())
    aux=[int(np.ceil(np.ptp(a)/pitch+2.))+3 for a in (north,east)]
    scope=dict(metric_frame=frame,main_shape=list(shape),chart_shape=aux)
    plains.district_execution_limits(shape,frame,scope)
    return scope


def fixture_proof(root):
    proof={}
    for size in (193,257):
        f=fixture(root,size)
        cfg=f["rec"]["plain"]
        base=f["base"][:,size-1:]
        frame=f["plain_frame"]
        g,_=plains.district_latlon_geometry(frame,base.shape)
        context,authored=f["ctx"],f["guides"]
        dist=distances(context|authored,g)
        original_dist=plains.district_control_distance(authored,context,frame)
        np.testing.assert_allclose(dist,original_dist,atol=1e-8,rtol=1e-12)
        z,_,report,_=construct_plain(base,authored,context,f["ports"],frame,scope_for(frame),dist,cfg)
        old,_,old_report=plains.carve_reference_district_network_first_form(base,authored,context,
            f["ports"],cfg["targets"],seed=cfg["seed"],taper_m=cfg["taper_m"],enabled=True,metric_frame=frame,
            construction=dict(form=FORM,raise_relief_factor=2.,max_lower_m=1.55*cfg["targets"]["relief_1km_mw_m"]))
        assert z.tobytes()==old.tobytes() and report==old_report["constructor"]
        proof[size]=dict(exact_cells=z.size,constructor_report_exact=True,maximum_distance_error_m=float(np.max(abs(dist-original_dist))))
    return proof


def preflight(root,out):
    approval=read(D/"APPROVAL.json")
    scope_path=RC/"APPROVAL_SCOPE.json"
    assert sha(scope_path)==approval["scope_sha256"]
    request=RC/"verify_r4/out/REQUEST.json"
    assert sha(request)==approval["request_sha256"] and approval["execution_authorized"]
    assert read(D/"CONTROL.json")["attempts_started"]==0
    scope=read(scope_path)
    assert scope["resources"]["owned_seconds"]["total"]==900 and approval["automatic_retries"]==0
    pinned=read(request)["inputs"].copy()
    b=read(RC/"bind_r1/out/C2.json")
    for rec in b["sources"].values():
        if "path" in rec and "sha256" in rec:
            pinned[rec["path"]]=rec["sha256"]
    records=inputs(root)
    for rel in list(NETWORK_FORM_CODE_PATHS)+[
        "ChatGPT/world_model/network_first.py","ChatGPT/world_model/manufactured_join.py",
        "v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json"]:
        pinned.setdefault(rel,sha(root/rel))
    for file in (D/"APPROVAL.json",scope_path,request,D/"candidate.py",D/"run_job.ps1",D/"preflight.py"):
        pinned[file.relative_to(root).as_posix()]=sha(file)
    for rel,expected in pinned.items():
        assert sha(root/rel)==expected,rel
    disk=shutil.disk_usage(root).free
    assert disk>=approval["min_free_bytes"]+approval["output_bytes_from_existing"]
    memory=(ctypes.c_uint64*8)()
    ctypes.cast(memory,ctypes.POINTER(ctypes.c_ulong))[0]=ctypes.sizeof(memory)
    assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory)) and memory[2]>=approval["memory_bytes"]
    ledger=read(D.parent/"LP_R04_20261025/repair25_approved_cycle_20261101.json")
    assert ledger["candidate_attempts_used"]==23 and ledger["candidate_attempts_max"] in (23,24)
    assert ledger["production_focused_plan_20261106"]["allowance_replacement_20261108"]["close_20261109"]["new_output_bytes_remaining"]>=350000000
    proof=fixture_proof(root)
    ch=read(RC/"chart_r2/out/CHART.json")
    src=RC/"chart_r2/out/CHART.npz"
    base,fixed,owner=load_chart(src,ch["chart_sha256"])
    with np.load(src) as f:
        zh=f["parent_halo_m"]
        sanctioned=f["sanctioned"]
    y0,y1,x0,x1=b["window"]
    sy,sx=b["subdivisions"]
    h,w=base.shape
    sheet=sheet_geom("lp",*b["shape"])
    assert sheet.nt.source==tuple(b["shape"]) or list(sheet.nt.source)==b["shape"]
    lat,lon=sheet.latlon(y0-.5,x0-.5)
    south,east=sheet.latlon(y1-.5,x1-.5)
    dy,dx=float(lat-south)/h,float(east-lon)/w
    frame=dict(H=h,W=w,lat_n=float(lat),lon_w=float(lon),dlat_deg=dy,dlon_deg=dx)
    geo,_=plains.district_latlon_geometry(frame,base.shape)
    for iy,ix in ((0,0),(h-1,0),(h-1,w-1),(sy//2,sx//2)):
        np.testing.assert_allclose(geo.latlon(iy,ix),sheet.latlon(y0+(iy-sy//2)/sy,x0+(ix-sx//2)/sx),atol=1e-10,rtol=0)
    split=int(np.flatnonzero(owner[0]==24)[0])
    assert split==390 and (owner[:,:split]==8).all() and (owner[:,split:]==24).all()
    pf=dict(frame,W=w-split,lon_w=frame["lon_w"]+split*dx)
    pg,_=plains.district_latlon_geometry(pf,(h,w-split))
    ctx=fixed[:,split:].copy()
    ctx[:,0]=True
    # Preserve the C2 receiving corridors for current and historical seam
    # donors, including their raw downstream continuation through the plain.
    graph=dict(b["graph"])
    todo={r["donor"] for r in b["lineage"]}|{r["from_id"] for r in b["seam"]}
    seen=set()
    for start in sorted(todo):
        p=start
        while p>=0 and p not in seen:
            seen.add(p)
            q=graph[p]
            if q<0: break
            a,c=divmod(p,b["shape"][1]); v,u=divmod(q,b["shape"][1])
            dr,dc=(v-a)*sy,(u-c)*sx
            count=max(abs(dr),abs(dc))
            k=np.arange(count+1,dtype=float)
            yy=(a-y0)*sy+sy//2+np.rint(k*dr/count).astype(int)
            xx=(c-x0)*sx+sx//2+np.rint(k*dc/count).astype(int)-split
            ok=(yy>=0)&(yy<h)&(xx>=0)&(xx<w-split)
            ctx[yy[ok],xx[ok]]=True
            p=q
    boundary=np.zeros_like(ctx)
    boundary[[0,-1],:]=True
    boundary[:,[0,-1]]=True
    assert ctx[boundary].all()
    iy,ix=np.where(boundary)
    cols=ix+split
    z=base[iy,cols]
    la,lo=geo.latlon(iy,cols)
    best=np.zeros_like(z)
    oy,ox=iy.copy(),ix.copy()
    for i in (-1,0,1):
        for j in (-1,0,1):
            if not(i or j):continue
            slope=(z-zh[iy+1+i,cols+1+j])/metric.gc_km(la,lo,*geo.latlon(iy+i,cols+j))
            take=slope>best
            best[take]=slope[take]
            oy[take],ox[take]=iy[take]+i,ix[take]+j
    outside=(oy<0)|(ox<0)|(oy>=h)|(ox>=w-split)
    ports=sanctioned[:,split:].copy()
    ports[iy[outside],ix[outside]]=True
    assert ports.any() and ctx[ports].all()
    dist=distances(ctx,pg)
    path=out/"PREP.npz"
    np.savez_compressed(path,context=ctx,ports=ports,distance_m=dist)
    axis=[(r["c2_trace"][0]//b["shape"][1]-y0)*sy+sy//2 for r in b["witnesses"]]
    write(out/"PREFLIGHT.json",dict(passed=True,fixtures=proof,pinned=pinned,candidate_sha256=sha(D/"candidate.py"),
        full_frame=frame,plain_frame=pf,execution_scope=scope_for(pf),front_axis_rows=axis,plain_first_col=split,
        prepared_file=path.relative_to(D).as_posix(),prepared_sha256=sha(path),free_bytes=disk,
        available_memory_bytes=memory[2],primary_fixed=int(fixed.sum()),plain_context=int(ctx.sum()),
        plain_native_sinks=int(sanctioned[:,split:].sum()),plain_edge_exits=int(outside.sum()),
        front_width_m=1000.*records["contact"]["width_km"][0],real_generation=False))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for key in ("root","work","out"):
        p.add_argument("--"+key,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(exist_ok=True)
    try:
        preflight(args.root,args.out)
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
