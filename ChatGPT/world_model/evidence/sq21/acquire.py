"""Fetch only the approved, bounded D02 map overlays."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import time
import traceback
from urllib.parse import urlencode

import numpy as np
from pyproj import Transformer

from c1_etopo_windows_v11 import verified_windows_response


EVIDENCE = Path("ChatGPT/world_model/evidence")
MEASURES_SHA256 = "22b1bf299ae03a95237815561c06cc13203e81222b283064cdfe7a2f042e384c"
WMS_ICGC = "https://geoserveis.icgc.cat/servei/catalunya"
IGN_WFS = "https://data.geopf.fr/wfs/ows"
GNS = ("https://gis.gns.cri.nz/server/rest/services/NZL_GNS_250K_Geology_2023/"
       "NZL_GNS_250K_geology_FeatureService_NZ/FeatureServer")
ECAN = "https://gis1.ecan.govt.nz/arcgis/rest/services/Public/Hydrology/MapServer"
LINZ = "https://services.arcgis.com/xdsHIIxuCWByZiCB/arcgis/rest/services"
NZTA = "https://services.arcgis.com/CXBb7LAjgIIdcsPt/arcgis/rest/services/GEO_MASTER_GIS_Carriageway/FeatureServer"


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def extent(site, epsg):
    """Extent with 150 m around every frozen sample centre."""
    origin = np.asarray(site["origin_en"])
    p = np.array([origin+s*np.asarray(site["along_unit"])+x*np.asarray(site["cross_unit"])
                  for s in (-750., 750.) for x in (-2000., 2000.)])
    tx = Transformer.from_crs(site["projected_epsg"], epsg, always_xy=True)
    lo, hi = p.min(axis=0)-150., p.max(axis=0)+150.
    return tx.transform_bounds(*lo, *hi, densify_pts=21)


def wms(site, key, category, base, layer, epsg, edition=None):
    box = [math.floor(v) if j < 2 else math.ceil(v) for j, v in enumerate(extent(site, epsg))]
    dims = [math.ceil((box[2+j]-box[j])/5) for j in (0, 1)]
    params = dict(service="WMS", request="GetMap", version="1.3.0", layers=layer, styles="",
                  format="image/png", transparent="true", crs=f"EPSG:{epsg}", bbox=",".join(map(str, box)),
                  width=dims[0], height=dims[1])
    return dict(site=site["id"], key=key, semantic=category, format="wms_png", bbox=box,
                dimensions=dims, epsg=epsg, layer=layer, edition=edition, url=base+"?"+urlencode(params))


def wfs(site, key, category, layer):
    dat = [round(v, 3) for v in extent(site, 2154)]
    params = dict(service="WFS", request="GetFeature", version="2.0.0", typeNames=layer,
                  bbox=",".join(map(str, dat))+",EPSG:2154", srsName="EPSG:2154",
                  outputFormat="application/json", count=2500)
    return dict(site=site["id"], key=key, semantic=category, format="wfs_json", bbox=dat, epsg=2154,
                layer=layer, edition="IGN BD TOPO v3 live service", url=IGN_WFS+"?"+urlencode(params))


def arc(site, key, category, base, layer, edition=None):
    box = [round(v, 3) for v in extent(site, 2193)]
    params = dict(f="json", where="1=1", geometry=",".join(map(str, box)),
                  geometryType="esriGeometryEnvelope", inSR=2193, outSR=2193, outFields="*",
                  returnGeometry="true", spatialRel="esriSpatialRelIntersects", resultRecordCount=2500)
    return dict(site=site["id"], key=key, semantic=category, format="arcgis_json", bbox=box, epsg=2193,
                layer=str(layer), edition=edition, url=f"{base}/{layer}/query?"+urlencode(params))


def manifest(measures):
    sites = {r["id"]: r for r in measures["reference"]}
    sp, fr, nz = (sites[key] for key in ("pallars_prepyrenees", "bauges", "canterbury_foothills"))
    yield wms(sp, "icgc_units", "geology_map", f"{WMS_ICGC}/geologia-territorial/wms",
              "unitats-geologiques-50000", 25831, "ICGC territorial geology 1:50,000, service update March 2026")
    yield wms(sp, "icgc_faults", "fault_map", f"{WMS_ICGC}/geologia-territorial/wms",
              "falles-50000", 25831, "ICGC territorial geology 1:50,000, service update March 2026")
    for theme, key, layer in (
        ("water", "icgc_water", "130_hidrografia_p,160_hidrografia_eixos_l"),
        ("works", "icgc_works", "110_transports_p,230_transports_eixos_l,100_construccions_p,140_construccions_passarel-la_p"),
    ):
        yield wms(sp, key, theme, f"{WMS_ICGC}/topografia-territorial/wms", layer, 25831, "RTT v1.0 (2024)")
    yield wms(fr, "brgm_geology", "geology_map", "https://geoservices.brgm.fr/geologie",
              "SCAN_D_GEOL50", 3857, "BRGM geological map sheets 1:50,000; individual sheet edition varies")
    for theme, key, layer in (
        ("water", "ign_water", "surface_hydrographique"), ("water", "ign_water_lines", "cours_d_eau"),
        ("works", "ign_road", "troncon_de_route"), ("works", "ign_buildings", "batiment"),
        ("works", "ign_linear_works", "construction_lineaire"), ("works", "ign_surface_works", "construction_surfacique"),
    ):
        yield wfs(fr, key, theme, "BDTOPO_V3:"+layer)
    yield arc(nz, "gns_units_2023", "geology_units", GNS, 55, "Heron 2023, 4th edition 1:250,000")
    yield arc(nz, "gns_faults_2023", "faults", GNS, 18, "Heron 2023, 4th edition 1:250,000")
    yield arc(nz, "ecan_water", "water", ECAN, 5, "ECan / LINZ Topomap 1:50,000, publication date unconfirmed")
    yield arc(nz, "ecan_water_lines", "water", ECAN, 6, "ECan / LINZ Topomap 1:50,000, publication date unconfirmed")
    yield arc(nz, "linz_water_pilot", "water", f"{LINZ}/LINZ_NZ_River_Name_Polygons_Pilot/FeatureServer", 0,
              "LINZ pilot river-name polygons, frozen pilot catalogue")
    yield arc(nz, "linz_buildings", "works", f"{LINZ}/LINZ_NZ_Building_Outlines/FeatureServer", 0,
              "LINZ NZ Building Outlines live service")
    yield arc(nz, "nzta_carriageways", "works", NZTA, 0, "NZ Transport Agency state highway carriageway live service")


def acquire(root, out):
    # The scheduler supplies the explicitly released acquisition owner.
    measurements = root/EVIDENCE/"fq21/measure_r1/out/MEASURES.json"
    if digest(measurements) != MEASURES_SHA256:
        raise ValueError("Frozen D02 profiles changed")
    rows = list(manifest(read(measurements)))
    started = time.monotonic()
    for row in rows:
        aid = row["key"]
        folder = out/aid
        try:
            if time.monotonic()-started > 205.:
                row.update(status="HELD_WALL_LIMIT")
                continue
            with verified_windows_response(row["url"], 2_300_000, folder, request_seconds=8) as response:
                row.update(status="RETAINED", content_type=response.headers.get("Content-Type"),
                           effective_url=response.url)
        except Exception as error:
            row.update(status="REQUEST_FAILED", failure=f"{type(error).__name__}: {error}")
        body = folder/"response.bin"
        if body.is_file():
            row.update(path=body.relative_to(root).as_posix(), sha256=digest(body), bytes=body.stat().st_size)
    retained = sum(row.get("bytes", 0) for row in rows)
    if retained > 48_000_000:
        raise ValueError("Acquisition exceeded the retained payload cap")
    (out/"ACQUISITION.json").write_text(
        json.dumps(dict(measures_sha256=MEASURES_SHA256, responses=rows, retained_payload_bytes=retained),
                   indent=2, allow_nan=False)+"\n", encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for key in ("root", "work", "out"):
        parser.add_argument("--"+key, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        acquire(args.root.resolve(), args.out.resolve())
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise
