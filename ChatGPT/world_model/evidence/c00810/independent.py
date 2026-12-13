"""Independent saved-surface verification and blind relief sheets for C-008."""
import argparse
import hashlib
import json
from pathlib import Path
import secrets
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import binary_dilation, gaussian_filter, laplace

ROUND = Path(__file__).resolve().parent
EVIDENCE = ROUND.parent
LOOP = EVIDENCE.parent / "loop"
sys.path.insert(0, str(LOOP))
import verify
from measure import paint

PARENT = EVIDENCE / "c00509/candidate_r1/out"
INCOMING = ROUND / "candidate_r2/out"
JUNCTION = EVIDENCE / "c00309/candidate_r1/out/JUNCTION.npz"
CHECKPOINT = "LATEST-COMPLETE-50m.npz"
HEAD_CONTROLS = LOOP / "shadow_replay/C-006/CONTROLS.json"


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf8")


def read_fields(directory):
    with np.load(directory / CHECKPOINT, allow_pickle=False) as f:
        return (f["bedrock_m"] + f["cover_m"], f["fixed"], f["hydraulic_receiver"].ravel(),
                f["water_stage_m"], f["outlets"])


def route_metrics(report, fields, names):
    traces, rises = [], []
    for z, fixed, rec, stage, ports in fields:
        if rec.size != z.size or np.any((rec < 0) | (rec >= rec.size)):
            raise ValueError("Receiver outside checkpoint.")
        traces.append([verify.route(rec, h, ports) for h in names])
        water = np.fmax(z, stage).ravel()
        rises.append(np.maximum(0., water[rec] - water))
    increased = rises[1] > rises[0] + 1.e-8
    witness = np.zeros(fields[0][0].shape, dtype=bool)
    for path in traces[0]:
        witness.flat[path] = True
    witness = binary_dilation(witness,structure=np.ones((3,3),bool))
    a,b=[f[0] for f in fields]
    report["hydraulic_edge_readback"] = dict(
        parent_uphill_edges=int(np.count_nonzero(rises[0] > 1.e-8)),
        candidate_uphill_edges=int(np.count_nonzero(rises[1] > 1.e-8)),
        newly_or_further_uphill_edges=int(increased.sum()),
        maximum_increase_m=float(np.max(np.maximum(rises[1]-rises[0],0))),
        checked_donor_cells=int(a.size), witness_neighborhood_cells=int(witness.sum()))
    zb,_,rb,sb,_=fields[1]
    za,_,ra,sa,_=fields[0]
    changed=np.flatnonzero(ra!=rb)
    cy,cx=np.unravel_index(changed,zb.shape)
    ry,rx=np.unravel_index(rb[changed],zb.shape)
    step_length=np.hypot(ry-cy,rx-cx)
    fall=(zb[cy,cx]-zb[ry,rx])/np.maximum(1.,step_length)
    maximum=np.zeros_like(fall)
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if not (dx or dy):continue
            y=cy+dy;x=cx+dx
            inside=(y>=0)&(x>=0)&(y<zb.shape[0])&(x<zb.shape[1])
            grade=(zb[cy[inside],cx[inside]]-zb[y[inside],x[inside]])/np.hypot(dx,dy)
            maximum[inside]=np.maximum(maximum[inside],grade)
    dry=~np.isfinite(sb[cy,cx])
    slope_errors=dry&((fall<maximum-1.e-8)|(step_length>np.sqrt(2.)+1.e-8))
    report["hydraulic_edge_readback"].update(rerouted_donors=int(changed.size),
        rerouted_dry_donors=int(dry.sum()),rerouted_dry_nonsteepest_donors=int(slope_errors.sum()))
    ends=rb.copy()
    for _ in range(int(np.ceil(np.log2(rb.size)))):
        ends=ends[ends]
    report["hydraulic_edge_readback"]["cycle_affected_donors"]=int(np.count_nonzero(rb[ends]!=ends))
    wet=np.isfinite(sa)
    return dict(unchanged_stages=np.array_equal(sa,sb,equal_nan=True),unchanged_wet_bed=np.array_equal(za[wet],zb[wet]),acyclic=bool(np.all(rb[ends]==ends)),rerouted_dry_donors_match_steepest=not bool(slope_errors.any()),no_new_or_increased_hydraulic_rise=not bool(increased.any()),
                all_named_paths_exact=all(np.array_equal(x,y) for x,y in zip(*traces)),
                all_named_path_neighborhoods_exact=np.array_equal(a[witness],b[witness]),
                transect_heights_exact=np.array_equal(a[515:561,384],b[515:561,384]))


def report_saved(out):
    controls=verify.read(HEAD_CONTROLS)
    controls["tolerances"]={name:1.e-7 for name in ("fixed_samples","longest_gentle_m","wall_curvature_m","fine_detail_p90_m")}
    fields=[read_fields(p) for p in (PARENT,INCOMING)]
    with np.load(JUNCTION,allow_pickle=False) as j:
        wall=(j["cap"]-j["source_bed"]>8) & ~fields[0][1] & ~j["corridor"]
    interior=np.zeros_like(wall)
    interior[64:-64,64:-64]=True
    wall &= interior
    fine=[];curves=[]
    for z, *_ in fields:
        fine.append(float(np.percentile(np.abs(z-gaussian_filter(z,.75))[wall],90)))
        curves.append(float(np.abs(laplace(gaussian_filter(z,1.2)))[wall].mean()))
    controls["protected_checks"]["wall_fine_detail"] = dict(kind="minimum",measure="fine_detail_p90_m",value=fine[0]*.90)
    controls["fine_detail_scope"]="90 percent of parent p90 absolute residual against 0.75-cell Gaussian on the fixed interior wall mask."
    write(out/"CONTROLS.json",controls)
    report=verify.compare(PARENT/CHECKPOINT,INCOMING/CHECKPOINT,controls,JUNCTION)
    shape=fields[0][0].shape
    principals=[(y+3200)//50*shape[1]+(32900+3200)//50 for y in (18100,23700)]
    report["checks"].update(route_metrics(report,fields,controls["heads"]+principals))
    parent_seq=verify.read(PARENT/"STEPS.json")
    child_seq=verify.read(INCOMING/"STEPS.json")
    with np.load(INCOMING/"SURFACES.npz",allow_pickle=False) as exp:
        report["checks"]["exported_parent_exact"]=np.array_equal(exp["baseline"],fields[0][0][64:-64,64:-64])
    report["checks"]["parent_checkpoint_bound"]=(report["parent_sha256"]==verify.read(ROUND/"PLAN.json")["parent_sha"]
            and child_seq[-1]["parent_evolution_checkpoint"]==parent_seq[-1]["checkpoint"]
            and child_seq[:-1]==parent_seq[:-1])
    report["solid_volume_difference_m3"]=float(np.sum(fields[1][0]-fields[0][0],dtype=np.float64)*2500.)
    report["wet_stage_changes"]=int(np.sum(~np.isclose(fields[0][3],fields[1][3],rtol=0,atol=0,equal_nan=True)))
    for side, group, curvature, detail, src in zip(("parent","candidate"),fields,curves,fine,(PARENT,INCOMING)):
        z,fixed,_,_,_=group
        m=report["measures"][side]
        m.update(fixed_samples=int(fixed.sum()),wall_curvature_m=curvature,fine_detail_p90_m=detail)
        with Image.open(src/"CANDIDATE-FULL-50m.png") as rendered:
            report["checks"][side+"_render_exact"]=np.array_equal(np.asarray(rendered.convert("RGB")),np.asarray(paint(z[64:-64,64:-64][::-1])))
    claims_path=INCOMING/"CLAIMS.json"
    c=verify.read(claims_path)
    unsupported=verify.protection_failures(report,controls)
    for item in c.get("expect_measured",[]):
        k=item["measure"];tol=controls["tolerances"].get(k)
        if tol is None or any(k not in report["measures"][side] or not abs(report["measures"][side][k]-item[side])<=tol for side in ("parent","candidate")):
            unsupported.append(k)
    if not all(k in c for k in ("changed","expect_visible","protected_kept","not_claimed")) or not c.get("expect_measured"):
        unsupported.append("claim sheet incomplete")
    if curves[1]>=curves[0]:
        unsupported.append("wall curvature reduction")
    report.update(candidate="C-008",passed=all(report["checks"].values()),claims_supported=not unsupported,unsupported=unsupported,
                  protected_checks=controls["protected_checks"],controls_sha256=verify.digest(out/"CONTROLS.json"),
                  claims_sha256=verify.digest(claims_path),tokens=0,
                  wall_mask_cells=int(wall.sum()))
    report["changed_wall_cells"]=int(np.count_nonzero(fields[0][0][wall]!=fields[1][0][wall]))
    report["summary"]=(f"Wall curvature {curves[0]:.3f} to {curves[1]:.3f} m; fine relief p90 {fine[0]:.3f} to {fine[1]:.3f} m. "
        f"Longest bench {report['measures']['parent']['longest_gentle_m']} to {report['measures']['candidate']['longest_gentle_m']} m. "
        f"Lost head IDs {report['lost_heads']}. Fixed checks {report['passed']}. Unsupported {unsupported}.")
    write(out/"VERIFY.json",report)


def make_sheets(out):
    refs=verify.read(LOOP/"canyon_references/NEXT-ROUND.json")["panels"]
    p,c=[Image.open(d/"CANDIDATE-FULL-50m.png").convert("RGB") for d in (PARENT,INCOMING)]
    # The historical review sector is fixed in final PNG coordinates.
    box=(195,100,595,500)
    refs_in=[]
    for ref in refs:
        path=LOOP/"canyon_references"/ref["panel_file"]
        assert verify.digest(path)==ref["sha256"]
        refs_in.append(Image.open(path).convert("RGB"))
    keys=out/"keys"; blind=out/"blind"; keys.mkdir();blind.mkdir()
    designs={"main":{"parent":p,"anchor":p,"candidate":c},
             "identical":{"copy1":p,"copy2":p,"copy3":p},
             "damaged":{"intact1":p,"intact2":p,"damaged":p.filter(ImageFilter.GaussianBlur(9))}}
    packets=[]
    for kind, mapping in designs.items():
        roles=list(mapping);secrets.SystemRandom().shuffle(roles)
        sheet=Image.new("RGB",(1248,674),"#f8f6ef");draw=ImageDraw.Draw(sheet)
        for i,r in enumerate(roles):
            x=12+i*412;draw.text((x,5),chr(65+i),fill="black");sheet.paste(mapping[r].crop(box),(x,25))
        for i,(ref,im) in enumerate(zip(refs,refs_in)):
            x=12+i*412;draw.text((x,440),f"Earth guide {ref['panel']} | {ref['reach']}",fill="black");sheet.paste(im,(x,460))
        tag=secrets.token_hex(7)
        path=blind/(tag+".png");sheet.save(path)
        key=keys/(tag+".json")
        write(key,dict(order=roles,sheet_sha256=verify.digest(path)))
        packets.append(dict(kind=kind,sheet=str(path.relative_to(out)),key=str(key.relative_to(out)),order=roles,sha256=verify.digest(path)))
    secrets.SystemRandom().shuffle(packets)
    write(out/"PACKETS.json",dict(review_box_xyxy=list(box),native_spacing_m=50,ref_panels=[r["panel"] for r in refs],packets=packets))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for x in ("root","out","work"):parser.add_argument("--"+x,type=Path,required=True)
    args=parser.parse_args()
    from world_model.obligations import declared
    assert declared.record()["declaration"]["no_world_region"]
    args.out.mkdir(exist_ok=True,parents=True)
    report_saved(args.out)
    make_sheets(args.out)
    print(verify.read(args.out/"VERIFY.json")["summary"], flush=True)

