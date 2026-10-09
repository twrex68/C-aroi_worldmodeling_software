"""c1_rough_region_bindings_v2.py -- v1 with the R103-2 tilts (ADQ-125 a): UA-3 toward 0 deg drop 0.5; KE-2 lower toward 225 deg
drop 0.5; SI-3 toward 270 deg drop 0.5; LP-8 drop 0.3 (was 0.5) at 270 deg. Only those four MAP entries change (tilt, open note,
ruling string); outputs rough_region_bindings_all_v2.json / .md. Same --src / --out / --exclude interface (S12, 2026-09-26).

c1_rough_region_bindings_v1.py -- the ALL-SHEET region bindings in Stage C v16/v17's --regions format: the tracked producer,
agent C's build_bindings_all.py with --src / --out / --exclude added by the integrator (S12, 2026-09-26; nothing else changed).
--exclude KE-1 applies R100-2's KE-1 row ('do not raise the entire west-coast plain into a plateau'): KE-1 keeps v15's local
lone-cluster behaviour instead of a region raise.

    python c1_tracked_run_v2.py --authority 'R101-1; R102-1/2' --why '...' -- c1_rough_region_bindings_v1.py --src <bindings.json> --out <dir> --exclude KE-1

agent C (S12, 2026-09-26): the ALL-SHEET region bindings in Stage C v16's --regions format, from the tracked author
bindings rf1/rough_country_bindings_20260926_v1/bindings.json (R101-1) with the readings of R102 applied.

  * kind  = the fraction kind (R102-1's table: c1_rough_regions_v1.REGION_KINDS), assigned per entry from the author's
            verbatim description by the MAP below (each with its basis; 'fits none' -> 'hill and valley', as instructed);
  * tilt  = only where the description says "sloping down / fading to the <direction> plain(s)" (R102-2: 270 deg,
            drop 0.6 on ET-1, 0.5 on ET-3; the same reading elsewhere, drop 0.5 unless the wording says more);
  * ET-RC11 moves from ET-2 (the tracked file's one-region-per-province choice) to ET-3 (R102-2);
  * ET-3's four southernmost provinces take 'raised plateau' (R102-2);
  * parent carried for the sub-regions; the tracked binding type is kept as 'binding'.

Writes rough_region_bindings_all_v1.json and rough_region_bindings_all_v1.md (the per-entry table) in this folder.
"""
import json
from pathlib import Path

import argparse
_ap = argparse.ArgumentParser()
_ap.add_argument("--src", required=True, help="the tracked bindings.json (rf1/rough_country_bindings_20260926_v1)")
_ap.add_argument("--out", required=True)
_ap.add_argument("--exclude", nargs="*", default=[], help="region ids left out of --regions (e.g. KE-1 per R100-2)")
ARGS = _ap.parse_args()
SRC = Path(ARGS.src)
AC = Path(ARGS.out)
if AC.exists():
    raise SystemExit(f"REFUSED: {AC} exists")
AC.mkdir(parents=True)
KINDS = {"raised plateau / canyonlands": (0.35, 0.55), "high plateau canyon and valley": (0.35, 0.55), "raised plateau": (0.35, 0.55),
         "raised ridge and hill": (0.25, 0.45), "canyon and hill": (0.25, 0.45), "hill and valley": (0.18, 0.35), "rolling": (0.18, 0.35)}
# id: (kind, fit, basis, tilt or None, open candidate or None)
MAP = {
    "LP-1": ("raised plateau / canyonlands", "fits", "'rough front range with canyonlands'", None,
             "'fading from mountain to fjordland' names no compass direction: no tilt applied; a tilt away from LP-R02 toward the fjordland is a candidate"),
    "LP-2": ("raised ridge and hill", "partial", "'mountain front upper hill country': upper (raised) hill country at the range front; no 'upper hill' kind", None, "alternative: hill and valley"),
    "LP-3": ("hill and valley", "fits none", "'furthest southern extent of fjordlands high country': no fjord/high-country kind (default)", None,
             "candidate: raised plateau ('high country'); where R94 fjord uplands (upl_type 1) cover it they govern, regions never overwrite them"),
    "LP-4": ("hill and valley", "fits", "'hills and valleys to the west and raised fin valleys' (the 'small mountain range' is LP-R11, range cells are never region cells)", None,
             "candidate: raised ridge and hill for 'raised fin valleys'"),
    "LP-5": ("hill and valley", "partial", "'hill country that transitions to light fjordlands north': hill country; no 'hill country' kind", None,
             "'transitions to light fjordlands north' is not a plains fade: no tilt applied"),
    "LP-6": ("hill and valley", "fits", "'hill and valley dissected country'", None, None),
    "LP-7": ("raised plateau / canyonlands", "fits", "'canyonlands, buttes, mesas, similar to utah rough country'", None,
             "'fading into the LP-R03 mountains' is a join with the range, not a plains fade: no tilt applied"),
    "LP-8": ("raised plateau", "partial", "'fades to a high plain in the west' (a HIGH plain: raised); the Utah-like canyons 'near lp-ro3' are LP-7's", {"toward_deg": 270.0, "drop": 0.3},
             "R103-2 (ADQ-125 a): 'fades to a high plain in the west' = tilt 270 deg, drop 0.3 (a high plain: less than the default 0.5)"),
    "MA-1": ("raised plateau / canyonlands", "fits", "'raised hinterlands with canyons, valleys, hills and mesas'", None, None),
    "MA-2": ("rolling", "fits", "'rolling hill country from mountains to shores'", None, None),
    "SI-1": ("hill and valley", "fits", "'northern hill and valley country'", None, None),
    "SI-1b": ("raised plateau / canyonlands", "partial", "'uplifts slightly to a raised plateau ... with more pronounced canyons, hills, and buttes'", None,
              "'uplifts slightly' may argue for canyon and hill (0.25 / 0.45)"),
    "SI-1c": ("rolling", "fits", "'plateau softens and lowers, features turn to rolling hills and valleys'", None, None),
    "SI-2a": ("hill and valley", "partial", "'hill country that raises and slopes into the small range of SI-R02'", None,
              "'raises and slopes into SI-R02' names no compass direction: a tilt away from SI-R02 is a candidate, not applied"),
    "SI-2b": ("raised plateau", "partial", "'the raised backlands of SI-RC01 which has rolling hills and the occasional raised peak'", None, "alternative: rolling"),
    "SI-3": ("raised plateau", "fits", "'a raised central plateau ... plateau is gentle rolling hills'", {"toward_deg": 270.0, "drop": 0.5},
             "R103-2 (ADQ-125 a): 'Gentle Sloping from the west into a raised central plateau' = tilt 270 deg, drop 0.5; "
             "'the east side having a sharper drop back to the lower elevated coast' needs the escarpment exception (not implemented)"),
    "ALT-1": ("rolling", "fits", "'Rolling hill and valley country with occasional large dramatic peak'", None, None),
    "ALT-2": ("raised plateau / canyonlands", "fits", "'Raised central plains ... interior is canyons, buttes, mesas, valleys, and rough extreme terrain'", None,
              "'cliffs on the northern shoreline of 200-400 m' need the escarpment exception (not implemented)"),
    "ALT-3": ("hill and valley", "fits", "'western hill and valley country with winding fin valleys'", None, None),
    "ALT-4": ("hill and valley", "fits none", "'rough hill country': no rough-hill kind (default)", None, "candidate: raised ridge and hill for 'rough'"),
    "UA-1": ("raised plateau", "partial", "'raised riftland territory, extreme and dramatic terrain': raised; no rift kind", None,
             "the Y-front and outlets are kept by the class restriction (rift / range / margin cells are never region cells); candidate: raised plateau / canyonlands (same fractions)"),
    "UA-2": ("hill and valley", "fits", "'hill and valley country'", None, None),
    "UA-3": ("hill and valley", "partial", "'dissected hill country'", {"toward_deg": 0.0, "drop": 0.5}, "R103-2 (ADQ-125 a): 'softening to the north' = tilt toward 0 deg (north), drop 0.5"),
    "UA-4": ("hill and valley", "fits", "'hill and valley country in the plains'", None, None),
    "KG-1": ("raised plateau / canyonlands", "fits", "'raised valley with dissected canyons, valleys, and mesas'", None, None),
    "KG-2": ("rolling", "fits", "'western rolling hill and valley country'", None, None),
    "KG-3": ("canyon and hill", "partial", "'canyon and valley country': canyons, no 'raised'/'high'", None, "alternative: high plateau canyon and valley (its words, but it says no 'high plateau')"),
    "KT-1": ("hill and valley", "fits", "'hill and valley country with occasional canyons'", None, None),
    "KU-1a": ("raised plateau", "fits", "'hill and valley on raised plateau'", None, None),
    "KU-1b": ("high plateau canyon and valley", "fits", "'raised plateau and heavily dissected canyon and valley land'", None, None),
    "KU-1c": ("hill and valley", "fits", "'gentle hill and valley country with occasional lone mountain'", None, None),
    "KE-1": ("hill and valley", "fits none", "no author description (R101-1 does not mention KE-1; R100-2 row: 'west-coast lone peaks rising out of flat plains')", None,
             "R100-2 says 'the west-coast plain is NOT raised into a plateau': a region raises it (0.18 / 0.35 of the summit envelope); option: leave KE-1 out of --regions"),
    "KE-2": ("hill and valley", "fits", "'soft hills and valleys'", {"toward_deg": 225.0, "drop": 0.5},
             "R103-2 (ADQ-125 a): 'roughen and raise to the north and east' = lower toward 225 deg (the south-west), drop 0.5"),
    "PO-1": ("raised plateau / canyonlands", "fits", "'Raised plateau with rough valleys, canyons, and broken uplifted terrain'", None, None),
    "ET-1": ("high plateau canyon and valley", "fits", "'high plateau canyon and valley country'", {"toward_deg": 270.0, "drop": 0.6},
             "R102-2: 'sloping down into the western plains' = tilt 270 deg, drop 0.6 (confirmed)"),
    "ET-2": ("canyon and hill", "fits", "'canyon and hill country'", None, "R102-2: ET-RC11 is ET-3's, removed here"),
    "ET-3": ("raised ridge and hill", "fits", "'raised ridge and hill country'; 'south is a raised plateau' = ET-RC29, 11, 18, 36 (R102-2)", {"toward_deg": 270.0, "drop": 0.5},
             "R102-2: 'fading to the western plains' = tilt 270 deg, drop 0.5 (confirmed); ET-RC11 added from ET-2"),
}
PROVINCE_KINDS = {"ET-3": {"ET-RC29": "raised plateau", "ET-RC11": "raised plateau", "ET-RC18": "raised plateau", "ET-RC36": "raised plateau"}}
SLUG_ORDER = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith", "kal_ushar", "karas_guran", "kethara", "lp", "maris", "sironia", "polnaria"]

B = json.loads(SRC.read_text(encoding="utf-8"))
entries = B["entries"]
assert len(entries) == 37 and set(MAP) == {e["id"] for e in entries}, sorted(set(MAP) ^ {e["id"] for e in entries})
regions = {}
changes = []
for slug in SLUG_ORDER:
    for e in [e_ for e_ in entries if e_["sheet"] == slug]:
        kind, fit, basis, tilt, opn = MAP[e["id"]]
        assert kind in KINDS
        provs = list(e["provinces"])
        if e["id"] == "ET-2" and "ET-RC11" in provs:
            provs.remove("ET-RC11"); changes.append("ET-RC11 removed from ET-2 (R102-2)")
        if e["id"] == "ET-3" and "ET-RC11" not in provs:
            provs.append("ET-RC11"); changes.append("ET-RC11 added to ET-3 (R102-2)")
        r = dict(sheet=slug, provinces=provs, kind=kind, kind_fit=fit, kind_basis=basis, binding=e["kind"], parent=e["parent"],
                 description=e["description_verbatim"], ruling="R101-1 (bindings), R102-1 (the height rule and fractions)" + ("; R102-2" if e["id"].startswith("ET-") else "")
                 + ("; R103-2 (the tilt)" if e["id"] in ("UA-3", "KE-2", "SI-3", "LP-8") else ""),
                 tracked_notes=e.get("notes"))
        if tilt:
            r["tilt"] = tilt
        if e["id"] in PROVINCE_KINDS:
            r["province_kinds"] = PROVINCE_KINDS[e["id"]]
        if opn:
            r["open"] = opn
        regions[e["id"]] = r
for _x in ARGS.exclude:
    if _x in regions:
        regions.pop(_x)
        changes.append(_x + " EXCLUDED from --regions by the integrator (R100-2: its ground is not raised into a plateau; v15 lone-cluster behaviour stands)")
out = dict(schema="rough_region_bindings_v1", producer="c1_rough_region_bindings_v2.py (v1 + the R103-2 tilts; S12, 2026-09-26)", excluded=ARGS.exclude,
           authority="R101-1 (the author's bindings), R102-1 (ADQ-117 a: the regional envelope; the fraction table), R102-2 (ADQ-118 a: ET-RC11 in ET-3; ET-3 south; the westward tilts), R102-3, R103-2 (ADQ-125 a: the UA-3, KE-2, SI-3 tilts; LP-8 drop 0.3)",
           source=str(SRC), ledger="rf1/rough_country_locator_20260926_v1/ledger.json", run_with="--regions <this file> --region-env-sigma-km 60 (R102-1)",
           kinds={k: dict(mean_frac=v[0], peak_frac=v[1], status="R102-1: the implementation values") for k, v in KINDS.items()},
           changes_from_tracked_bindings=changes, regions=regions)
(AC / "rough_region_bindings_all_v2.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
md = ["# All-sheet rough-country region bindings for Stage C v16 (--regions), agent C, 2026-09-26", "",
      f"Source: `{SRC}` (37 entries, R101-1). Run with `--regions rough_region_bindings_all_v2.json --region-env-sigma-km 60` (R102-1; tilts R102-2, R103-2).",
      "Kind fractions (R102-1): " + "; ".join(f"{k} {v[0]} / {v[1]}" for k, v in KINDS.items()) + ".",
      "Changes from the tracked bindings: " + "; ".join(changes) + ".", "",
      "| # | id | sheet | parent | provinces | author's description (verbatim) | kind | fit | basis | tilt | open |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for i, (rid, r) in enumerate(regions.items(), 1):
    t = f"{r['tilt']['toward_deg']:.0f} deg, drop {r['tilt']['drop']}" if r.get("tilt") else "—"
    pv = ", ".join(p.split("-RC")[1] for p in r["provinces"]) if len(r["provinces"]) <= 16 else f"{len(r['provinces'])} provinces"
    pk = f" (south: {', '.join(r['province_kinds'])} = raised plateau)" if r.get("province_kinds") else ""
    md.append(f"| {i} | {rid} | {r['sheet']} | {r['parent'] or '—'} | {pv} | {r['description'] or '(none)'} | {r['kind']}{pk} | {r['kind_fit']} | {r['kind_basis']} | {t} | {r.get('open') or '—'} |")
(AC / "rough_region_bindings_all_v2.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("regions", len(regions), "changes", changes)
from collections import Counter
print(Counter(r["kind"] for r in regions.values()))
print("tilts", {k: v["tilt"] for k, v in regions.items() if v.get("tilt")})
