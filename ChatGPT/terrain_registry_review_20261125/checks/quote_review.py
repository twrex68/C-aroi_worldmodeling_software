"""Compare all registered quotations with pinned sources, and project reviewed quote edits."""
import argparse
from collections import Counter
from copy import deepcopy
from functools import cache
import json
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[3]
PIN = "f50416349756c17e74cc56140642f144ae29046f"
REG = "ChatGPT/world_model/obligations/REGISTRY.json"
ANSWERS = "ChatGPT/world_model/obligations/records/AUTHOR_ANSWERS_2026-11-23.md"
MANIFEST = Path(__file__).with_name("QUOTE_REVIEW.json")


@cache
def source(path):
    data = subprocess.check_output(["git", "show", PIN + ":" + path], cwd=ROOT)
    return data.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")


def exact_span(path, start, text):
    body = source(path)
    if body[start:start + len(text)] != text:
        raise ValueError(f"Passage absent from {path}")
    return {"source_file": path, "source_line": body.count("\n", 0, start) + 1,
            "column": start - body.rfind("\n", 0, start), "text": text}


def locate(path, quote, near, *, wrapped=False):
    # The only tolerances used to locate a wrapped passage are physical whitespace
    # and the Markdown quote leader on a continuation line. Return the original span.
    pat = re.escape(quote)
    if wrapped:
        parts = re.split(r"\s+", quote)
        pat = r"(?:[ \t]+|[ \t]*\n(?:[ \t]*>[ \t]?)?[ \t]*)+".join(map(re.escape, parts))
    body = source(path)
    matches = list(re.finditer(pat, body))
    if not matches:
        return None
    nearest = min(matches, key=lambda m: (abs(body.count("\n", 0, m.start()) + 1 - near), m.start()))
    return exact_span(path, nearest.start(), nearest.group())


def bounded(path, first, last, begin, end):
    lines = source(path).splitlines(keepends=True)
    section = "".join(lines[first-1:last])
    offset = section.index(begin)
    limit = section.index(end, offset) + len(end)
    return exact_span(path, sum(map(len, lines[:first-1])) + offset, section[offset:limit])


# Each range and pair of literal endpoints below was checked in the author's
# own speech in the named source. Do not reconstruct spelling or punctuation.
BASIN_PASSAGES = {
    "OBL-R127-1-Altruaesia": (9,19,"C7 flows","to the south."),
    "OBL-R127-1-ElaTarem": (30,35,"c16 drains","into the bay."),
    "OBL-R127-1-KalTorith": (37,42,"C9 drains","north and east."),
    "OBL-R127-1-KarasGuran": (50,56,"C3 balanced","shore. C14 flows east to the shore."),
}


def answer(line, quoted=None):
    text = source(ANSWERS).splitlines()[line-1]
    if quoted is None:
        quoted = re.search(r':\*\* "([^"]+)"$', text).group(1)
    if quoted not in text:
        raise ValueError(f"Missing answer at line {line}")
    return bounded(ANSWERS, line, line, quoted, quoted)


def amended(row, primary):
    key = row["obligation_id"]
    more = {
        "OBL-R121-2a": [(278,"ranges get modest apron.")],
        "OBL-ADQ138-2026-11-25": [(286,"Yes, 60/40")],
        "OBL-R104-4": [(302,None)],
        "OBL-R127-1-Palantine": [(302,None)],
        "OBL-R44-2": [(328,None)],
        "OBL-RANGE-NAMES-2026-11-25": [(361,None),(365,None)],
    }.get(key, [])
    return [primary] + [answer(line, phrase) for line, phrase in more]


def manually_read(row):
    key, path = row["obligation_id"], row["source_file"]
    if key in BASIN_PASSAGES:
        first,last,begin,end = BASIN_PASSAGES[key]
        return "punctuation_or_abbreviation", [bounded(path,first,last,begin,end)]
    if key == "OBL-R128-1-Lishan":
        return "capitalization", [bounded(path,10,11,"For Lishan","as shown")]
    if key == "OBL-R121-6":
        return "unicode_spelling", [bounded(path,87,87,"in C:","circled in red")]
    if key == "OBL-R89-2d":
        return "integrator_summary_replaced_by_author", [bounded(path,9,9,"Kethara r04","r01 andean")]
    if key == "OBL-R101-1-KE-1":
        # R101 explicitly says the author did not address KE-1. Retain the
        # registry decision and its source, withdraw only the false attribution.
        return "editorial_silence_no_author_quote", []
    if key == "OBL-R151-core-dominance":
        return "separate_author_replies", [answer(292), answer(334)]
    if key == "OBL-R94-ext":
        return "separate_author_replies", [bounded(path,8,10,"follow a similar","that."),
                                          bounded(path,11,11,"this includes","ulthwain/arisca")]
    if key == "OBL-R80-2":
        lines = source(path).splitlines(keepends=True)
        # This line contains an editorial label followed by the author reply.
        pos = sum(map(len,lines[:12])) + lines[12].rindex("Secondary windows")
        return "separate_author_replies", [bounded(path,12,12,"Eterna + Noxa","Eterna + Noxa"),
                                          exact_span(path,pos,"Secondary windows")]
    pairs = {
        "OBL-R114-6": [(13,13,"How much of Karas","is accepted"),(13,13,"Fix larens","Fix larens")],
        "OBL-R79-1": [(5,5,"Flag the climate instead","Flag the climate instead"),
                      (5,6,"we were always","and tuning")],
        "OBL-LP-EARTH-SEEDED-REPAIR-PLAN-2026-11-11-spanish-masks-confirmed":
            [(1,1,"Confirm both masks","Confirm both masks"),(1,1,"Approve 240 seconds","Approve 240 seconds")],
        "OBL-D-40": [(368,368,"Not yet","Not yet"),(368,368,"Own class (D)","as supplement")],
    }
    if key in pairs:
        sections = [bounded(path,*p) for p in pairs[key]]
        return "separate_author_replies", sections
    return "unresolved_attribution", []


def inspect(row):
    key = row["obligation_id"]
    path, line = row["source_file"], row["source_line"]
    old = row.get("author_verbatim")
    rec = dict(id=key, status=row["status"], source_file=path, source_line=line, prior=old)
    if not old:
        return dict(rec, classification="no_registered_quotation")
    hit = locate(path, old, line)
    if hit:
        mode, passages = "literal", amended(row,hit)
    else:
        hit = locate(path, old, line, wrapped=True)
        if hit:
            mode = "markdown_wrap" if "\n>" in hit["text"] else "physical_whitespace"
            passages = amended(row,hit)
        else:
            mode, passages = manually_read(row)
    rec.update(classification=mode, passages=passages)
    if mode == "unresolved_attribution":
        return rec
    fields = {}
    new = passages[0]["text"] if passages else None
    if old != new:
        fields["author_verbatim"] = new
    if len(passages)>1:
        fields["author_quote_sources"] = passages
    if "\u2014" in json.dumps(fields,ensure_ascii=False):
        raise ValueError("Source contains prohibited punctuation. Needs individual source spans: " + key)
    if fields:
        rec["set"] = fields
    return rec


def make():
    doc = json.loads(source(REG))
    checks = [inspect(r) for r in doc["obligations"]]
    summary = {}
    for population, subset in (("all",checks),("current",[r for r in checks if r["status"]=="CURRENT"])):
        counts = Counter(r["classification"] for r in subset)
        summary[population] = dict(rows=len(subset), classes=dict(sorted(counts.items())),
            original_populated=sum(bool(r["prior"]) for r in subset), original_literal=counts["literal"],
            proposed_literal=sum(bool(r.get("passages")) for r in subset),
            affected_rows=sum("set" in r for r in subset))
    return dict(revision=PIN, registry=REG, normalization="CRLF/CR to LF only for literal comparison",
                summary=summary, records=checks)


def apply_quotes(doc, review):
    """Return a copy with only reviewed quote fields updated. Never write a registry here."""
    updated = deepcopy(doc)
    by_id = {r["obligation_id"]:r for r in updated["obligations"]}
    for rec in review["records"]:
        if "set" not in rec:
            continue
        r = by_id[rec["id"]]
        new = rec["set"].get("author_verbatim",rec["prior"])
        if r["source_file"] != rec["source_file"] or r["author_verbatim"] not in (rec["prior"],new):
            raise ValueError(f"Concurrent quotation/source change for {rec['id']}")
        if "author_quote_sources" in r and r["author_quote_sources"] != rec["set"].get("author_quote_sources"):
            raise ValueError(f"Concurrent passage change for {rec['id']}")
        r.update(rec["set"])
    return updated


def verify(doc):
    """Validate every populated scalar and exact source coordinates of each additional passage."""
    numbers = {group: Counter() for group in ("all", "current")}
    problems = []
    for row in doc["obligations"]:
        populated = bool(row.get("author_verbatim"))
        literal = populated and row["author_verbatim"] in source(row["source_file"])
        for group in (("all","current") if row["status"] == "CURRENT" else ("all",)):
            numbers[group]["rows"] += 1
            numbers[group]["populated"] += populated
            numbers[group]["literal"] += bool(literal)
            numbers[group]["supplemental_passages"] += max(0,len(row.get("author_quote_sources",()))-1)
        if populated and not literal:
            problems.append(row["obligation_id"])
        passages = row.get("author_quote_sources",())
        if passages and passages[0]["text"] != row["author_verbatim"]:
            problems.append(row["obligation_id"]+" primary passage")
        for part in passages:
            lines = source(part["source_file"]).splitlines(keepends=True)
            start = sum(map(len,lines[:part["source_line"]-1])) + part["column"]-1
            if exact_span(part["source_file"],start,part["text"]) != part:
                problems.append(row["obligation_id"]+" supplemental passage")
    if problems:
        raise ValueError("Quotation verification failed for "+", ".join(problems))
    return numbers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--write-manifest", action="store_true")
    group.add_argument("--apply-json", type=Path, metavar="CURRENT_REGISTRY")
    group.add_argument("--verify-json", type=Path, metavar="PROJECTED_REGISTRY")
    parser.add_argument("--output", type=Path, help="Fresh output path for the projected registry")
    args = parser.parse_args()
    review = make()
    baseline = json.loads(source(REG))
    projected = apply_quotes(baseline,review)
    checked = verify(projected)
    if apply_quotes(projected,review) != projected:
        raise ValueError("Pinned quotation projection is not idempotent")
    raw = (json.dumps(review,ensure_ascii=False,indent=1)+"\n").encode()
    if args.write_manifest:
        MANIFEST.write_bytes(raw)
    elif json.loads(MANIFEST.read_bytes()) != review:
        raise SystemExit("Pinned source manifest and regenerated review differ.")
    if args.apply_json:
        if not args.output or args.output.exists():
            parser.error("--apply-json requires a fresh --output path")
        original = args.apply_json.read_bytes()
        doc = json.loads(original)
        result = apply_quotes(doc,review)
        if apply_quotes(result,review) != result:
            raise AssertionError("Quote projection is not idempotent")
        text = json.dumps(result,ensure_ascii=False,indent=1)+"\n"
        data = text.replace("\n","\r\n").encode() if b"\r\n" in original else text.encode()
        if original.startswith(b"\xef\xbb\xbf"):
            data = b"\xef\xbb\xbf" + data
        with args.output.open("xb") as stream:
            stream.write(data)
    elif args.output:
        parser.error("--output needs --apply-json")
    elif args.verify_json:
        checked = verify(json.loads(args.verify_json.read_bytes()))
    print(json.dumps(review["summary"]))
    print(json.dumps({"verified":checked}))


if __name__=="__main__":
    main()
