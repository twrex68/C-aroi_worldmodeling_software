"""Patch c1_island_areas_v1.py (not yet run tracked; still a draft): replace the inventory join for NAMES with a one-to-one
gazetteer match by distance and size (the inventory's body -> nearest-gazetteer rule gave one id to many 1-px specks)."""
import io
P = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts\c1_island_areas_v1.py"
s = io.open(P, encoding="utf-8").read()
reps = [
("""same partitions, so each body joins the inventory row (sheet, body) exactly (the pixel counts are checked).
""",
"""same partitions, so each body joins the inventory row (sheet, body) exactly (the pixel counts are checked).

Names. The inventory joined each BODY to its nearest gazetteer island within (body radius + 60 km), so several bodies
could carry one id (on Maris, 1-px specks beside a 146-px island took its id). Here the join is ONE-TO-ONE: every
(gazetteer island of the sheet's continent, body) pair within (body radius + 60 km) is scored d_km + 30 km x |ln(A_new /
A_gazetteer)| (the gazetteer's rough area; a size mismatch of e costs 30 km) and assigned greedily by score, each id and
each body used once. A gazetteer island left without a body is listed with its nearest body (merged into a larger body,
or below the grid).
"""),
("""import cearoi_s12_sheet_geom_v1 as SG
""",
"""import cearoi_s12_sheet_geom_v1 as SG
from c1_island_inventory_v2 import CONT, MATCH_KM, gc_km
"""),
("""        main_i = int(np.argmax(km2[1:]) + 1)
        objs = ndimage.find_objects(lab)
""",
"""        main_i = int(np.argmax(km2[1:]) + 1)
        objs = ndimage.find_objects(lab)
        idx = np.arange(1, n + 1)
        cyy = ndimage.mean(np.repeat(np.arange(H, dtype=np.float32)[:, None], W, axis=1), lab, idx)
        cxx = ndimage.mean(np.repeat(np.arange(W, dtype=np.float32)[None, :], H, axis=0), lab, idx)
        blat, blon = geom.latlon(np.asarray(cyy, np.float64), np.asarray(cxx, np.float64))
        # the one-to-one gazetteer match
        gz_c = [gg for gg in gaz.values() if gg.get("continent") == CONT[slug] and (gg.get("ledger") or {}).get("lat") is not None]
        pairs = []
        for gg in gz_c:
            lg = gg["ledger"]
            try:
                a_old = float(str(gg.get("rough_sqmi") or "").replace(",", "")) * SQMI_KM2
            except ValueError:
                a_old = None
            for i in range(1, n + 1):
                if i == main_i:
                    continue
                r_i = float(np.sqrt(km2[i] / np.pi))
                dkm = gc_km(float(blat[i - 1]), float(blon[i - 1]), float(lg["lat"]), float(lg["lon"]))
                if dkm > r_i + MATCH_KM:
                    continue
                pen = 30.0 * abs(np.log(max(km2[i], 1e-3) / a_old)) if a_old else 0.0
                pairs.append((dkm + pen, dkm, gg["id"], i))
        pairs.sort()
        g_of, used_g = {}, set()
        for sc, dkm, gid_, i in pairs:
            if gid_ in used_g or i in g_of:
                continue
            g_of[i] = (gid_, round(dkm, 1), round(sc, 1)); used_g.add(gid_)
        unmatched_g = []
        for gg in gz_c:
            if gg["id"] in used_g:
                continue
            lg = gg["ledger"]
            dd = [(gc_km(float(blat[i - 1]), float(blon[i - 1]), float(lg["lat"]), float(lg["lon"])), i) for i in range(1, n + 1)]
            dmin, inear = min(dd)
            unmatched_g.append(dict(gazetteer_id=gg["id"], name=gg.get("name"), group=gg.get("group"), rough_sqmi=gg.get("rough_sqmi"),
                                    nearest_body=int(inear), nearest_km=round(dmin, 1), nearest_is_mainland=bool(inear == main_i),
                                    nearest_km2=round(float(km2[inear]), 2)))
"""),
("""            r_inv = inv_by.get((slug, i))
            gid = r_inv.get("gazetteer_id") if r_inv else None
            g = gaz.get(gid) if gid else None
""",
"""            r_inv = inv_by.get((slug, i))
            gid, mkm, msc = g_of.get(i, (None, None, None))
            g = gaz.get(gid) if gid else None
"""),
("""            row = dict(sheet=slug, body=i, px=int(px[i]), px_inventory=(r_inv or {}).get("px"),
                       gazetteer_id=gid, name=(r_inv or {}).get("name"), group=(r_inv or {}).get("group"),
                       chain=(g or {}).get("chain"), lat=(r_inv or {}).get("lat"), lon=(r_inv or {}).get("lon"),
""",
"""            row = dict(sheet=slug, body=i, px=int(px[i]), px_inventory=(r_inv or {}).get("px"),
                       gazetteer_id=gid, name=(g or {}).get("name"), group=(g or {}).get("group"),
                       chain=(g or {}).get("chain"), match_km=mkm, match_score=msc,
                       inventory_gazetteer_id=(r_inv or {}).get("gazetteer_id"),
                       lat=round(float(blat[i - 1]), 3), lon=round(float(blon[i - 1]), 3),
"""),
("""                               edge_bodies=sum(1 for r in sheet_rows if r["touches_sheet_edge"]),
""",
"""                               edge_bodies=sum(1 for r in sheet_rows if r["touches_sheet_edge"]),
                               gazetteer_islands=len(gz_c), gazetteer_matched=len(used_g), gazetteer_unmatched=unmatched_g,
                               names_changed_vs_inventory=sum(1 for r in sheet_rows if r["inventory_gazetteer_id"] != r["gazetteer_id"]),
"""),
]
for old, new in reps:
    n = s.count(old); assert n == 1, (n, old[:60])
    s = s.replace(old, new, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("patched", len(reps))
