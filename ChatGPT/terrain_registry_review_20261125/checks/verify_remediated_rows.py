"""Read back the five post-remediation changes independently of the pinned baseline report."""
import argparse
import csv
import hashlib
import io
import json
import re

from source_first_review import BASE, REGISTRY, REVIEW, ROOT, at_base


def validate(condition, detail):
    if not condition:
        raise ValueError(detail)


def check_rows():
    data = (ROOT / REGISTRY).read_bytes()
    csv_bytes = (ROOT / REGISTRY).with_suffix(".csv").read_bytes()
    rows = {r["obligation_id"]: r for r in json.loads(data)["obligations"]}
    baseline = {r["obligation_id"]: r for r in json.loads(at_base(REGISTRY))["obligations"]}
    table = {r["obligation_id"]: r for r in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8-sig")))}
    # The expected evidence comes from the heading and the selected option in the pinned sources.
    sheets = {"lp","alturasia","arisca_ulthwain","ela_tarem","farhold_group","kal_torith","kal_ushar",
              "karas_guran","kethara","maris","polnaria","sironia"}
    cases = [
        ("R108-1", 8, sheets, ["1,100 m", "collaps", "fjord", "lake shore", "35 degree"],
         "1,100 m cliff collapse recorded. The 35 degree talus and treatment of fjord and lake shores are attributed to the historical application."),
        ("R108-2", 23, {"world"}, ["native per-cell", "inland lakes counted as land", "155.29 million square miles", "28.96%"],
         "Planet-wide native area convention and historical total recorded."),
        ("R123-1", 3, sheets, ["90th percentile", "40 km", "1,250 m", "3,000 m or less", "3,000 m at crest heights of 4,500 m or more", "smoothly"],
         "Crest percentile, metric radius, lower and upper thresholds and minima, and smooth transition recorded."),
        ("R124-1", 5, {"lp","ela_tarem","alturasia"}, ["30 km", "0.45 on Alturasia", "0.35 on Ela Tarëm and LP", "exempts"],
         "Authored mountain-share extent and the three sheet thresholds recorded, with the specific Alturasia exception."),
        ("R108-4", 42, {"karas_guran","kethara","kal_torith"}, ["KARAS_GURAN-ISL-017","12,948","1,200 m","KETHARA-ISL-040","1,968","KAL_TORITH-ISL-019","109 km2"],
         "The three island IDs, classes and plateau treatment are preserved and assigned to their three sheets. The non-LP row still has no spatial locator."),
    ]
    checks = []
    for source_id, line, scope, required, note in cases:
        oid = "OBL-" + source_id
        r = rows[oid]
        source = "AUTHOR_RULINGS_2026-10-%s_%s.md" % ("01" if source_id.startswith("R108-") else "02", source_id.split("-")[0])
        validate(r["source_file"] == source and r["source_line"] == line, oid + " source")
        lines = at_base(source).decode("utf-8-sig").splitlines()
        date = re.search(r"\d{4}-\d{2}-\d{2}", lines[0]).group()
        validate(r["date"] == date and r["author_verbatim"] in "\n".join(lines[line-1:line+1]), oid + " date and quote")
        validate(r["status"] == "CURRENT" and set(r["sheets"]) == scope, oid + " scope")
        validate(all(t.casefold() in r["decision"].casefold() for t in required), oid + " required elements")
        c = table[oid]
        validate(all(c[k] == str(r[k]) for k in ("decision","date","source_id","status","source_file","source_line"))
                 and c["sheets"].split() == r["sheets"], oid + " CSV comparison")
        if source_id == "R108-4":
            validate(baseline[oid]["sheets"] == ["unassigned"] and r["values"] == baseline[oid]["values"], oid + " prior and current classes")
        else:
            validate(oid not in baseline, oid + " should be an addition")
        checks.append(dict(obligation_id=oid, date=date, source=source, line=line, sheets=r["sheets"],
                           locator_present=bool(r["locator"]), verified=note))
    remaining = ["Eversummer rename and membership", "Raised-interior lake clause outside Maris", "Farhold exemption locator"]
    validate("OBL-R108-3" not in rows and "Eversummser" in rows["OBL-R41-3"]["decision"], remaining[0])
    validate(rows["OBL-R123-2"]["sheets"] == ["maris"] and rows["OBL-R123-2"]["locator"] is None, remaining[1])
    validate(rows["OBL-R123-3"]["sheets"] == ["farhold_group"] and rows["OBL-R123-3"]["locator"] is None, remaining[2])
    return dict(base_commit=BASE, base_registry_sha256=hashlib.sha256(at_base(REGISTRY)).hexdigest(),
                observed_working_registry_sha256=hashlib.sha256(data).hexdigest(),
                observed_working_csv_sha256=hashlib.sha256(csv_bytes).hexdigest(),
                changes=checks, remaining=remaining)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = REVIEW / "checks/SOURCE_FIRST_REMEDIATION.json"
    doc = check_rows()
    raw = (json.dumps(doc, indent=2, ensure_ascii=False)+"\n").encode("utf8")
    if args.check:
        validate(path.read_bytes() == raw, "Working files have changed since the saved remediation readback")
    else:
        path.write_bytes(raw)
    print("Verified five current changes, including dates, sources, scope, content, and CSV readback.")
