"""Supplement the bounded D02 acquisition with official Bauges sources."""

import argparse
import json
from pathlib import Path
import traceback
from urllib.parse import quote

from acquire import EVIDENCE, MEASURES_SHA256, digest, read, verified_windows_response, wfs


PUBLIC_BRGM = "https://infoterre.brgm.fr/telechargements/BDCharm50"
PUBLIC_INVENTORY = "https://carmen.carmencarto.fr/IHM/metadata/RHA/Publication/GEOLOGIE/RHA-74441.pdf"


def recover(root, out):
    evidence = root/EVIDENCE
    first = read(evidence/"sq21/acquire_r1/out/ACQUISITION.json")
    profile = evidence/"fq21/measure_r1/out/MEASURES.json"
    if digest(profile) != MEASURES_SHA256 or first["measures_sha256"] != MEASURES_SHA256:
        raise ValueError("Frozen profile identity mismatch")
    site = next(row for row in read(profile)["reference"] if row["id"] == "bauges")
    rows = [dict(
        wfs(site, "ign_road_recovered", "works", "BDTOPO_V3:troncon_de_route"), byte_limit=5_000_000
    )]
    fields = "cleabs,geometrie,nature,date_creation,date_modification,largeur_de_chaussee,position_par_rapport_au_sol"
    rows[0]["url"] += "&propertyName="+quote(fields)
    rows.append(dict(site=site["id"], key="aura_geosite", semantic="structural_context", format="official_pdf",
                     edition="National geologic inventory fiche RHA-74441", url=PUBLIC_INVENTORY, byte_limit=2_000_000))
    for department in (74, 73):
        rows.append(dict(
            site=site["id"], key=f"brgm_charm_{department}", semantic="geology_units", format="charm_archive",
            catalogue="https://data.europa.eu/data/datasets/94636790-8615-11dc-9e02-0050568151b7?locale=fr",
            edition=f"BRGM BD Charm-50 1:50,000, department {department}",
            url=f"{PUBLIC_BRGM}/GEO050K_HARM_{department:03d}.zip", byte_limit=18_000_000,
        ))
    used = first["retained_payload_bytes"]
    for row in rows:
        folder = out/row["key"]
        limit = min(row["byte_limit"], 48_000_000-used)
        if limit <= 0:
            row["status"] = "HELD_BYTES"
            continue
        try:
            with verified_windows_response(row["url"], limit, folder, request_seconds=28) as response:
                row.update(status="RETAINED", content_type=response.headers.get("Content-Type"),
                           effective_url=response.url)
        except Exception as error:
            row.update(status="REQUEST_FAILED", failure=f"{type(error).__name__}: {error}")
        path = folder/"response.bin"
        if path.is_file():
            used += path.stat().st_size
            row.update(path=path.relative_to(root).as_posix(), sha256=digest(path), bytes=path.stat().st_size)
    if used > 48_000_000:
        raise ValueError("Supplement exceeds the cumulative byte release")
    (out/"ACQUISITION.json").write_text(json.dumps(dict(
        measures_sha256=MEASURES_SHA256, responses=rows,
        retained_payload_bytes=sum(row.get("bytes", 0) for row in rows), cumulative_payload_bytes=used,
    ), indent=2, allow_nan=False)+"\n", encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("root", "work", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        recover(args.root.resolve(), args.out.resolve())
    except Exception:
        (args.out/"FAILURE.txt").write_text(traceback.format_exc(), encoding="utf8")
        raise
