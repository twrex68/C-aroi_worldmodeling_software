"""Vary only the cross-channel bank ramp on the two full-strength D-67 fixtures."""
import argparse
from pathlib import Path
import traceback

import numpy as np

from cearoi_metric_v1 import RADIUS_KM, unit_xyz
from world_model.evidence.cw21.fixture import RELIEF_M, bank_shape
from world_model.evidence.sb21.fixture import ANGLE, constraints, drainage_context, smooth
from world_model.evidence.sq21.axis import load_join, saved
from world_model.evidence.sq21.correct import taper, write
from world_model.evidence.tv21.find import position
from world_model.evidence.tv21.fixtures import supported_profile

D = Path(__file__).resolve().parent
CONTROL_M = 200


def section_coordinates(reader, station, bounds):
    # Same local physical coordinates as the frozen bank_shape.
    points = np.asarray(station["profile_chart_yx"])
    section = unit_xyz(*position(reader, *points[[0,40,80]].T))
    center = section[1]
    normal = section[2] - section[0]
    normal -= center * (normal @ center)
    normal /= np.linalg.norm(normal)
    along = np.cross(center,normal)
    y0,y1,x0,x1 = bounds
    yy,xx = np.ogrid[y0:y1,x0:x1]
    local = (unit_xyz(*position(reader,yy,xx))-center) * (1000.*RADIUS_KM)
    return abs(local @ normal), abs(local @ along)


def bank_weight(across, reach, ramp_m=CONTROL_M):
    return taper(across/ramp_m) * taper((2300.-across)/300.) * taper((500.-reach)/300.)


def retained_record(root, round_name, relative):
    directory = D.parent/round_name
    path = directory/relative
    inventory = saved.read(directory/"checkpoint/RETENTION.json")
    entry, = [r for r in inventory["files"] if r["path"]==path.relative_to(root).as_posix()]
    return saved.read(saved.pinned(path,entry["sha256"]))


def choose_second(control, first):
    widths = np.array([first[k]["width_m"] for k in ("1000","2000")])
    if np.all((181. <= widths) & (widths <= 183.)) and first["1000"]["incision_m"] >= 65.2:
        return None, "First setting reached all three dimensional aims."
    original = np.mean([v["width_m"] for v in control.values()])
    response = (original-widths.mean())/100.
    if response <= 0.:
        return 50, "Width did not decrease on average. Test the one-sample ramp."
    estimate = 100.+(182.-widths.mean())/response
    second = int(np.clip(np.rint(estimate),50,199))
    if second == 100:
        second = 99 if widths.mean()>=182. else 101
    return second, f"Secant estimate {estimate:.6f} m from the mean of the two span widths."


def run(root,out):
    subject = retained_record(root,"tv21","fixtures_r1/out/FIXTURES.json")
    prior = retained_record(root,"sb21","fixture_r1/out/FIXTURES.json")
    station = subject["selected"]
    assert ANGLE == 30. and RELIEF_M == 110.
    reader,terrain,proof = load_join(root)
    graph,labels,paths = drainage_context(reader,terrain,proof,station)
    cases = [dict(name=c["name"],bounds=c["bounds"],settings={}) for c in subject["cases"]]
    def measure_ramp(ramp):
        for case,old,record in zip(subject["cases"],prior["cases"],cases,strict=True):
            y0,y1,x0,x1 = bounds = case["bounds"]
            assert bounds==old["bounds"] and old["name"]==case["name"]
            path = D.parent/"tv21/fixtures_r1/out"/case["input_file"]
            with np.load(saved.pinned(path,case["input_sha256"])) as inp:
                base,parent = inp["baseline"],inp["parent"]
                assert base.tobytes()==terrain[y0:y1,x0:x1].tobytes()
                across,reach = section_coordinates(reader,station,bounds)
                weight = bank_weight(across,reach,ramp)
                if ramp == CONTROL_M:
                    assert weight.tobytes()==bank_shape(reader,station,bounds).tobytes()
                assert np.all(weight[inp["crop_ring"]]==0.)
                cap = weight*np.maximum(0.,parent+RELIEF_M-base)
                cap[inp["fixed"]] = 0.
                sy,sx = station["station_chart_yx"]
                cap[sy-y0,sx-x0] = 0.
                y,x = np.nonzero(cap>1.e-7)
                limits = constraints(reader,terrain,graph,labels,paths,y+y0,x+x0)
                field,solver = smooth(base,y,x,cap[y,x],limits,1.)
                if ramp==CONTROL_M:
                    historical = old["settings"]["full"]
                    p = D.parent/"sb21/fixture_r1/out"/historical["file"]
                    assert field.tobytes()==np.load(saved.pinned(p,historical["sha256"])).tobytes()
                assert field[inp["fixed"]].tobytes()==base[inp["fixed"]].tobytes()
                file = out/f"ramp_{ramp}_{case['name']}.npy"
                np.save(file,field,allow_pickle=False)
                profile = supported_profile(field,inp["primary_fixed"],inp["profile_chart_yx"],bounds)
                record["settings"][str(ramp)] = dict(file=file.name,sha256=saved.digest(file),
                    dimensions=profile["measure"],solver=solver,edited_cells=int(np.count_nonzero(field!=base)))

    measure_ramp(CONTROL_M)
    measure_ramp(100)
    active = [100]
    first = cases[0]["settings"]["100"]["dimensions"]
    assert first == cases[1]["settings"]["100"]["dimensions"]
    second,selection = choose_second(cases[0]["settings"]["200"]["dimensions"],first)
    if second is not None:
        measure_ramp(second)
        active.append(second)
    write(out/"FIXTURES.json",dict(cases=cases,control_ramp_m=CONTROL_M,active_ramps_m=active,
          second_selection=selection,terrain_sha256=proof["terrain"]["file_sha256"],attempt_27_held=True))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for key in ("root","work","out"):
        parser.add_argument("--"+key,type=Path,required=True)
    a=parser.parse_args()
    a.out.mkdir(exist_ok=True)
    try:
        run(a.root,a.out)
    except Exception:
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
