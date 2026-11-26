"""Retain the two mapped European geosite extents at the frozen gorge locations."""
import argparse
from html.parser import HTMLParser
import io
import json
from pathlib import Path
from urllib.parse import urlencode, urljoin, urlsplit
from zipfile import ZipFile
import xml.etree.ElementTree as ET

from acquire import MEASURES_SHA256, digest, verified_windows_response


DREAL="https://www.auvergne-rhone-alpes.developpement-durable.gouv.fr/les-geosites-en-auvergne-rhone-alpes-a10155.html"
IGME="https://mapas.igme.es/gis/rest/services/BasesDatos/IGME_IELIG/MapServer/0/query"


class Links(HTMLParser):
    def handle_starttag(self,tag,attrs):
        href=dict(attrs).get("href","")
        if tag=="a" and "sites_geol_publics" in href and href.lower().endswith(".zip"):
            self.href=href


def fetch(root,out,trail,url,folder,cap):
    directory=out/folder
    with verified_windows_response(url,cap,directory,request_seconds=13):
        pass
    path=directory/"response.bin"
    trail.append(dict(path=path.relative_to(root).as_posix(),sha256=digest(path),url=url,bytes=path.stat().st_size))
    return path


def france(root,out,trail):
    page=fetch(root,out,trail,DREAL,"dreal_index",700000)
    parser=Links()
    parser.feed(page.read_text(encoding="utf8",errors="replace"))
    link=urljoin(DREAL,parser.href)
    assert urlsplit(link).hostname==urlsplit(DREAL).hostname
    archive=fetch(root,out,trail,link,"dreal_archive",4000000)
    features=[]
    with ZipFile(archive) as source:
        for member in source.infolist():
            if not member.filename.lower().endswith((".kml",".kmz")) or member.file_size>8000000:
                continue
            data=source.read(member)
            if member.filename.lower().endswith(".kmz"):
                with ZipFile(io.BytesIO(data)) as inner:
                    kml=next(k for k in inner.infolist() if k.filename.lower().endswith(".kml") and k.file_size<8000000)
                    data=inner.read(kml)
            k="{http://www.opengis.net/kml/2.2}"
            doc=ET.fromstring(data)
            for mark in doc.iter(k+"Placemark"):
                details=" ".join(mark.itertext())
                if "RHA0325" not in details and "RHA-74441" not in details:
                    continue
                polygons=[]
                for polygon in mark.iter(k+"Polygon"):
                    rings=[]
                    for tag in ("outerBoundaryIs","innerBoundaryIs"):
                        for boundary in polygon.findall(k+tag):
                            coords=boundary.find(".//"+k+"coordinates").text
                            rings.append([list(map(float,s.split(",")[:2])) for s in coords.split()])
                    polygons.append(rings)
                if polygons:
                    features.append(dict(type="Feature",id="RHA0325",properties=dict(code="RHA0325",name=mark.findtext(k+"name")),
                                         geometry=dict(type="MultiPolygon",coordinates=polygons)))
    if not features:
        raise ValueError("No RHA0325 polygon in KML inventory. See retained source archive.")
    path=out/"RHA0325.geojson"
    path.write_text(json.dumps(dict(type="FeatureCollection",numberMatched=len(features),features=features)),encoding="utf8")
    return path,link


def main(root,out):
    trail=[]
    records=[]
    for site,key,epsg,fmt in (("pallars_prepyrenees","igme_geosite",25831,"arcgis_json"),("bauges","dreal_geosite",4326,"wfs_json")):
        rec=dict(site=site,key=key,format=fmt,epsg=epsg,semantic="geosite_extent")
        try:
            if key=="igme_geosite":
                url=IGME+"?"+urlencode(dict(where="CODIGO='CAT11902'",returnGeometry="true",outSR=epsg,outFields="*",f="json"))
                path=fetch(root,out,trail,url,key,1000000)
                body=json.loads(path.read_bytes())
                assert body["geometryType"]=="esriGeometryPolygon" and len(body["features"])==1
                rec["edition"]="IGME IELIG, frozen CAT11902 inventory response"
            else:
                path,url=france(root,out,trail)
                rec["edition"]="DREAL AuRA 2025 regional public geosite inventory, RHA0325"
            rec.update(url=url,status="RETAINED",path=path.relative_to(root).as_posix(),sha256=digest(path),bytes=path.stat().st_size)
        except Exception as e:
            rec.update(status="REQUEST_OR_EXTRACTION_HELD",reason=f"{type(e).__name__}: {e}")
        records.append(rec)
    body_bytes=sum(p.stat().st_size for p in out.rglob("response.bin"))
    (out/"ACQUISITION.json").write_text(json.dumps(dict(measures_sha256=MEASURES_SHA256,responses=records,
        fetched_sources=trail,retained_payload_bytes=body_bytes),indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for arg in ("root","out","work"):
        p.add_argument("--"+arg,type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(exist_ok=True)
    main(a.root,a.out)
