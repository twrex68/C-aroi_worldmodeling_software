"""Join the completed source-first clause pass to reviewed registry and precedence findings."""
import argparse
from collections import Counter
from functools import cache
import hashlib
import json
import re
import subprocess

from source_coverage_skeleton import ROOT, REVIEW, index


CLAUSES = REVIEW / "checks/SOURCE_CLAUSES_108_123.json"
BASE = "f50416349756c17e74cc56140642f144ae29046f"
REGISTRY = "ChatGPT/world_model/obligations/REGISTRY.json"


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


@cache
def at_base(path):
    return git("show", BASE + ":" + path)


def baseline_sources():
    result = []
    for prefix, tree in (("", BASE), ("ChatGPT/", BASE + ":ChatGPT")):
        names = git("ls-tree", "-z", "--name-only", tree).decode("utf8").split("\0")
        result.extend(prefix + name for name in names if re.fullmatch(r"AUTHOR_RULINGS_.*\.md", name))
    return sorted(result)


DECISIONS = "ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md"
QUEUE = "AUTHOR_DECISION_QUEUE.md"
P = {
    "options108": [QUEUE, 1226, 1229, "The queue decodes the adopted options and states the original observations, alternatives and units."],
    "options123": [QUEUE, 1116, 1118, "The three letter choices adopt the crest metric and floor band, the named lake adjustment and whole-group Farhold exemption."],
    "world_cap": ["AUTHOR_RULINGS_2026-10-01_R107.md", 58, 67, "R107 states the worldwide 1,100 m sea-cliff cap directly. Rolled exceedances had been report-only until the R108 decision."],
    "new_shores": ["AUTHOR_RULINGS_2026-10-02_R117.md", 45, 48, "The later fjord design carries the sea-cliff limit onto new shores."],
    "historic_refit": ["AUTHOR_RULINGS_2026-10-01_R110.md", 28, 33, "Records later c2 refits and separate handling of the island refit."],
    "area_use": ["AUTHOR_RULINGS_2026-10-01_R116.md", 43, 52, "The reef design consumes R108's island area as an input."],
    "area_canon": ["canon_final/02_geology_and_tectonics_REFRESHER.md", 39, 41, "The canon counts inland lakes in land area and retains R44's figure for comparison."],
    "later_split": ["AUTHOR_RULINGS_2026-10-04_R126.md", 26, 37, "Later continental splits and stale narrative rows require a separate refresh. The aggregate remains 155.29 million square miles."],
    "gazetteer": ["AUTHOR_GAZETTEER_TABLES.md", 17, 21, "The dated gazetteer note explicitly records the correction. Counting distinct island IDs gives 44 AU and 40 LP."],
    "later_larens": ["AUTHOR_RULINGS_2026-10-01_R114.md", 13, 13, "The later Larens coastline fix applies to KARAS_GURAN-ISL-017. It does not revise the island's size class."],
    "floor_parent": ["AUTHOR_RULINGS_2026-10-02_R121.md", 35, 52, "The earlier floor bands, continuous exits, default exceptions and conflict review are broader than R123's selected calculation."],
    "share": ["AUTHOR_RULINGS_2026-10-02_R124.md", 5, 22, "The author accepts 30 km mountain-share extent with 0.45 on Alturasia and 0.35 on Ela Tarëm and LP. The integrator retains 0.45 elsewhere and records that this replaces the proposed topology. This controls eligibility, distinct from the 40 km crest statistic controlling floor height."],
    "alt_exempt": ["AUTHOR_RULINGS_2026-10-02_R124.md", 24, 33, "The western Alturasia basin has a later specific low-floor exception. Its existence does not replace the Farhold exemption."],
    "later_water": [DECISIONS, 82, 92, "D-8 fixes an authored river level against a generated plain mean. Its recorded scope differs from Maris's explicit lake-with-basin adjustment."],
    "base": [DECISIONS, 616, 630, "D-91 keeps October geography, rebuilds relief around authored numbers and permits individual tools. Historical rollout instructions supply no present execution authority."],
    "specific": [DECISIONS, 692, 699, "D-99 preserves a specific ruling across a later general one and calls for confirmation where the two readings conflict."],
}
# Keys below are identifiers from the already completed source pass, never registry search seeds.
R108 = {
    "context": ("context", [], ["options108"]),
    "cliff.cap": ("missing", [], ["world_cap","new_shores","base"]),
    "cliff.talus": ("missing", [], ["options108","world_cap","base"]),
    "cliff.preservation": ("implementation_history", [], ["base"]),
    "cliff.waters": ("missing", [], ["options108","new_shores","base"]),
    "cliff.rollout": ("execution_history", [], ["historic_refit","base"]),
    "land.measure": ("missing", [], ["options108","area_canon","later_split"]),
    "land.total": ("missing", [], ["area_canon","later_split"]),
    "land.continents_lakes": ("historical_measurements", [], ["area_canon","later_split"]),
    "land.farhold": ("missing_remeasurement_context", [], ["area_use","area_canon"]),
    "name.spelling": ("partial", ["OBL-R107-12","OBL-R109-3","OBL-R41-3"], ["gazetteer"]),
    "name.members": ("missing", [], ["gazetteer"]),
    "islands.rebuild": ("text_present_spatial_gap", ["OBL-R108-4"], ["options108","historic_refit","base"]),
    "islands.karas": ("text_present_spatial_gap", ["OBL-R108-4","OBL-R114-6"], ["options108","later_larens"]),
    "islands.kethara": ("text_present_spatial_gap", ["OBL-R108-4"], ["options108"]),
    "islands.kal": ("text_present_spatial_gap", ["OBL-R108-4"], ["options108"]),
    "islands.refit": ("execution_history", ["OBL-R108-4"], ["historic_refit","base"]),
}
R123 = {
    "context": ("context", [], ["options123"]),
    "floor.metric": ("partial", ["OBL-R121-2b"], ["floor_parent","options123","share","base"]),
    "floor.transfer": ("partial", ["OBL-R121-2b"], ["floor_parent","options123","share","base"]),
    "lakes.named": ("text_present_spatial_gap", ["OBL-R123-2"], ["options123","floor_parent","later_water","specific"]),
    "lakes.ring": ("general_scope_underindexed", ["OBL-R123-2","OBL-R121-2b"], ["options123","later_water","specific"]),
    "farhold.exemption": ("text_present_spatial_gap", ["OBL-R123-3","OBL-R45-5"], ["options123","alt_exempt"]),
    "work.B": ("execution_history", [], ["base"]),
    "work.C": ("execution_history", ["OBL-R121-4","OBL-R117-9"], ["base"]),
    "work.split": ("execution_history", [], ["base"]),
    "interior.old_mask": ("historical_measurements", [], ["share"]),
    "interior.topology": ("superseded_proposal", [], ["share","alt_exempt"]),
    "work.simple": ("execution_history", [], ["base"]),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    source_inventory = json.loads(CLAUSES.read_bytes())
    registry = {r["obligation_id"]: r for r in json.loads(at_base(REGISTRY))["obligations"]}
    added_later = {"OBL-R108-1","OBL-R108-2","OBL-R123-1","OBL-R124-1"}
    if added_later.intersection(registry) or registry["OBL-R108-4"]["sheets"] != ["unassigned"]:
        raise ValueError("Registry does not match the pre-remediation snapshot")
    reviewed, visited = [], set()
    for raw, mapping in zip(source_inventory["files"], [R108, R123], strict=True):
        path = ROOT / raw["path"]
        source_bytes = at_base(raw["path"])
        doc = index(path, source_bytes)
        if doc["sha256"] != raw["sha256"] or set(mapping) != {c["id"] for c in raw["clauses"]}:
            raise ValueError("Source identity or clause denominator changed: " + doc["path"])
        lines = source_bytes.decode("utf-8-sig").splitlines()
        coverage = set()
        for section in doc["sections"]:
            clauses = [c.copy() for c in raw["clauses"] if section["start"] <= c["start"] <= section["end"]]
            for c in clauses:
                status, matches, precedence = mapping[c["id"]]
                if not section["start"] <= c["start"] <= c["end"] <= section["end"]:
                    raise ValueError("Clause crosses its recorded section: " + c["id"])
                coverage.update(range(c["start"], c["end"]+1))
                c["mapping"] = dict(result=status, row_ids=matches, evidence_refs=precedence)
                for k in precedence:
                    if k not in P:
                        raise ValueError(k)
                visited.update(matches)
            section.update(review="reviewed", clauses=clauses)
            section.pop("registry_mapping")
            quote_line = ({7: 8, 22: 23, 34: 35, 42: 43}.get(section["start"])
                          if mapping is R108 else 3)
            if quote_line:
                text = lines[quote_line-1]
                match = re.search(r'\*"([^"]+)"\*', text)
                if not match:
                    raise ValueError("Missing recorded author reply")
                section["author_reply"] = dict(line=quote_line, text=match.group(1))
        remaining_lines = [i for i, line in enumerate(lines, 1) if line.strip() and i not in coverage]
        if remaining_lines:
            raise ValueError(f"Unclassified nonblank source lines {remaining_lines}")
        reviewed.append(doc)
    source_files = baseline_sources()
    primary = {f["path"] for f in reviewed}
    other = [p for p in source_files if p not in primary]
    evidence = {}
    for key, (name, start, end, note) in P.items():
        raw = at_base(name)
        if not 1 <= start <= end <= len(raw.decode("utf-8-sig").splitlines()):
            raise ValueError(key)
        evidence[key] = dict(path=name, sha256=hashlib.sha256(raw).hexdigest(), start=start, end=end, reading=note)
    gaz = at_base("AUTHOR_GAZETTEER_TABLES.md").decode("utf-8-sig")
    members = {sheet: set(re.findall(r"^\| ("+sheet+r"-ISL-\d+) \|[^\n]*?\| Eversummer Islands \|", gaz, re.M))
               for sheet in ("ARISCA_ULTHWAIN","LP")}
    if [len(members[sheet]) for sheet in ("ARISCA_ULTHWAIN","LP")] != [44,40]:
        raise ValueError("Eversummer membership readback changed")
    doc = dict(method=source_inventory["method"], registry_commit=BASE,
               registry_git_blob=git("rev-parse", BASE + ":" + REGISTRY).decode().strip(),
               registry_sha256=hashlib.sha256(at_base(REGISTRY)).hexdigest(),
               source_only_inventory_sha256=hashlib.sha256(CLAUSES.read_bytes()).hexdigest(), reviewed=reviewed,
               referenced_rows={i: dict(standing=registry[i]["status"], sheets=registry[i]["sheets"],
                                        locator_present=bool(registry[i]["locator"])) for i in sorted(visited)},
               authority_and_precedence=evidence,
               later_source_findings=[
                   dict(clauses=["R123 interior.topology"], relation="explicitly_superseded", refs=["share"]),
                   dict(clauses=["R123 floor.metric", "R123 floor.transfer"],
                        relation="later_rule_governs_eligibility_not_crest_statistic", refs=["share","alt_exempt"]),
                   dict(clauses=["R123 lakes.named","R123 lakes.ring"],
                        relation="specific_lake_controls_require_individual_comparison", refs=["later_water","specific","base"]),
                   dict(clauses=["R108 cliff.cap","R108 cliff.rollout","R108 islands.refit","R123 work.B","R123 work.C"],
                        relation="historical_build_method_replaced_authored_controls_retained", refs=["new_shores","base"]),
                   dict(clauses=["R108 land.total","R108 land.farhold"],
                        relation="later_sources_reuse_area_and_qualify_continent_rows", refs=["area_use","later_split"]),
                   dict(clauses=["R108 islands.karas"], relation="separate_later_coastline_correction", refs=["later_larens"])
               ], primary_file_count=len(source_files),
               unreviewed_in_this_pilot=dict(file_count=len(other), clauses=None, registry_mapping=None, paths=other))
    path = REVIEW / "SOURCE_FIRST_BATCH.json"
    output = (json.dumps(doc, ensure_ascii=False, indent=2)+"\n").encode("utf8")
    if args.check:
        if path.read_bytes() != output:
            raise ValueError("Saved source review differs from reproduction")
    else:
        path.write_bytes(output)
    counts = Counter(c["mapping"]["result"] for d in reviewed for s in d["sections"] for c in s["clauses"])
    print(f"{len(reviewed)}/{len(source_files)} documents reviewed, {sum(counts.values())} clause groups, {len(other)} unreviewed.")


if __name__ == "__main__":
    main()
