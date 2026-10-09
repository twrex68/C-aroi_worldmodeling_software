"""Drainage graph + water ports v1 (S8 plan Phase 4; handoff §4.2; catalogue
F8 / annex port contract). The inspectable graph intermediate OP-CARVE will
consume.

Everything here is EXTRACTED from the frozen v13 build — the heights JSON
reach tables (course polylines, endpoints, levels, monotone profiles, all
V8-V11-verified), the partition lake bodies, and the authored-drainage
declaration. Nothing is re-derived and no new hydrology is invented; a pit
stays a recorded pit.

Per sheet (`rf1/drainage_graph_20260920_v1/`):
  {slug}_graph.json
    nodes    sea, lakes (id, level, ring stats, shore-constrained flag),
             recorded inland pits, course heads
    edges    one per reach: kind, src/dst node, course polyline (native px),
             length, sinuosity, monotone, profile endpoints; ET-61 carries
             its authored-route provenance (R22-2)
    ports    every lake endpoint of a channel: the legal crossing of that
             lake's sealed ring (LAKE_SILL_PX = 3 in the partition; R12 one
             level per body). A lake ring may be crossed ONLY at its listed
             ports — the annex contract OP-CARVE must enforce.
    contract_crossings  which boundary-contract pairs (contracts v2 ids)
             each edge crosses, from the course walked over the v7 instance
             raster — native-precision confirmation of the block-face
             channel evidence
    required_connections  per edge: [src_flat_idx, dst_flat_idx] on the
             native grid — engine v4's DT-04 walk gate inputs
  {slug}_graph_plate.png  land/lakes/courses/ports/pits, published
"""
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
V7 = RF / "districts_20260920_v7"
OUT = RF / "drainage_graph_20260920_v1"
PUB = PROJECT / "Review/overlays and ai output"
SLUGS = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith",
         "kal_ushar", "karas_guran", "kethara", "lp", "maris", "polnaria",
         "sironia"]
BLOCK = 96
LAKE_SILL_PX = 3


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def node_name(kind_id):
    kind, i = kind_id
    return f"{kind}:{int(i)}"


def main(only=None, out_dir=None, hts_override=None):
    """only: single slug; out_dir: alternate generation dir; hts_override:
    heights dir for that slug (R39 ET rebuild)."""
    global OUT
    if out_dir:
        OUT = Path(out_dir)
    slugs = [only] if only else SLUGS
    OUT.mkdir(exist_ok=True)
    contracts = json.loads(
        (RF / "boundary_contracts_20260920_v2.json").read_text(
            encoding="utf-8"))
    cid_by_pair = {}
    for c in contracts["contracts"]:
        cid_by_pair[(c["sheet"], frozenset((c["a"], c["b"])))] = \
            c["contract_id"]
    authored = json.loads((RF / "authored_drainage_v1.json").read_text(
        encoding="utf-8"))
    total_edges = total_ports = total_pits = 0
    for slug in slugs:
        if (OUT / f"{slug}_graph.json").exists():
            raise SystemExit("REFUSED (S7-06 guard): output exists")
        hts = RF / ("heights_v13_20260920_v4" if slug == "polnaria"
                    else "heights_v13_20260920_v3")
        if hts_override and slug == only:
            hts = Path(hts_override)
        part = RF / ("partition_20260920_v4" if slug == "polnaria"
                     else "partition_20260920_v3")
        rep = json.loads((hts / f"{slug}_elev_v13.json").read_text(
            encoding="utf-8"))
        pz = np.load(part / f"{slug}_partition.npz", allow_pickle=False)
        land, lake_id = pz["land_final"].astype(bool), pz["lake_id"]
        Hn, Wn = land.shape
        z7 = np.load(V7 / f"{slug}_districts.npz", allow_pickle=False)
        inst = z7["instance"]
        rec7 = {int(r["district_instance_id"].split("E")[-1]):
                r["district_instance_id"]
                for r in json.loads((V7 / f"{slug}_districts.json")
                                    .read_text(encoding="utf-8"))["instances"]}

        nodes = {"sea:0": dict(kind="sea")}
        for lk in rep.get("lakes", []):
            nodes[f"lake:{lk['lake_id']}"] = dict(
                kind="lake", level_m=lk["level_m"],
                ring_mean_m=lk["ring_mean_m"], ring_min_m=lk["ring_min_m"],
                constrained_by_shore=lk["constrained_by_shore"],
                seal_px=LAKE_SILL_PX)
        edges, ports, pits = [], [], []
        for ei, r in enumerate(rep.get("reaches", [])):
            src, dst = list(r["src"]), list(r["dst"])
            # "water"/sea destinations normalize to the sea node
            for e in (src, dst):
                if e[0] == "water":
                    e[0] = "sea"
            course = np.asarray(r["course_yx"], np.float64)
            p0, p1 = course[0], course[-1]
            for e, p in ((src, p0), (dst, p1)):
                nm = node_name(e)
                if e[0] == "head" and nm not in nodes:
                    nodes[f"head:{ei}"] = dict(kind="head",
                                               yx=[float(p[0]), float(p[1])])
                if e[0] == "pit":
                    nodes[f"pit:{ei}"] = dict(
                        kind="pit", yx=[float(p[0]), float(p[1])],
                        note="recorded inland pit (V10); NOT an error - "
                             "carried, never silently drained")
                    pits.append(ei)
            src_n = f"head:{ei}" if src[0] == "head" else node_name(src)
            dst_n = f"pit:{ei}" if dst[0] == "pit" else node_name(dst)
            # ports: channel endpoints AT lakes cross that lake's sealed ring
            for e, p, role in ((src, p0, "outflow"), (dst, p1, "inflow")):
                if e[0] == "lake":
                    y, x = int(round(p[0])), int(round(p[1]))
                    w = lake_id[max(0, y - 6):y + 7, max(0, x - 6):x + 7]
                    ok = bool((w == e[1]).any())
                    ports.append(dict(
                        lake_id=int(e[1]), edge=ei, role=role,
                        yx=[y, x], within_6px_of_body=ok,
                        rule="the ONLY legal crossing of this lake's "
                             f"{LAKE_SILL_PX}-px seal for OP-CARVE"))
            # district-pair crossings at native precision
            by = np.clip((course[:, 0] // BLOCK).astype(int), 0,
                         inst.shape[0] - 1)
            bx = np.clip((course[:, 1] // BLOCK).astype(int), 0,
                         inst.shape[1] - 1)
            iseq = inst[by, bx]
            crossed = set()
            for a, b in zip(iseq[:-1], iseq[1:]):
                if a > 0 and b > 0 and a != b:
                    crossed.add(frozenset((rec7[int(a)], rec7[int(b)])))
            cids = sorted(cid_by_pair.get((slug, fs)) for fs in crossed
                          if cid_by_pair.get((slug, fs)))
            flat0 = int(round(p0[0])) * Wn + int(round(p0[1]))
            flat1 = int(round(p1[0])) * Wn + int(round(p1[1]))
            e_rec = dict(edge=ei, kind=r["kind"], src=src_n, dst=dst_n,
                         length_px=r["length_px"], sinuosity=r["sinuosity"],
                         monotone=r["monotone"],
                         src_level_m=r["src_level"],
                         dst_level_m=r["dst_level"],
                         course_yx=r["course_yx"],
                         contract_crossings=cids,
                         required_connection=[flat0, flat1])
            for a in authored.get(slug, []):
                if src == ["lake", a["lake_id"]] and dst[0] == "sea" \
                        and r["kind"] in ("channel", "authored"):
                    e_rec["authored_route"] = dict(
                        name=a["name"], authority=a["authority"],
                        via_yx=a["via_yx"], width_px=a["width_px"])
            edges.append(e_rec)
        doc = dict(
            producer=Path(__file__).name, slug=slug, date=str(date.today()),
            authority=("Phase 4 (R32-2/R34-2): extracted from the frozen "
                       "v13 reaches + partition lakes + authored drainage; "
                       "nothing re-derived"),
            provenance=dict(
                heights_json=sha256_file(hts / f"{slug}_elev_v13.json"),
                partition=sha256_file(part / f"{slug}_partition.npz"),
                districts_v7=sha256_file(V7 / f"{slug}_districts.npz"),
                contracts_v2=sha256_file(
                    RF / "boundary_contracts_20260920_v2.json")),
            n_nodes=len(nodes), n_edges=len(edges), n_ports=len(ports),
            n_pits=len(pits),
            port_contract=(f"every lake ring is sealed ({LAKE_SILL_PX}px, "
                           "R12); OP-CARVE may cross a ring ONLY at the "
                           "ports listed here (annex/catalogue F8)"),
            nodes=nodes, edges=edges, ports=ports)
        (OUT / f"{slug}_graph.json").write_text(json.dumps(doc, indent=1),
                                                encoding="utf-8")
        total_edges += len(edges)
        total_ports += len(ports)
        total_pits += len(pits)

        # ---- plate (1/8 scale) --------------------------------------------------
        q = 8
        img = np.full((Hn // q, Wn // q, 3), (205, 218, 228), np.uint8)
        land_s = land[:Hn // q * q, :Wn // q * q] \
            .reshape(Hn // q, q, Wn // q, q).any(axis=(1, 3))
        img[land_s] = (235, 231, 218)
        lk_s = (lake_id[:Hn // q * q, :Wn // q * q] > 0) \
            .reshape(Hn // q, q, Wn // q, q).any(axis=(1, 3))
        img[lk_s] = (110, 170, 200)
        im = Image.fromarray(img)
        dr = ImageDraw.Draw(im)
        for e in edges:
            col = ((30, 90, 200) if e["kind"] == "channel"
                   else (30, 160, 90))
            if e["dst"].startswith("pit"):
                col = (200, 60, 60)
            pts = [(p[1] / q, p[0] / q) for p in e["course_yx"]]
            dr.line(pts, fill=col, width=2)
        for p in ports:
            y, x = p["yx"][0] / q, p["yx"][1] / q
            dr.ellipse([x - 4, y - 4, x + 4, y + 4], outline=(230, 120, 0),
                       width=2)
        for nm, nd in nodes.items():
            if nd["kind"] == "pit":
                y, x = nd["yx"][0] / q, nd["yx"][1] / q
                dr.ellipse([x - 4, y - 4, x + 4, y + 4],
                           outline=(200, 0, 0), width=2)
        dr.rectangle([4, 4, 560, 40], fill=(248, 246, 240))
        dr.text((10, 8), f"{slug.upper()} drainage graph v1: blue=channel, "
                "green=watercourse, red=pit-terminated,", fill=(0, 0, 0))
        dr.text((10, 24), f"orange rings=lake PORTS ({len(ports)}); "
                f"{len(edges)} edges, {len(pits)} recorded pits.",
                fill=(0, 0, 0))
        im.save(OUT / f"{slug}_graph_plate.png")
        im.save(PUB / f"{slug}_graph_plate_v1.png")
        print(f"GRAPH_OK {slug}: {len(edges)} edges, {len(ports)} ports, "
              f"{len(pits)} pits, "
              f"{sum(1 for e in edges if e['contract_crossings'])} edges "
              "cross district pairs")
    print(f"DRAINAGE_GRAPH_V1_OK: {total_edges} edges, {total_ports} ports, "
          f"{total_pits} pits across {len(slugs)} sheets")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--hts", default=None)
    a = ap.parse_args()
    main(only=a.only, out_dir=a.out, hts_override=a.hts)
