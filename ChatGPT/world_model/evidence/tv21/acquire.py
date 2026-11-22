"""Acquire the D-64 Chéran-only map and dated imagery package."""

import argparse
import json
import math
from pathlib import Path
import time
import traceback
from urllib.parse import urlencode
import xml.etree.ElementTree as ET

from world_model.evidence.sq21 import acquire as sq


HERE = Path(__file__).resolve().parent
BRGM = "https://infoterre.brgm.fr/telechargements/BDCharm50"
IGN_MAP = "https://data.geopf.fr/wms-r/wms"
IGN_WFS = "https://data.geopf.fr/wfs/ows"
EPSG = 2154


def query(endpoint, **params):
    return endpoint+"?"+urlencode(params)


def acquire(root, out):
    release = sq.read(HERE/"ACQUISITION_RELEASE.json")
    if (release["decision"] != "D-64" or "Chéran" not in release["site"] or
            release["owned_seconds_all_acquisition"] != 420 or
            release["retained_bytes_from_existing_balance"] != 180_000_000):
        raise ValueError("The exact Chéran-only D-64 acquisition release is required")
    frozen = root/sq.EVIDENCE/"fq21/measure_r1/out/MEASURES.json"
    if sq.digest(frozen) != sq.MEASURES_SHA256:
        raise ValueError("Changed frozen Chéran search anchor")
    site = next(s for s in sq.read(frozen)["reference"] if s["id"] == "bauges")
    base = sq.extent(site, EPSG)
    box = [math.floor(v-875) if i < 2 else math.ceil(v+875) for i, v in enumerate(base)]
    bbox = ",".join(map(str, box))
    rows = []
    used = 0
    started = time.monotonic()

    def fetch(key, semantic, fmt, url, limit, seconds, **info):
        nonlocal used
        row = dict(site="bauges", key=key, semantic=semantic, format=fmt, bbox=box,
                   epsg=EPSG, url=url, **info)
        rows.append(row)
        limit = min(limit, 175_000_000-used)
        if limit < 100_000 or time.monotonic()-started+seconds > 315:
            row["status"] = "HELD_RESOURCE"
            return None
        directory = out/key
        try:
            with sq.verified_windows_response(url, limit, directory, request_seconds=seconds) as response:
                row.update(status="RETAINED", content_type=response.headers.get("Content-Type"),
                           effective_url=response.url)
        except Exception as error:
            row.update(status="REQUEST_FAILED", failure=f"{type(error).__name__}: {error}")
        path = directory/"response.bin"
        if not path.exists():
            return None
        used += path.stat().st_size
        row.update(path=path.relative_to(root).as_posix(), sha256=sq.digest(path), bytes=path.stat().st_size)
        return path if row["status"] == "RETAINED" else None

    def wfs(key, semantic, layer, limit, fields=None, edition="IGN BD TOPO v3 live"):
        options = dict(service="WFS", request="GetFeature", version="2.0.0", typeNames=layer,
                       bbox=bbox+",EPSG:2154", srsName="EPSG:2154", outputFormat="application/json", count=6000)
        if fields:
            options["propertyName"] = fields
        return fetch(key, semantic, "wfs_json", query(IGN_WFS, **options), limit, 16, layer=layer, edition=edition)

    geometry_dates = "cleabs,geometrie,nature,date_creation,date_modification,date_d_apparition,date_de_confirmation"
    for key, kind, layer, limit, fields in (
        ("water_areas", "water", "surface_hydrographique", 3_000_000, geometry_dates+",persistance"),
        ("water_axes", "water", "cours_d_eau", 4_500_000,
         "cleabs,geometrie,toponyme,date_creation,date_modification,date_d_apparition,date_de_confirmation,caractere_permanent"),
        ("roads", "works", "troncon_de_route", 5_000_000, geometry_dates+",largeur_de_chaussee,position_par_rapport_au_sol"),
        ("buildings", "works", "batiment", 4_500_000, geometry_dates),
        ("linear_works", "works", "construction_lineaire", 1_500_000, geometry_dates),
        ("surface_works", "works", "construction_surfacique", 1_500_000, geometry_dates),
    ):
        wfs(key, kind, "BDTOPO_V3:"+layer, limit, fields)

    width, height = (math.ceil((box[2+i]-box[i])/1.75) for i in (0, 1))
    fetch("current_orthophoto", "dated_imagery", "ortho_jpeg",
          query(IGN_MAP, service="WMS", version="1.3.0", request="GetMap",
                layers="ORTHOIMAGERY.ORTHOPHOTOS", styles="", crs="EPSG:2154", bbox=bbox,
                width=width, height=height, format="image/jpeg"), 11_000_000, 25,
          dimensions=[width, height], edition="IGN BD ORTHO, dates depend on the matching mosaic graph")

    capabilities = fetch("ign_wfs_capabilities", "source_metadata", "xml",
                         query(IGN_WFS, service="WFS", version="2.0.0", request="GetCapabilities",
                               sections="FeatureTypeList"), 8_000_000, 18)
    names = []
    if capabilities is not None:
        try:
            names = [item.findtext("{*}Name") for item in ET.parse(capabilities).iterfind(".//{*}FeatureType")]
            names = [name for name in names if name]
        except ET.ParseError:
            pass
    for name in names:
        lowered = name.casefold()
        if "orthoimagery.orthophotos.graphe-mosaiquage" in lowered or lowered.endswith(":graphe-mosaiquage"):
            wfs("ortho_mosaic_dates", "imagery_flight_footprints", name, 5_000_000,
                edition="IGN BD ORTHO current mosaic graph, capture dates are retained feature attributes")
            break
    for name in names:
        normalized = name.casefold().replace("_", "").replace("-", "")
        if "ocsge" in normalized and "occupationdusol" in normalized and "diff" not in normalized:
            wfs("land_cover", "land_cover", name, 7_000_000,
                edition="IGN OCS GE, cover and use fields; edition retained in service type and attributes")
            break

    for department in (74, 73):
        filename = f"GEO050K_HARM_{department:03d}.zip"
        fetch(f"charm_{department}", "geology_units", "charm_archive", f"{BRGM}/{filename}", 60_000_000, 60,
              edition=f"BRGM harmonized 1:50,000 geological formations and structures, department {department}",
              catalogue="https://data.europa.eu/data/datasets/94636790-8615-11dc-9e02-0050568151b7?locale=fr")
    fetch("thrustrha0325_fiche", "structural_context", "official_pdf",
          "https://carmen.carmencarto.fr/IHM/metadata/RHA/Publication/GEOLOGIE/RHA-74441.pdf",
          2_000_000, 15, edition="DREAL Auvergne-Rhône-Alpes geological inventory fiche")
    fetch("rumilly_sheet_notice", "structural_context", "official_pdf",
          "https://boutique.brgm.fr/sites/default/files/media/documents/GEO050K_CART_0701_NOTICE.pdf",
          4_500_000, 22, edition="BRGM Rumilly, 1:50,000, sheet 701 explanatory notice")

    (out/"ACQUISITION.json").write_text(json.dumps(dict(
        decision="D-64", site="bauges", frozen_measurements_sha256=sq.MEASURES_SHA256,
        bbox_2154=box, responses=rows, retained_payload_bytes=used,
        original_bare_earth=dict(path=site["source"], sha256=site["sha256"],
                                 role="Use the retained 25 m bare-earth grid for identical matched support"),
        discovered_ortho_graph_layer=next((r.get("layer") for r in rows if r["key"] == "ortho_mosaic_dates"), None),
        discovered_ocsge_layer=next((r.get("layer") for r in rows if r["key"] == "land_cover"), None),
    ), indent=2, ensure_ascii=False, allow_nan=False)+"\n", encoding="utf8")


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
