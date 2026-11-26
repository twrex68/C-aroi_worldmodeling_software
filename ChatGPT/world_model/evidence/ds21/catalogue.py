"""One bounded catalogue pass for the three existing D-43 windows.

Raw replies are retained with request identities. The Australian map preview
is used only for its availability mask. It supplies no terrain observations.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import ssl
import time
from urllib.parse import urlencode, urljoin
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

import certifi
from PIL import Image
import numpy as np


def main(out):
    windows = json.loads((Path(__file__).resolve().parent.parent/"lv18/WINDOWS.json").read_text(encoding="utf-8-sig"))["targets"]
    calls = []
    used = 0
    start = time.monotonic()
    ctx = ssl.create_default_context(cafile=certifi.where())
    def get(label, url, limit=350000):
        nonlocal used
        entry = dict(label=label, url=url)
        calls.append(entry)
        cap = min(limit, 4750000-used)
        if cap <= 0 or time.monotonic()-start > 250:
            entry["error"] = "bounded catalogue stop"
            return b""
        try:
            req = Request(url, headers={"User-Agent":"Cearoi geospatial research/1.0"})
            with urlopen(req, context=ctx, timeout=min(15., 260.-(time.monotonic()-start))) as reply:
                data = reply.read(cap)
                used += len(data)
                entry.update(status=reply.status, final_url=reply.url, content_type=reply.headers.get("Content-Type"),
                             bytes=len(data), limit_reached=len(data)==cap, sha256=hashlib.sha256(data).hexdigest())
                (out/(label+".response")).write_bytes(data)
                return data
        except Exception as exc:
            entry["error"] = repr(exc)
            return b""

    captures = {}
    hu = get("hu_ddm", "https://inspire.lechnerkozpont.hu/inspire/elevation-dem/HU.EL.DEM2022NFO.html")
    get("hu_lidar","https://data.lechnerkozpont.hu/adatkor/lidar-alapu-domborzatmodell")
    get("hu_national", "https://lechnerkozpont.hu/oldal/domborzatmodell")
    captures["eu_alfold"] = dict(sample_4293_ha=b"4293" in hu, bbox=windows["eu_alfold"]["bbox"])

    ar_url = "https://dnsg.ign.gob.ar/apps/mapas-geodesia/mde_mapa_geoserver.php"
    ar = get("ar_index", ar_url).decode("utf-8",errors="replace")
    get("ar_faq","https://www.ign.gob.ar/NuestrasActividades/Geodesia/ModeloDigitalElevaciones/faq")
    get("ar_products","https://www.ign.gob.ar/NuestrasActividades/Fotogrametria/ProductosYServicios")
    # Read local viewer scripts that advertise geodetic layers. Exclude UI libraries.
    for i,src in enumerate(re.findall(r'<script[^>]*src\s*=\s*["\']([^"\']+)', ar, re.I)):
        if re.search(r'mde|mdt|capas|layers|mapa_geodesia',src,re.I) and not re.search('jquery|leaflet|google', src,re.I):
            ar += "\n"+get("ar_script_"+str(i),urljoin(ar_url,src),180000).decode("utf-8",errors="replace")
    servers = ["https://wms.ign.gob.ar/geoserver"]
    for candidate in re.findall(r"""https?://[^\s"'<>]+?(?:geoserver|GeoServer)""", ar):
        if ".ign.gob.ar/" in candidate:
            servers.insert(0,candidate.replace("http://","https://"))
    server_seen = []
    layers = []
    for server in dict.fromkeys(servers):
        if len(server_seen)>=3: break
        server_seen.append(server)
        xml = get("ar_caps_"+str(len(server_seen)),server+"/ows?service=WFS&version=1.0.0&request=GetCapabilities",660000)
        # A large capabilities document may reach the cap. Complete Name
        # elements already returned are still valid candidate layer names.
        names = re.findall(rb"<(?:\w+:)?Name>([^<>]+)</(?:\w+:)?Name>",xml)
        names = [x.decode(errors="replace") for x in names if re.search(rb'md[et]|modelo_digital|aerofoto',x,re.I)]
        advertised = re.findall(r"""[\w.-]+:[\w.-]*(?:md[et]|fotogram)[\w.-]*""",ar,re.I)
        for name in dict.fromkeys(names+advertised):
            if len(layers)>=25: break
            key=dict(server=server,name=name)
            if key in layers: continue
            layers.append(key)
            bbox=",".join(map(str,windows["sa_pampas"]["bbox"]))
            query=dict(service="WFS",version="1.0.0",request="GetFeature",typeName=name,
                       bbox=bbox+",EPSG:4326",srsName="EPSG:4326",outputFormat="application/json",maxFeatures=50)
            body=get("ar_features_"+str(len(layers)),server+"/ows?"+urlencode(query),90000)
            try:
                features=json.loads(body)["features"]
                key.update(count=len(features), properties=[f["properties"] for f in features][:12])
            except (KeyError,ValueError):
                key["response_excerpt"]=body[:250].decode(errors="replace")
    captures["sa_pampas"]=dict(bbox=windows["sa_pampas"]["bbox"],servers=server_seen,layers=layers)

    ga="https://services.ga.gov.au/gis/rest/services/DEM_LiDAR_5m_2025/MapServer"
    wcs=ga.replace("/rest/","/")+"/WCSServer"
    get("au_wcs_record","https://ecat.ga.gov.au/geonetwork/srv/api/records/22be4b55-2466-4320-e053-10a3070a5236/formatters/xml")
    get("au_product","https://researchdata.edu.au/digital-elevation-model-metre-grid/3408984")
    get("au_5m_layer",ga+"?f=json")
    get("au_layer_metadata",ga+"/0/metadata",300000)
    caps=get("au_wcs_caps",wcs+"?service=WCS&request=GetCapabilities&version=1.0.0")
    ids = re.findall(rb"<(?:\w+:)?name>([^<]+)<",caps)
    coverages=[v.decode() for v in ids if re.fullmatch(rb"(?:\d+|[^<>]*DEM[^<>]*)",v,re.I)]
    for i,c in enumerate(coverages[:2]):
        get("au_describe_"+str(i),wcs+"?"+urlencode(dict(service="WCS",version="1.0.0",request="DescribeCoverage",coverage=c)))
    vic="https://discover.data.vic.gov.au/api/3/action/package_show?id="
    for short,slug in [("footprints","vicmap-elevation-1m-digital-elevation-model-dem-footprints"),("state10","vicmap-elevation-dem-10m")]:
        get("au_vic_"+short,vic+slug,200000)
    # A transparent export exposes the coverage footprint at the requested
    # box. Do not treat the national bounding rectangle as lidar coverage.
    box=windows["au_riverine"]["bbox"]
    ratio=(box[2]-box[0])/(box[3]-box[1])
    width,height=1000,round(1000/ratio)
    query=dict(bbox=",".join(map(str,box)),bboxSR=4326,imageSR=4326,size=f"{width},{height}",
               format="png32",transparent="true",layers="show:0",f="image")
    mask=get("au_5m_footprint",ga+"/export?"+urlencode(query),1050000)
    footprint={}
    try:
        with Image.open(io.BytesIO(mask)) as im:
            assert im.mode=="RGBA" and im.size==(width,height)
            alpha=np.asarray(im)[:,:,3]
            footprint=dict(size=[width,height],covered=int((alpha>0).sum()),pixels=alpha.size,
                           fully_opaque=bool((alpha==255).all()),empty=int((alpha==0).sum()))
    except Exception as exc:
        footprint["error"]=repr(exc)
    captures["au_riverine"]=dict(bbox=box,coverage_ids=coverages,coverage_preview=footprint)
    report=dict(calls=calls,sites=captures,metadata_reply_bytes=used,retained_full_response_limit=4750000,
                window_source="lv18/WINDOWS.json",source_admission=False)
    (out/"CATALOGUE.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    for key in ("root","work","out"):
        parser.add_argument("--"+key,type=Path,required=True)
    a=parser.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    main(a.out)
