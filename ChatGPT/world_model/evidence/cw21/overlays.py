"""Bound the official IGN water, works, ortho and capture dates to one requested headwater."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import traceback
from urllib.parse import urlencode

import numpy as np
from pyproj import Transformer
from world_model.evidence.tv21.recover import request

D=Path(__file__).resolve().parent


def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def acquire(root,out):
    scope=read(D.parent/"cv21"/"NATIVE_SCOPE.json")
    approval=read(out.parent.parent/"ACQUISITION_RELEASE.json")
    assert approval["decision"]=="D-66" and approval["station_en"]==scope["station_en"]
    wfile=root/scope["witness_file"]
    assert hashlib.sha256(wfile.read_bytes()).hexdigest()==scope["witness_sha256"]
    selected=next(w for w in read(wfile)["witnesses"] if w["candidate_id"]==scope["candidate_id"])
    assert selected["station_en"]==scope["station_en"]
    obs=selected["observations"]
    tx=Transformer.from_crs(scope["projected_epsg"],2154,always_xy=True)
    xy=np.column_stack(tx.transform(*np.array([row["exact_projected_xy"] for row in obs]).T))
    box=[*np.floor(xy.min(axis=0)-160).astype(int).tolist(), *np.ceil(xy.max(axis=0)+160).astype(int).tolist()]
    sizes=0
    rows=[]
    def fetch(key,role,kind,endpoint,params,limit,bbox,**extra):
        nonlocal sizes
        url=endpoint+"?"+urlencode(params)
        rec=dict(site="bauges",key=key,semantic=role,format=kind,bbox=bbox,epsg=2154,url=url,**extra)
        rows.append(rec)
        try:
            data=request(url,min(limit,32_000_000-sizes))
            if kind=="ortho_jpeg":
                assert data[:2]==bytes.fromhex("ffd8")
            else:
                reply=json.loads(data)
                assert isinstance(reply["features"],list)
                assert reply["numberMatched"]==reply["numberReturned"]==len(reply["features"])
                rec["feature_count"]=len(reply["features"])
            file=out/(key+(".jpg" if kind=="ortho_jpeg" else ".geojson"))
            file.write_bytes(data)
            sizes+=len(data)
            rec.update(status="RETAINED",path=file.relative_to(root).as_posix(),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
        except Exception as exc:
            rec.update(status="REQUEST_FAILED",failure=repr(exc))
        (out/"ACQUISITION.json").write_text(json.dumps(dict(decision="D-66",station_en=scope["station_en"],bbox_2154=box,
                 responses=rows),indent=2,ensure_ascii=False)+"\n",encoding="utf8")

    def wfs(key,layer,role,limit,fields=None):
        params=dict(service="WFS",version="2.0.0",request="GetFeature",typeNames="BDTOPO_V3:"+layer,
                    bbox=",".join(map(str,box))+",EPSG:2154",srsName="EPSG:2154",outputFormat="application/json",count=12000)
        if fields:
            params["propertyName"]=fields
        fetch(key,role,"wfs_json","https://data.geopf.fr/wfs/ows",params,limit,box,layer=params["typeNames"])
    date="cleabs,geometrie,nature,date_creation,date_modification"
    wfs("water_areas","surface_hydrographique","water",4000000,date+",persistance")
    wfs("water_segments","troncon_hydrographique","water",4000000)
    wfs("water_axes","cours_d_eau","water",3700000,"cleabs,geometrie,toponyme,date_creation,date_modification,caractere_permanent")
    wfs("roads","troncon_de_route","works",4000000,date+",largeur_de_chaussee,position_par_rapport_au_sol")
    wfs("buildings","batiment","works",3000000,date)
    wfs("linear_works","construction_lineaire","works",1700000,date)
    wfs("surface_works","construction_surfacique","works",1200000,date)
    wfs("rail","troncon_de_voie_ferree","works",700000)
    wfs("reservoirs","reservoir","works",600000)
    def ortho(key,bb,mpp,limit):
        dims=[min(4096,math.ceil((bb[k+2]-bb[k])/mpp)) for k in (0,1)]
        fetch(key,"dated_imagery","ortho_jpeg","https://data.geopf.fr/wms-r/wms",dict(service="WMS",version="1.3.0",
              request="GetMap",layers="ORTHOIMAGERY.ORTHOPHOTOS",styles="",crs="EPSG:2154",bbox=",".join(map(str,bb)),
              width=dims[0],height=dims[1],format="image/jpeg"),limit,bb,dimensions=dims)
    ortho("current_orthophoto",box,1.,6800000)
    chips={"floor":40,"bank_minus_outer":37,"bank_minus_inner":38,"bank_plus_inner":41,"bank_plus_outer":42}
    for label,j in chips.items():
        cx,cy=xy[j]
        local=[math.floor(cx)-40,math.floor(cy)-40,math.ceil(cx)+40,math.ceil(cy)+40]
        ortho(label+"_ortho",local,.20,280000)
        fetch(label+"_flight_dates","flight_dates","wfs_json","https://data.geopf.fr/wfs/ows",dict(service="WFS",
              version="2.0.0",request="GetFeature",typeNames="ORTHOIMAGERY.ORTHOPHOTOS.GRAPHE-MOSAIQUAGE:graphe_bdortho",
              bbox=",".join(map(str,local))+",EPSG:2154",srsName="EPSG:2154",outputFormat="application/json",
              propertyName="pva,date_vol",count=100),40000,local)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for key in ("root","work","out"):
        p.add_argument("--"+key,type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:
        acquire(a.root,a.out)
    except Exception:
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
