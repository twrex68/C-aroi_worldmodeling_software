"""c1_rough_country_bindings_v1.py -- R101-1 (ADQ-114 answered): ingest the author's rough-country bindings
("range rough side descriptions.ods", project root) and resolve them against the R100-2 rough-country locator
ledger (rf1/rough_country_locator_20260926_v1/ledger.json).

The author's table binds regions four ways (AUTHOR_RULINGS_2026-09-26_R101.md, verbatim table + R101-1):
  (a) a region id with a description only -> the ledger's region-of-that-id, ALL its listed candidates
      (primary/candidates[0] first) -- kind "bound_primary";
  (b) a region id "includes" explicitly named province ids -> those exact provinces, which may differ from the
      ledger's own auto-suggested candidates for that region id -- kind "bound_named";
  (c) a bare list of province ids with no prior region id -> a brand-new region, or a named sub-region of an
      existing one -- kind "new" / "sub" (parent id carried);
  (d) a keyword rule against the ledger's per-province range_edges (a sector + distance test against one or more
      named ranges) -- kind "bound_rule"; and one region (KE-1) is not in the author's table at all and is carried
      from R100-2 minus whatever the paired KE-2 rule now claims -- kind "carried_R100".

Every province id resolved is looked up in the ledger's authoritative per-sheet patches list (not the region's
abbreviated candidate summaries) so union_km2 / stamp_km2 / n_lone_stamps are computed from one consistent source.
Any named id that is not found in the ledger is collected in that entry's unknown_ids (must be empty; the run
fails loudly, after writing what it has, if it is not -- see main()).

The "range rough side descriptions.ods" table is parsed at runtime (content.xml, sheet "Sheet1", columns
Continent | candidate number | description; no odfpy/pandas on this host) and its raw rows are carried into
bindings.json verbatim for provenance; the resolution RULES themselves (which candidate-number cell binds to
which ledger ids, and the four geometry rules below) are the integrator's reading of that table as recorded in
R101-1 and are encoded directly below rather than re-derived from the free-text cells.

    python c1_rough_country_bindings_v1.py --ledger <rf1/rough_country_locator_20260926_v1> \\
        --ods "range rough side descriptions.ods" --out <dir>
"""
import argparse
import json
import math
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

AUTHORITY = "R101-1"
RULING = "AUTHOR_RULINGS_2026-09-26_R101.md"

TABLE_NS = "urn:oasis:names:tc:opendocument:xmlns:table:1.0"
TEXT_NS = "urn:oasis:names:tc:opendocument:xmlns:text:1.0"
NS = {"table": TABLE_NS, "text": TEXT_NS}

# ---------------------------------------------------------------------------------------------------------------
# The author's table, row by row (0-based index into the DATA rows, header excluded), mapped to the id(s) that
# row binds. SI-2's row covers both SI-2a and SI-2b (the author wrote them as one sentence); KE-1 is not in the
# table at all (row=None).
ROW_FOR_ID = {
    "LP-1": 0, "LP-2": 1, "LP-3": 2, "LP-4": 3, "LP-5": 4, "LP-6": 5, "LP-7": 6, "LP-8": 7,
    "MA-1": 8, "MA-2": 9, "PO-1": 10,
    "SI-1": 11, "SI-1b": 12, "SI-1c": 13, "SI-3": 14, "SI-2a": 15, "SI-2b": 15,
    "ALT-1": 16, "ALT-2": 17, "ALT-3": 18, "ALT-4": 19,
    "UA-1": 20, "UA-2": 21, "UA-3": 22, "UA-4": 23,
    "ET-1": 24, "ET-3": 25, "ET-2": 26,
    "KT-1": 27,
    "KU-1a": 28, "KU-1b": 29, "KU-1c": 30,
    "KG-2": 31, "KG-1": 32, "KG-3": 33,
    "KE-2": 34,
    "KE-1": None,
}

# Regions bound to the PRIMARY candidate's whole candidate list (province ids = every ledger candidate for that
# region id, primary/candidates[0] first, as the ledger already orders them).
BOUND_PRIMARY_IDS = ["LP-1", "LP-3", "LP-4", "LP-5", "LP-6", "MA-1", "MA-2", "SI-1", "SI-3",
                     "ALT-2", "ALT-3", "ALT-4", "UA-1", "UA-2", "UA-3", "UA-4", "KG-1", "KG-3"]

# Regions/sub-regions bound to an EXPLICIT named province list (may differ from the ledger's own candidates for
# the same id). (sheet, prefix, [number strings, kept exactly as the author wrote them incl. leading zeros]).
NAMED_LISTS = {
    "LP-2": ("lp", "LP-RC", ["21", "15", "07", "04", "39", "79"]),
    "ET-1": ("ela_tarem", "ET-RC", ["02", "33", "37", "01"]),
    "ET-2": ("ela_tarem", "ET-RC", ["22", "16", "43", "86", "48", "11", "32", "106"]),
    "KT-1": ("kal_torith", "KT-RC", ["01", "06", "03", "05", "02", "04"]),
    "LP-7": ("lp", "LP-RC", ["88", "05", "108", "25", "23", "51", "14", "06"]),
    "LP-8": ("lp", "LP-RC", ["95", "12", "66", "37", "18", "34", "35", "77"]),
    "ET-3": ("ela_tarem", "ET-RC", ["26", "10", "15", "17", "04", "12", "09", "34", "46", "14", "29", "11", "18", "36"]),
    "SI-1b": ("sironia", "SI-RC", ["06", "07"]),
    "SI-1c": ("sironia", "SI-RC", ["04", "08", "03"]),
    "SI-2a": ("sironia", "SI-RC", ["10", "09"]),
    "SI-2b": ("sironia", "SI-RC", ["01"]),
    "KU-1a": ("kal_ushar", "KU-RC", ["11", "02", "21", "22", "33", "10", "37", "27", "06"]),
    "KU-1b": ("kal_ushar", "KU-RC", ["36", "13", "01", "12", "04", "18", "08", "26", "14", "24", "28"]),
    "ALT-1": ("alturasia", "ALT-RC", ["89", "38", "43", "12", "34", "15", "05", "06", "48", "18", "13", "32", "09"]),
}
# kind for each NAMED_LISTS id: "bound_named" (a region id the author gave named provinces for), "new" (a bare
# list with no prior region id) or "sub" (a named sub-part of an existing region, parent given).
NAMED_KIND = {
    "LP-2": ("bound_named", None), "ET-1": ("bound_named", None), "ET-2": ("bound_named", None), "KT-1": ("bound_named", None),
    "LP-7": ("new", None), "LP-8": ("new", None), "ET-3": ("new", None),
    "SI-1b": ("sub", "SI-1"), "SI-1c": ("sub", "SI-1"), "SI-2a": ("sub", "SI-2"), "SI-2b": ("sub", "SI-2"),
    "KU-1a": ("sub", "KU-1"), "KU-1b": ("sub", "KU-1"), "KU-1c": ("sub", "KU-1"),
    "ALT-1": ("bound_named", None),
}

KE_R04_EAST_LO, KE_R04_EAST_HI = 20.0, 160.0          # KE-2: "all hills east of KE-R04"
KG_WEST_LO, KG_WEST_HI = 200.0, 340.0                 # KG-2: "west of KG-R02,06,04,08"
KG_MAX_KM = 500.0
KG2_RANGES = ["KG-R02", "KG-R06", "KG-R04", "KG-R08"]
KG2_EXTRA_NAMED = ["KG-RC53"]

POLNARIA_KM_PER_PX = 1.231                            # given (AGENTS.md producer-1 spec); mean step, both axes
PO1_RANGES = ["PO-R01", "PO-R03", "PO-R04"]
PO1_BUFFER_KM = 150.0


# ---------------------------------------------------------------------------------------------------------------
def parse_ods_sheet1(path: Path):
    z = zipfile.ZipFile(path)
    root = ET.fromstring(z.read("content.xml"))
    tables = root.findall(".//table:table", NS)
    sheet = next(t for t in tables if t.get(f"{{{TABLE_NS}}}name") == "Sheet1")
    rows = sheet.findall("table:table-row", NS)

    def cell_text(c):
        return " ".join("".join(p.itertext()) for p in c.findall("text:p", NS))

    raw = [[cell_text(c) for c in r.findall("table:table-cell", NS)] for r in rows]
    header, data = raw[0], raw[1:]
    assert [h.strip().lower() for h in header[:3]] == ["continent", "candidate number", "description"], \
        f"unexpected header: {header}"
    return [dict(continent=(r[0].strip() if len(r) > 0 else ""), candidate_raw=(r[1].strip() if len(r) > 1 else ""),
                 description=(r[2].strip() if len(r) > 2 else "")) for r in data]


def region_by_id(ledger, rid):
    for r in ledger["regions"]:
        if r["id"] == rid:
            return r
    return None


def patches_index(ledger, slug):
    return {p["patch"]: p for p in ledger["sheets"][slug]["patches"]}


def natural_num(pid):
    m = re.search(r"(\d+)$", pid)
    return int(m.group(1)) if m else 0


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def point_in_triangle(pt, a, b, c):
    d1, d2, d3 = cross(pt, a, b), cross(pt, b, c), cross(pt, c, a)
    has_neg = d1 < 0 or d2 < 0 or d3 < 0
    has_pos = d1 > 0 or d2 > 0 or d3 > 0
    return not (has_neg and has_pos)


def dist_point_segment(pt, a, b):
    ay, ax = a; by, bx = b; py, px = pt
    dy, dx = by - ay, bx - ax
    if dy == 0 and dx == 0:
        return math.hypot(py - ay, px - ax)
    t = ((py - ay) * dy + (px - ax) * dx) / (dy * dy + dx * dx)
    t = max(0.0, min(1.0, t))
    return math.hypot(py - (ay + t * dy), px - (ax + t * dx))


def point_near_triangle(pt, a, b, c, buf_px):
    if point_in_triangle(pt, a, b, c):
        return True, 0.0
    d = min(dist_point_segment(pt, a, b), dist_point_segment(pt, b, c), dist_point_segment(pt, c, a))
    return d <= buf_px, d


def resolve_provinces(ledger, slug, ids):
    """Look every id up in the sheet's authoritative patches list; return (found_ids_in_input_order, unknown_ids)."""
    idx = patches_index(ledger, slug)
    found, unknown = [], []
    seen = set()
    for pid in ids:
        if pid in seen:
            continue
        seen.add(pid)
        if pid in idx:
            found.append(pid)
        else:
            unknown.append(pid)
    return found, unknown


def summarize(ledger, slug, province_ids):
    idx = patches_index(ledger, slug)
    union_km2 = sum(idx[p]["province_km2"] for p in province_ids)
    stamp_km2 = sum(idx[p]["stamp_km2"] for p in province_ids)
    n_lone = sum(idx[p]["n_lone_stamps"] for p in province_ids)
    return union_km2, stamp_km2, n_lone


def desc_for(ods_rows, rid):
    ri = ROW_FOR_ID.get(rid)
    if ri is None:
        return None
    return ods_rows[ri]["description"]


# ---------------------------------------------------------------------------------------------------------------
def build_entries(ledger, ods_rows):
    entries = []

    # (a) bound_primary: every listed ledger candidate for the region id, primary first.
    for rid in BOUND_PRIMARY_IDS:
        reg = region_by_id(ledger, rid)
        assert reg is not None, f"{rid}: not found in ledger regions"
        slug = reg["sheet"]
        wanted = [c["patch"] for c in reg["candidates"]]
        found, unknown = resolve_provinces(ledger, slug, wanted)
        union_km2, stamp_km2, n_lone = summarize(ledger, slug, found)
        entries.append(dict(id=rid, sheet=slug, kind="bound_primary", parent=None,
                             description_verbatim=desc_for(ods_rows, rid),
                             ledger_location=reg.get("author_location"),
                             provinces=found, n_provinces=len(found), union_km2=round(union_km2, 1),
                             stamp_km2=round(stamp_km2, 1), n_lone_stamps=int(n_lone),
                             unknown_ids=unknown, notes=None))

    # (b/c) bound_named / new / sub: explicit named province lists.
    for rid, (slug, prefix, nums) in NAMED_LISTS.items():
        kind, parent = NAMED_KIND[rid]
        wanted = [prefix + n for n in nums]
        found, unknown = resolve_provinces(ledger, slug, wanted)
        union_km2, stamp_km2, n_lone = summarize(ledger, slug, found)
        entries.append(dict(id=rid, sheet=slug, kind=kind, parent=parent,
                             description_verbatim=desc_for(ods_rows, rid),
                             ledger_location=None,
                             provinces=found, n_provinces=len(found), union_km2=round(union_km2, 1),
                             stamp_km2=round(stamp_km2, 1), n_lone_stamps=int(n_lone),
                             unknown_ids=unknown, notes=None))

    # KU-1c: every OTHER Kal Ushar province (not in KU-1a or KU-1b).
    ku_all = [p["patch"] for p in ledger["sheets"]["kal_ushar"]["patches"]]
    ku1a_ids = {"KU-RC" + n for n in NAMED_LISTS["KU-1a"][2]}
    ku1b_ids = {"KU-RC" + n for n in NAMED_LISTS["KU-1b"][2]}
    ku1c_ids = [p for p in ku_all if p not in ku1a_ids and p not in ku1b_ids]
    union_km2, stamp_km2, n_lone = summarize(ledger, "kal_ushar", ku1c_ids)
    entries.append(dict(id="KU-1c", sheet="kal_ushar", kind="sub", parent="KU-1",
                         description_verbatim=desc_for(ods_rows, "KU-1c"), ledger_location=None,
                         provinces=ku1c_ids, n_provinces=len(ku1c_ids), union_km2=round(union_km2, 1),
                         stamp_km2=round(stamp_km2, 1), n_lone_stamps=int(n_lone), unknown_ids=[],
                         notes=f"every Kal Ushar province not named in KU-1a ({len(ku1a_ids)}) or KU-1b ({len(ku1b_ids)})"))

    # (d) KG-2: the ledger's own KG-2 candidates + KG-RC53 (named) + the rule (<=500 km, west sector 200-340 deg
    # of any of KG-R02/06/04/08).
    kg_reg = region_by_id(ledger, "KG-2")
    kg_base = [c["patch"] for c in kg_reg["candidates"]] + KG2_EXTRA_NAMED
    kg_patches = ledger["sheets"]["karas_guran"]["patches"]
    kg_rule = []
    for p in kg_patches:
        re_ = p.get("range_edges", {})
        for rr in KG2_RANGES:
            e = re_.get(rr)
            if e and e["km"] <= KG_MAX_KM and KG_WEST_LO <= e["bearing_deg"] <= KG_WEST_HI:
                kg_rule.append(p["patch"])
                break
    kg_all = sorted(set(kg_base) | set(kg_rule), key=natural_num)
    found, unknown = resolve_provinces(ledger, "karas_guran", kg_all)
    union_km2, stamp_km2, n_lone = summarize(ledger, "karas_guran", found)
    entries.append(dict(id="KG-2", sheet="karas_guran", kind="bound_rule", parent=None,
                         description_verbatim=desc_for(ods_rows, "KG-2"),
                         ledger_location=kg_reg.get("author_location"),
                         provinces=found, n_provinces=len(found), union_km2=round(union_km2, 1),
                         stamp_km2=round(stamp_km2, 1), n_lone_stamps=int(n_lone), unknown_ids=unknown,
                         notes=(f"ledger candidates ({len(kg_reg['candidates'])}) + KG-RC53 (named) + "
                                f"{len(set(kg_rule) - set(kg_base))} more by the west-sector rule "
                                f"(<= {KG_MAX_KM:.0f} km, {KG_WEST_LO:.0f}-{KG_WEST_HI:.0f} deg of KG-R02/06/04/08)")))

    # (d) KE-2: every Kethara province east of KE-R04 (bearing 20-160 deg), any distance.
    ke_patches = ledger["sheets"]["kethara"]["patches"]
    ke2_ids = []
    for p in ke_patches:
        e = p.get("range_edges", {}).get("KE-R04")
        if e and KE_R04_EAST_LO <= e["bearing_deg"] <= KE_R04_EAST_HI:
            ke2_ids.append(p["patch"])
    ke2_ids = sorted(ke2_ids, key=natural_num)
    found, unknown = resolve_provinces(ledger, "kethara", ke2_ids)
    union_km2, stamp_km2, n_lone = summarize(ledger, "kethara", found)
    fjord_meet = [p for p in ("KE-RC09", "KE-RC03") if p in found]
    entries.append(dict(id="KE-2", sheet="kethara", kind="bound_rule", parent=None,
                         description_verbatim=desc_for(ods_rows, "KE-2"),
                         ledger_location=region_by_id(ledger, "KE-2").get("author_location"),
                         provinces=found, n_provinces=len(found), union_km2=round(union_km2, 1),
                         stamp_km2=round(stamp_km2, 1), n_lone_stamps=int(n_lone), unknown_ids=unknown,
                         notes=(f"rule: bearing to KE-R04 in [{KE_R04_EAST_LO:.0f},{KE_R04_EAST_HI:.0f}] deg "
                                f"(the east side); kind 'bound_rule' is the integrator's inference -- the author's "
                                f"row does not state a kind, unlike every other entry (flagged in REPORT.md). "
                                f"{', '.join(fjord_meet) or 'neither'} marked 'fjord meet' (meets true fjord "
                                f"country to the north, per the author)")))

    # (a-not-in-table) KE-1 "west-coast lone peaks rising out of flat plains" (R100-2; not in the author's table).
    # The locator's own KE-1 candidates (KE-RC01, 03, 08, 09, 10) all lie EAST of KE-R04 (the locator's west-coast test
    # used the land bbox, which the eastern islands stretch), so they belong to KE-2. The integrator's reading, a
    # candidate for the author: the lone-led provinces WEST of KE-R04 (bearing 200-340 deg from its nearest edge)
    # within 250 km of the sea.
    ke1_reg = region_by_id(ledger, "KE-1")
    ke1_ids = []
    for p in ke_patches:
        e = p.get("range_edges", {}).get("KE-R04")
        if e and (e["bearing_deg"] >= 200.0 or e["bearing_deg"] <= -20.0) and e["bearing_deg"] <= 340.0 \
                and p.get("sea_km_min", 1e9) <= 250.0 and p.get("lone_km2", 0.0) >= 0.3 * max(p.get("stamp_km2", 0.0), 1.0):
            ke1_ids.append(p["patch"])
    ke1_ids = sorted(ke1_ids, key=natural_num)
    found, unknown = resolve_provinces(ledger, "kethara", ke1_ids)
    union_km2, stamp_km2, n_lone = summarize(ledger, "kethara", found)
    entries.append(dict(id="KE-1", sheet="kethara", kind="carried_R100_rule", parent=None,
                         description_verbatim=None, ledger_location=ke1_reg.get("author_location"),
                         provinces=found, n_provinces=len(found), union_km2=round(union_km2, 1),
                         stamp_km2=round(stamp_km2, 1), n_lone_stamps=int(n_lone), unknown_ids=unknown,
                         notes=("not in the author's table (R101-1); R100-2's location kept. Rule (the integrator's reading, a "
                                "candidate for the author): lone-led provinces (lone stamps >= 30% of the stamp area) on the "
                                "WEST side of KE-R04 (bearing 200-340 deg from its nearest edge) within 250 km of the sea. The "
                                "locator's own KE-1 candidates (KE-RC01, 03, 08, 09, 10) lie east of KE-R04 and go to KE-2.")))

    # (c) PO-1: every Polnaria province whose centroid is inside, or within 150 km of, the triangle of
    # PO-R01/PO-R03/PO-R04's centroids.
    po_ranges = ledger["sheets"]["polnaria"]["ranges"]
    a = (po_ranges["PO-R01"]["cy"], po_ranges["PO-R01"]["cx"])
    b = (po_ranges["PO-R03"]["cy"], po_ranges["PO-R03"]["cx"])
    c = (po_ranges["PO-R04"]["cy"], po_ranges["PO-R04"]["cx"])
    buf_px = PO1_BUFFER_KM / POLNARIA_KM_PER_PX
    po_patches = ledger["sheets"]["polnaria"]["patches"]
    po1_ids, po1_dist_px = [], {}
    for p in po_patches:
        pt = (p["centroid_yx"][0], p["centroid_yx"][1])
        ok, d = point_near_triangle(pt, a, b, c, buf_px)
        if ok:
            po1_ids.append(p["patch"])
            po1_dist_px[p["patch"]] = round(d, 1)
    po1_ids = sorted(po1_ids, key=natural_num)
    found, unknown = resolve_provinces(ledger, "polnaria", po1_ids)
    union_km2, stamp_km2, n_lone = summarize(ledger, "polnaria", found)
    entries.append(dict(id="PO-1", sheet="polnaria", kind="new", parent=None,
                         description_verbatim=desc_for(ods_rows, "PO-1"), ledger_location=None,
                         provinces=found, n_provinces=len(found), union_km2=round(union_km2, 1),
                         stamp_km2=round(stamp_km2, 1), n_lone_stamps=int(n_lone), unknown_ids=unknown,
                         notes=(f"triangle of PO-R01/PO-R03/PO-R04 centroids, expanded {PO1_BUFFER_KM:.0f} km "
                                f"({buf_px:.1f} px at {POLNARIA_KM_PER_PX} km/px); a province counts if its "
                                f"centroid is inside the triangle or within that buffer of an edge. "
                                f"Per-province distance to the (unbuffered) triangle, km: "
                                + ", ".join(f"{p}={round(po1_dist_px[p]*POLNARIA_KM_PER_PX,1)}" for p in po1_ids))))

    # ---- ONE REGION PER PROVINCE (R101-1). A province the author NAMED (kinds bound_named / new / sub) belongs to that
    # region; a bound_primary / bound_rule / carried list loses it. Between two un-named claims the region whose ledger
    # candidate lies nearest its anchor keeps it (e.g. MA-RC04: 23 km from MA-R02 against 348 km from MA-R01), else the
    # earlier entry. Removals are recorded in the losing entry's notes and its totals are recomputed.
    named_kinds = ("bound_named", "new", "sub")
    owner = {}
    for e in entries:
        if e["kind"] in named_kinds:
            for p in e["provinces"]:
                owner.setdefault((e["sheet"], p), e["id"])

    def anchor_km(e, p):
        reg = region_by_id(ledger, e["id"]) if e["kind"] in ("bound_primary",) else None
        if reg:
            for c in reg.get("candidates", []):
                if c["patch"] == p and c.get("hits"):
                    return float(c["hits"][0].get("km", 1e9))
        return 1e9
    for e in entries:
        if e["kind"] in named_kinds:
            continue
        for p in e["provinces"]:
            key = (e["sheet"], p)
            if key not in owner:
                owner[key] = e["id"]
            elif owner[key] != e["id"]:
                other = next(x for x in entries if x["id"] == owner[key])
                if other["kind"] not in named_kinds and anchor_km(e, p) < anchor_km(other, p):
                    owner[key] = e["id"]
    for e in entries:
        lost = [p for p in e["provinces"] if owner.get((e["sheet"], p)) != e["id"]]
        if lost:
            e["provinces"] = [p for p in e["provinces"] if p not in lost]
            e["n_provinces"] = len(e["provinces"])
            u_, s_, l_ = summarize(ledger, e["sheet"], e["provinces"])
            e["union_km2"], e["stamp_km2"], e["n_lone_stamps"] = round(u_, 1), round(s_, 1), int(l_)
            moved = {p: owner[(e["sheet"], p)] for p in lost}
            e["removed_to_other_region"] = moved
            moved_txt = ", ".join(p + "->" + moved[p] for p in lost)
            e["notes"] = (e.get("notes") or "") + " One-region-per-province: " + moved_txt + "."

    return entries


# ---------------------------------------------------------------------------------------------------------------
def write_md(entries, ods_rows, out: Path):
    by_sheet = {}
    for e in entries:
        by_sheet.setdefault(e["sheet"], []).append(e)
    lines = [f"# Rough-country bindings ({AUTHORITY}), {date.today()}", "",
             f"The author's table in `{RULING}` resolved against `rough_country_locator_20260926_v1/ledger.json`. "
             f"{len(ods_rows)} table rows parsed from the ODS; {len(entries)} bound entries produced.", ""]
    tot_union = tot_stamp = tot_lone = tot_prov = 0
    tot_unknown = 0
    for slug in sorted(by_sheet):
        lines += [f"## {slug}", "",
                  "| id | kind | parent | n provinces | union km2 | stamp km2 | n lone stamps | unknown ids | description |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for e in sorted(by_sheet[slug], key=lambda e: e["id"]):
            desc = (e["description_verbatim"] or "").replace("|", "/")[:90]
            lines.append(f"| {e['id']} | {e['kind']} | {e['parent'] or '—'} | {e['n_provinces']} | "
                         f"{e['union_km2']:,.0f} | {e['stamp_km2']:,.0f} | {e['n_lone_stamps']} | "
                         f"{', '.join(e['unknown_ids']) or '—'} | {desc} |")
            tot_union += e["union_km2"]; tot_stamp += e["stamp_km2"]; tot_lone += e["n_lone_stamps"]
            tot_prov += e["n_provinces"]; tot_unknown += len(e["unknown_ids"])
        lines.append("")
    lines += [f"**Totals: {len(entries)} entries, {tot_prov} province references, "
              f"{tot_union:,.0f} km2 union, {tot_stamp:,.0f} km2 stamp, {tot_lone} lone stamps, "
              f"{tot_unknown} unknown ids.**", ""]
    (out / "BINDINGS.md").write_text("\n".join(lines), encoding="utf-8")
    return dict(entries=len(entries), province_refs=tot_prov, union_km2=round(tot_union, 1),
                stamp_km2=round(tot_stamp, 1), n_lone_stamps=int(tot_lone), unknown_ids=int(tot_unknown))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", required=True, help="rf1/rough_country_locator_20260926_v1 directory")
    ap.add_argument("--ods", required=True, help='"range rough side descriptions.ods" path')
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    ledger_dir = Path(a.ledger)
    ledger = json.loads((ledger_dir / "ledger.json").read_text(encoding="utf-8"))
    ods_rows = parse_ods_sheet1(Path(a.ods))
    out.mkdir(parents=True)

    entries = build_entries(ledger, ods_rows)

    bad = [(e["id"], e["unknown_ids"]) for e in entries if e["unknown_ids"]]
    report = dict(producer=Path(__file__).name, date=str(date.today()), authority=AUTHORITY, ruling=RULING,
                  inputs=dict(ledger=str(ledger_dir), ods=str(a.ods), ledger_authority=ledger.get("authority"),
                              ledger_date=ledger.get("date")),
                  source_table=dict(n_rows=len(ods_rows), rows=ods_rows),
                  entries=entries)
    totals = write_md(entries, ods_rows, out)
    report["totals"] = totals
    (out / "bindings.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")

    per_sheet = {}
    for e in entries:
        s = per_sheet.setdefault(e["sheet"], dict(entries=0, union_km2=0.0, stamp_km2=0.0, n_lone_stamps=0))
        s["entries"] += 1; s["union_km2"] += e["union_km2"]; s["stamp_km2"] += e["stamp_km2"]; s["n_lone_stamps"] += e["n_lone_stamps"]
    print("BINDINGS_OK", out, json.dumps(totals), flush=True)
    print("PER_SHEET", json.dumps(per_sheet), flush=True)
    if bad:
        print("UNKNOWN_IDS_FOUND:", json.dumps(bad), file=sys.stderr, flush=True)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
