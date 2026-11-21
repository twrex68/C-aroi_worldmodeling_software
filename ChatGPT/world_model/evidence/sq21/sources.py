"""Audit raw elevation measurements and the section table against its individual contributor records."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np
from world_model.evidence.fq21.verify import check_reference, independent_measure, read, sha, write


def review(root, directory):
    ev=root/"ChatGPT/world_model/evidence"
    q=read(directory/"QUALIFICATION.json")
    samples_path=directory/"SAMPLE_OVERLAYS.json"
    assert sha(samples_path)==q["sample_overlays_sha256"]
    sample_sets={(r["site"],r["station_m"]):r for r in read(samples_path)["overlays"]}
    original=ev/"fq21/measure_r1/out/MEASURES.json"
    assert sha(original)==q["frozen_measurements_sha256"]
    measures=read(original)
    count=check_reference(root,measures)
    aggregate=[]
    for site,record in zip(q["sites"],measures["reference"]):
        assert site["id"]==record["id"]
        hashes=0
        for layer in site["sources"]:
            if layer.get("path") and layer.get("sha256"):
                assert sha(root/layer["path"])==layer["sha256"],layer["key"]
                hashes+=1
        profiles={p["station_m"]:p for p in record["profiles"]}
        category_counts=Counter()
        floor_counts=Counter()
        measured=0
        graded=0
        for row in site["sections"]:
            span=row["half_span_m"]
            raw=sample_sets[(site["id"],row["station_m"])]["samples"]
            assert len(raw)==len(profiles[row["station_m"]]["elev_m"])==81
            assert [r["elevation_m"] for r in raw]==profiles[row["station_m"]]["elev_m"]
            section=[r for r in raw if abs(r["offset_m"])<=span]
            assert len(section)==row["required_samples"]
            status,w,d=independent_measure([r["elevation_m"] for r in raw],span)
            expected=row["measurement"]
            assert expected["status"]==status
            if status=="measured":
                assert abs(w-expected["width_m"])<1e-6 and abs(d-expected["incision_m"])<1e-8
                measured+=1
            marked,at_floor=set(),set()
            for key,c in row["overlay_counts"].items():
                n=sum(r["overlays"][key]["intersects"] for r in section)
                focus=sum(r["overlays"][key]["intersects"] for r in section if abs(r["offset_m"])<=400)
                assert n==c["samples_intersected"] and focus==c["floor_search_samples"]
                if n:
                    marked.add(c["semantic"])
                if focus:
                    at_floor.add(c["semantic"])
            for key in marked:
                category_counts[key]+=1
            for key in at_floor:
                floor_counts[key]+=1
            if row["eligible_for_referee"]:
                graded+=1
                assert status=="measured" and not ({"water","works"} & marked)
            for datum in section:
                x0,y0,x1,y1=datum["contributor_bbox"]
                assert np.isclose(x1-x0,50.) and np.isclose(y1-y0,50.)
                x,y=datum["sample_xy"]
                assert x0-1e-7<=x<=x1+1e-7 and y0-1e-7<=y<=y1+1e-7
        assert len(site["sections"])==12
        aggregate.append(dict(site=site["id"],source_hashes=hashes,measured_spans=measured,assessed_spans=12,
                              referee_eligible=graded,spans_touched=dict(category_counts),
                              spans_with_mark_in_floor_search=dict(floor_counts)))
    assert count==1458==q["exact_sample_readback"]
    assert len(sample_sets)==18 and sum(r["referee_eligible"] for r in aggregate)==q["qualified_section_spans"]
    return dict(raw_heights_reproduced=count,sites=aggregate,section_span_rows=36,
                qualification_sha256=sha(directory/"QUALIFICATION.json"),samples_sha256=sha(samples_path))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for key in ("root","work","out"):
        parser.add_argument("--"+key,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True)
    candidates=sorted(Path(__file__).resolve().parent.glob("references_r*/out/QUALIFICATION.json"))
    if not candidates:
        raise ValueError("Missing complete references job")
    write(args.out/"SOURCE_CHECK.json",review(args.root,candidates[-1].parent))
