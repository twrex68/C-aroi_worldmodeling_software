"""One D-58 real diagnostic using the frozen D02 operator and v153 form."""
import argparse
import hashlib
import json
import sys
import traceback
from pathlib import Path

import numpy as np
import cearoi_metric_v1 as metric
import l3_plains_stage_v153 as plains
from cearoi_s12_sheet_geom_v3 import sheet_geom
from world_model import network_first
from world_model.collision_front import carve_front
from world_model.manufactured_join import FORM, inputs

D = Path(__file__).resolve().parent
RC = D.parent / "rc21"
sys.path.insert(0, str(RC))
from pilot_input import apply_carver_delta, load_chart


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf8")


def construct_plain(base, authored, context, ports, frame, scope, distance, cfg):
    # The outer v153 component wrapper takes edge outlets only. Its frozen
    # constructor supports interior receiving context. Preserve its named
    # recipe, noise, taper and limits and supply the native sanctioned sinks.
    targets = cfg["targets"]
    form = dict(plains.NETWORK_FIRST_PLAINS_FORMS[FORM])
    relief = targets["relief_1km_mw_m"]
    design = relief * form.pop("design_over_relief_target")
    noise, info = plains.district_metric_noise(frame, cfg["seed"], targets["structure_hurst"],
                                              execution_scope=scope)
    _, geometry = plains.district_latlon_geometry(frame, base.shape)
    result, stages, report = network_first.construct(
        base, authored & ~context, context, ports, geometry, noise, distance,
        targets=targets, max_raise_m=2.*relief, max_lower_m=1.55*relief,
        taper_m=cfg["taper_m"], design_relief_m=design, **form)
    return result, stages, report, info


def generate(root, out):
    pre = read(D / "PREFLIGHT.json")
    assert pre["passed"] and read(D / "CONTROL.json")["attempts_started"] == 1
    for rel, expected in pre["pinned"].items():
        assert sha(root / rel) == expected, rel
    assert pre["candidate_sha256"] == sha(Path(__file__))
    prep_path = D / pre["prepared_file"]
    assert sha(prep_path) == pre["prepared_sha256"]
    rec = inputs(root)
    cfg = rec["plain"]
    binding = read(RC / "bind_r1/out/C2.json")
    ch = read(RC / "chart_r2/out/CHART.json")
    base, fixed, owner = load_chart(RC / "chart_r2/out/CHART.npz", ch["chart_sha256"])
    split = pre["plain_first_col"]
    assert (owner[:,:split] == 8).all() and (owner[:,split:] == 24).all()
    frame = pre["plain_frame"]
    scope = pre["execution_scope"]
    full_geo, _ = plains.district_latlon_geometry(pre["full_frame"], base.shape)
    y, x = np.ogrid[:base.shape[0], :split]
    lat, lon = full_geo.latlon(y,x)
    toe_lat, toe_lon = full_geo.latlon(y, split-1)
    toe = 1000.*metric.gc_km(lat,lon,toe_lat,toe_lon)
    toe[:,-1] = 0.
    rows = pre["front_axis_rows"]
    valley = np.minimum.reduce([1000.*metric.gc_km(lat,lon,*full_geo.latlon(row,x)) for row in rows])
    front_cfg = rec["contact"]["front"]
    z = carve_front(base[:,:split].astype(np.float32),toe,valley,fixed[:,:split],
                    width_m=1000.*rec["contact"]["width_km"][0],
                    wavelength_m=1000.*front_cfg["fabric_wavelength_km"],
                    relief_m=front_cfg["fabric_amp_m"],enabled=True)
    front = apply_carver_delta(base[:,:split],z,fixed[:,:split])
    np.save(out / "FRONT.npy",front,allow_pickle=False)
    write(out/"FRONT.json",dict(sha256=sha(out/"FRONT.npy"),axis_rows=rows,toe_col=split-1,
          width_m=1000.*rec["contact"]["width_km"][0],wavelength_m=1000.*front_cfg["fabric_wavelength_km"],
          relief_m=front_cfg["fabric_amp_m"],changed=int(np.count_nonzero(front!=base[:,:split]))))
    with np.load(prep_path, allow_pickle=False) as f:
        ctx, ports, dist = f["context"], f["ports"], f["distance_m"]
    assert np.all(ctx[fixed[:,split:]]) and np.all(ctx[ports])
    raw, stages, report, noise_info = construct_plain(base[:,split:].astype(np.float32),
        np.zeros_like(ctx),ctx,ports,frame,scope,dist,cfg)
    plain = apply_carver_delta(base[:,split:],raw,ctx)
    # Retain the producer stages even if a diagnostic gate is held.
    np.savez_compressed(out/"PLAIN_STAGES.npz",**stages)
    np.save(out/"PLAIN.npy",plain,allow_pickle=False)
    eligible = dist >= cfg["taper_m"]
    np.save(out/"PLAIN_MEASURE_MASK.npy",eligible,allow_pickle=False)
    final = np.column_stack((front,plain))
    assert np.array_equal(final[fixed].view(np.uint64),base[fixed].view(np.uint64))
    np.save(out/"TERRAIN.npy",final,allow_pickle=False)
    diff = plain-base[:,split:]
    relief = cfg["targets"]["relief_1km_mw_m"]
    write(out/"GENERATION.json",dict(attempt=24,terrain_sha256=sha(out/"TERRAIN.npy"),
        plain_sha256=sha(out/"PLAIN.npy"),front_sha256=sha(out/"FRONT.npy"),
        plain_measure_mask_sha256=sha(out/"PLAIN_MEASURE_MASK.npy"),
        plain_stages_sha256=sha(out/"PLAIN_STAGES.npz"),shape=list(final.shape),
        fixed_cells=int(fixed.sum()),plain_frame=frame,execution_scope=scope,targets=cfg["targets"],
        d02=read(out/"FRONT.json"),d09=dict(form=FORM,seed=cfg["seed"],taper_m=cfg["taper_m"],
        context_cells=int(ctx.sum()),receiving_cells=int(ports.sum()),constructor=report,noise_geometry=noise_info,
        max_raise_m=2.*relief,max_lower_m=1.55*relief,observed_max_raise_m=float(diff.max()),
        observed_max_lower_m=float(-diff.min()),changed_cells=int(np.count_nonzero(diff)),
        component_drainage_pass=report["drains_by_construction"]),
        seam_witnesses=[r["l8_port"] for r in binding["witnesses"]],scientific_acceptance=False))


if __name__ == "__main__":
    p=argparse.ArgumentParser()
    for k in ("root","work","out"):
        p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(exist_ok=True)
    try:
        generate(a.root,a.out)
    except Exception:
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
