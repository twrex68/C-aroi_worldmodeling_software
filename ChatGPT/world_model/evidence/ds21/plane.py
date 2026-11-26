"""One published-form construction on the exact authorized analytical grid."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import traceback

import numpy as np
import cearoi_metric_v1 as planet
import l3_plains_stage_v153 as producer
from world_model.district_carver import NETWORK_FIELD_DTYPES, assess_generated_morphology
from world_model.district_descriptors_v5 import generated_metric_summary


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, record):
    path.write_text(json.dumps(record, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def experiment(root, out):
    here = Path(__file__).resolve().parent
    ctl = read(here / "CONTROL.json")
    n = {"plane50": 1001, "plane100": 2001}[os.environ["CEAROI_DS21_JOB"]]
    shape = (n, n)
    bf = here.parent / "bf14/baseline_r1/out/CONFIG.json"
    lf = here.parent / "lf20/probe_r2/out/REPORT.json"
    registered = root / "ChatGPT/world_model/profiles/level_plain_registered_ranges_v1.json"
    config, frozen = read(bf), read(lf)
    ranges = read(registered)["referee_ranges"]
    assert ranges == frozen["registered_ranges"] and frozen["construction"]["form"] == ctl["form"]
    assert producer.NETWORK_FIRST_PLAINS_FORMS[ctl["form"]]["texture_share"] == .2
    # Keep the bf14 latitude step, and use the widest (southern) parallel to
    # bound east-west spacing. One ppm margin also covers float32 metric steps.
    north = config["frame"]["lat_n"]
    dy = min(config["frame"]["dlat_deg"], .05 / planet.KM_PER_DEG) * .999999
    south = north - n*dy
    dx = .05 * .999999 / (planet.KM_PER_DEG * math.cos(math.radians(south)))
    frame = dict(H=n, W=n, lat_n=north, lon_w=84., dlat_deg=dy, dlon_deg=dx)
    _, metric = producer.district_latlon_geometry(frame, shape)
    row_pitch = np.hypot(metric["gyy"][:,0], metric["gxy"][:,0]).astype(float)*1000
    col_pitch = np.hypot(metric["gyx"][:,0], metric["gxx"][:,0]).astype(float)*1000
    assert max(row_pitch.max(), col_pitch.max()) <= 50.
    # Same pitch arithmetic as the producer. Bind the two exact chart axes
    # before any construction and let the producer recompute them.
    pitch = float(min(np.min(np.hypot(metric["gyy"], metric["gxy"])),
                      np.min(np.hypot(metric["gyx"], metric["gxx"])))) * 1000.
    east, northing, chart = producer.district_metric_chart(frame)
    chart_shape = [int(np.ceil(np.ptp(axis)/pitch+2.))+3 for axis in (northing, east)]
    scope = dict(metric_frame=frame.copy(), main_shape=[n,n], chart_shape=chart_shape)
    assert math.prod(chart_shape) <= ctl["sizes"][str(n)]
    assert producer.district_execution_limits(shape, frame, None)[0] == 262144 < n*n
    assert producer.district_execution_limits(shape, frame, scope) == (n*n, math.prod(chart_shape))
    # Signed great-circle distance measured along the NW normal at the
    # central sample. Its surface gradient has unit norm across the sphere.
    radius = planet.RADIUS_KM*1000.
    signed_distance = radius*np.arcsin((northing-east)/(math.sqrt(2.)*radius))
    base = (300. + .000060*signed_distance).astype("float32")
    del east, northing, signed_distance
    context = np.zeros(shape, bool)
    context[[0,-1],:] = True
    context[:,[0,-1]] = True
    ports = np.zeros(shape, bool)
    ports[-1,:] = True
    authored = np.zeros(shape, bool)
    mask = producer.district_control_distance(authored, context, frame) >= 1000.
    scope_record = dict(scope=scope, seed=ctl["seed"], radius_km=planet.RADIUS_KM,
        row_spacing_m=[float(row_pitch.min()),float(row_pitch.max())],
        column_spacing_m=[float(col_pitch.min()),float(col_pitch.max())],
        centre_spans_km=[float((n-1)*row_pitch[n//2]/1000),float((n-1)*col_pitch[n//2]/1000)],
        chart=chart, form=ctl["form"], texture_share=.2, control_sha256=digest(here/"CONTROL.json"),
        bf14_sha256=digest(bf), lf20_sha256=digest(lf), producer_sha256=digest(Path(producer.__file__)),
        registered_sha256=digest(registered), worker_sha256=digest(Path(__file__)), targets=frozen["targets"],
        registered_ranges=ranges, construction=frozen["construction"], analytical_only=True)
    write(out / "SCOPE.json", scope_record)
    z, stages, gen = producer.carve_reference_district_network_first_form(
        base, authored, context, ports, dict(frozen["targets"]), seed=ctl["seed"], taper_m=1000.,
        enabled=True, metric_frame=frame, execution_scope=scope, construction=dict(frozen["construction"]))
    fields = dict(height_m=z, baseline_m=base, authored_fixed=authored, context_fixed=context,
                  outlets=ports, measurement_mask=mask, **stages)
    assert {k:str(v.dtype) for k,v in fields.items()} == NETWORK_FIELD_DTYPES
    archive = out / "FIELDS.npz"
    np.savez(archive, **fields)
    summary = generated_metric_summary(z, mask, frame, execution_scope=scope)
    gate = assess_generated_morphology(summary["metrics"], ranges, complete_support=summary["complete_contributor_support"])
    with np.load(archive, allow_pickle=False) as saved:
        assert set(saved.files) == set(fields)
        identical = all(np.array_equal(saved[k], v) for k,v in fields.items())
    integrity = bool(identical and gen["component_drainage_pass"] and
                     np.all(z >= stages["lower_m"]) and np.all(z <= stages["upper_m"]) and
                     np.array_equal(z[context], base[context]))
    write(out / "RESULT.json", dict(integrity=integrity, gate=gate, summary=summary, generation=gen,
          archive_sha256=digest(archive), fields=list(fields), readback_exact=identical))
    if not integrity:
        raise ValueError("Construction integrity stop")
    print(json.dumps(dict(n=n, gate=gate["passed"], integrity=integrity)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for arg in ("root", "work", "out"):
        parser.add_argument("--"+arg, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    try:
        experiment(args.root, args.out)
    except Exception:
        (args.out / "FAILURE.txt").write_text(traceback.format_exc(), encoding="utf-8")
        raise
