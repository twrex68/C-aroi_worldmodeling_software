"""Read-only documentary quote/citation audit. Does not read numerical terrain."""
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

PROJECT = Path("C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding")
WORKTREE = PROJECT / ".claude/worktrees/obligations-registry"
OUT = WORKTREE / "ChatGPT/physical_model/terrain-audit-2026-11-30"
MERGED = PROJECT / "ChatGPT/terrain_progress_audit_20261123/full_history/MERGED.json"

def identity(path):
    raw = path.read_bytes()
    return {"path":str(path), "bytes":len(raw), "sha256":hashlib.sha256(raw).hexdigest()}

def normalize(text):
    return re.sub(r"\s+", " ", re.sub(r"^[ \t]*>[ \t]?", "", text, flags=re.M).replace("*","")).strip()

def main():
    merged = json.loads(MERGED.read_text(encoding="utf-8-sig"))
    rows = merged["rows"]
    with (WORKTREE/"ChatGPT/world_model/obligations/REGISTRY.csv").open(encoding="utf-8-sig", newline="") as stream:
        registry = list(csv.DictReader(stream))
    cache, quote_checks, counts = {}, [], Counter()
    for row in rows:
        relative = row.get("source_file") or ""
        path = Path(relative)
        if not path.is_absolute():
            path = PROJECT / relative
        if not path.exists():
            alternative = WORKTREE / relative
            if alternative.exists():
                path = alternative
        key = str(path)
        if key not in cache:
            try:
                raw = path.read_bytes()
                encoding = "utf-16" if raw.startswith((b"\xff\xfe",b"\xfe\xff")) else "utf-8-sig"
                text = raw.decode(encoding,errors="replace")
                cache[key] = {"identity":identity(path),"text":text}
            except Exception as exc:
                cache[key] = {"identity":{"path":key},"error":str(exc)}
        source = cache[key]
        counts["rows_with_readable_source" if "text" in source else "rows_with_unreadable_source"] += 1
        quote = row.get("author_verbatim")
        if not quote:
            continue
        check = {"id":row["id"],"kind":row.get("kind"),"date":row.get("date"),
                 "source":source["identity"],"source_line_claim":row.get("source_line"),"quote":quote}
        if "text" not in source:
            check.update(status="SOURCE_UNREADABLE",error=source["error"])
        elif not isinstance(quote,str):
            check.update(status="NONSTRING_QUOTE")
        elif quote in source["text"]:
            offset = source["text"].index(quote)
            check.update(status="EXACT_SUBSTRING",actual_first_line=source["text"][:offset].count("\n")+1)
        elif normalize(quote) in normalize(source["text"]):
            check.update(status="MARKUP_WHITESPACE_NORMALIZED_ONLY")
        else:
            check.update(status="NO_LITERAL_MATCH")
        counts[check["status"]] += 1
        quote_checks.append(check)
    merged_ids = {r["id"] for r in rows}
    registry_ids = {r["source_id"] for r in registry}
    counts_by_kind = dict(Counter(r.get("kind") for r in rows))
    missing_exact = [r for r in rows if r["id"] not in registry_ids]
    summary = {"merged_identity":identity(MERGED),"registry_identity":identity(WORKTREE/"ChatGPT/world_model/obligations/REGISTRY.csv"),
               "merged_rows":len(rows),"merged_unique_ids":len(merged_ids),"merged_kind_counts":counts_by_kind,
               "quoted_rows":len(quote_checks),"source_files":len(cache),"counts":dict(counts),
               "registry_rows":len(registry),"registry_unique_source_ids":len(registry_ids),
               "exact_id_overlap":len(merged_ids & registry_ids),
               "merged_missing_exact_source_id_by_kind":dict(Counter(r.get("kind") for r in missing_exact)),
               "registry_source_ids_absent_from_merged":sorted(registry_ids-merged_ids),
               "warning":"Exact ID overlap is not semantic coverage. Registry rows may split/combine/rename decisions. Literal quote matches do not establish present authority or completeness.",
               "sources":[{k:v for k,v in s.items() if k!="text"} for s in cache.values()],
               "quote_checks":quote_checks,
               "nonmatched_rows":[{k:r.get(k) for k in ("id","kind","date","source_file","source_line","decision","superseded_by_stated","open_question")} for r in missing_exact]}
    target=OUT/"CEAROI_PHYS_LOG_notes-decision-check_v1.json"
    target.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:summary[k] for k in ("merged_rows","merged_unique_ids","merged_kind_counts","quoted_rows","source_files","counts","registry_rows","registry_unique_source_ids","exact_id_overlap","merged_missing_exact_source_id_by_kind")}))
    print(target)
if __name__=="__main__":
    main()

