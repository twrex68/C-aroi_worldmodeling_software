"""Retain the park's interpretation and the IGN attributes for the mapped bridge."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlencode
from pyproj import Transformer

from world_model.evidence.tv21.recover import request, digest, read, HERE


def collect(root,out):
    first=read(HERE/"acquire_r1/out/ACQUISITION.json")
    assert read(HERE/"ACQUISITION_RELEASE.json")["decision"]=="D-64"
    ref=read(HERE/"reference_r1/out/REFERENCE.json")
    site=next(r for r in ref["sites"] if r["id"]=="bauges")
    x,y=Transformer.from_crs(site["crs"],2154,always_xy=True).transform(*site["mapped_crossing"]["center_en"])
    box=[int(x-600),int(y-600),int(x+601),int(y+601)]
    base="https://geoparc.parcdesbauges.com/geosite/"
    query=dict(service="WFS",version="2.0.0",request="GetFeature",typeNames="BDTOPO_V3:troncon_de_route",
               bbox=",".join(map(str,box))+",EPSG:2154",srsName="EPSG:2154",count=1000,outputFormat="application/json")
    urls=[
        ("park_cluse",base+"cluse-de-bange/","official_html","structural_context"),
        ("park_canyon",base+"canyon-du-cheran-au-pont-de-labime/","official_html","structural_context"),
        ("pont_inventory","https://patrimoine.auvergnerhonealpes.fr/dossier/pdf/557922b2-24e6-42c7-b4ea-c7efc48001ff/pont-suspendu-dit-pont-de-l-abime.pdf","official_pdf","landmark_context"),
        ("pont_roads","https://data.geopf.fr/wfs/ows?"+urlencode(query),"wfs_json","bridge_landmark")]
    records=[]
    for key,url,fmt,role in urls:
        row=dict(key=key,site="bauges",format=fmt,semantic=role,epsg=2154,bbox=box,url=url)
        try:
            data=request(url,5_000_000,("--location",))
            if fmt=="official_html":
                assert b"<html" in data.lower() and b"Ch" in data
            elif fmt=="official_pdf":
                assert data.startswith(b"%PDF")
            else:
                features=json.loads(data)
                assert features["numberMatched"]==features["numberReturned"]==len(features["features"])
            p=out/(key+{"official_html":".html","wfs_json":".geojson","official_pdf":".pdf"}[fmt])
            p.write_bytes(data)
            row.update(path=p.relative_to(root).as_posix(),bytes=len(data),sha256=digest(p),status="RETAINED")
        except Exception as exc:
            row.update(status="REQUEST_FAILED",failure=str(exc))
        records.append(row)
    dest=dict(decision="D-64",site="bauges",bbox_2154=first["bbox_2154"],
              frozen_measurements_sha256=first["frozen_measurements_sha256"],responses=records)
    (out/"ACQUISITION.json").write_text(json.dumps(dest,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("root","work","out"):
        p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    collect(a.root,a.out)
