"""Index review evidence without executing any inherited model.

Audit/handoff text is preserved in a path-and-hash manifest. Exact repeated
paragraphs are shown once in reading packs, with every occurrence recorded.
This is a reading aid, not a semantic summarizer or a claim of review coverage.
"""
from pathlib import Path
import ast
import csv
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "ChatGPT/model_update_review_20261009/evidence"
OUT.mkdir(parents=True, exist_ok=True)
paths = [r["project_relative_path"] for r in csv.DictReader((ROOT / "ChatGPT/project_repository_20261009/.local/asset_inventory.csv").open(encoding="utf-8-sig"))]
corpus = []
blocks = {}
for rel in sorted(paths):
    p = Path(rel)
    if p.suffix.lower() not in {".md", ".txt", ".rst"}:
        continue
    if "project_repository_20261009" in rel or "model_update_review_20261009" in rel:
        continue
    # Root authority/history plus all audit and handoff packages and reviews.
    match = (len(p.parts) == 1 or any(re.search(r"audit|handoff|hand.?over|review", x, re.I) for x in p.parts)
             or rel in {"prompts/CEAROI_MASTER_PROMPT_physical.md", "v3_new_world/CEAROI_V3_CONSTANTS.md", "v3_new_world/PROJECT_AND_GOALS.md"})
    if not match:
        continue
    raw = (ROOT / rel).read_bytes()
    content = raw.decode("utf-8-sig")
    lines = content.splitlines()
    entries = []
    start = 0
    for i in range(len(lines) + 1):
        if i == len(lines) or not lines[i].strip():
            if i > start:
                block = "\n".join(lines[start:i])
                digest = hashlib.sha256(block.encode()).hexdigest()
                blocks.setdefault(digest, {"text": block, "occurrences": []})["occurrences"].append({"path": rel, "line": start + 1})
                entries.append(digest)
            start = i + 1
    corpus.append({"path": rel, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw), "lines": len(lines), "block_ids": entries})

(OUT / "document_manifest.json").write_text(json.dumps(corpus, ensure_ascii=False, indent=2), encoding="utf-8")
(OUT / "document_blocks.json").write_text(json.dumps(blocks, ensure_ascii=False, indent=2), encoding="utf-8")
# A pack is bounded by characters; it never drops or truncates a block.
packs, pack, size = [], [], 0
for key, value in blocks.items():
    first = value["occurrences"][0]
    entry = f"\n[{key[:12]}] {first['path']}:{first['line']} (occurrences {len(value['occurrences'])})\n{value['text']}\n"
    if size + len(entry) > 26000 and pack:
        packs.append(pack)
        pack, size = [], 0
    pack.append((key, entry))
    size += len(entry)
if pack:
    packs.append(pack)
pack_manifest = []
for i, entries in enumerate(packs, 1):
    name = f"reading_pack_{i:03}.txt"
    (OUT / name).write_text("".join(e[1] for e in entries), encoding="utf-8")
    pack_manifest.append({"path": name, "block_ids": [e[0] for e in entries], "review_status": "pending"})
(OUT / "reading_manifest.json").write_text(json.dumps(pack_manifest, indent=2), encoding="utf-8")

source_rows = list(csv.DictReader((ROOT / "ChatGPT/project_repository_20261009/catalog/code_inventory.csv").open(encoding="utf-8-sig")))
hazards = []
structure = []
for row in source_rows:
    rel = row.get("project_relative_path", row.get("path", ""))
    if not rel.endswith(".py") or row["area"] not in {"production_scripts", "production_patchers", "earlier_model_code"}:
        continue
    raw = (ROOT / rel).read_bytes()
    try:
        tree = ast.parse(raw)
    except SyntaxError:
        continue
    functions = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    largest = sorted(({"name": n.name, "line": n.lineno, "lines": n.end_lineno - n.lineno + 1} for n in functions), key=lambda x: x["lines"], reverse=True)
    structure.append({"path": rel, "lines": len(raw.splitlines()), "largest_functions": largest[:5]})
    for i, line in enumerate(raw.decode("utf-8-sig").splitlines(), 1):
        categories = [label for label, pattern in {
            "pickle_or_object_load": r"allow_pickle\s*=\s*True|pickle\.load|joblib\.load",
            "dynamic_execution": r"\beval\(|\bexec\(|shell\s*=\s*True|os\.system\(",
            "archive_extraction": r"\.extractall\(",
            "destructive_operation": r"shutil\.rmtree|\.unlink\(|os\.remove\(|os\.replace\(",
            "tls_bypass": r"verify\s*=\s*False|_create_unverified_context",
            "large_grid_allocation": r"np\.indices\(|meshgrid\(|distance_transform_edt\(|spsolve\(|splu\(",
            "hardcoded_host_path": r"/mnt/|C:\\|Users/Zakalwe"
        }.items() if re.search(pattern, line)]
        if categories:
            hazards.append({"path": rel, "line": i, "categories": categories, "text": line.strip()[:500]})
(OUT / "static_hazard_candidates.json").write_text(json.dumps(hazards, ensure_ascii=False, indent=2), encoding="utf-8")
(OUT / "source_structure.json").write_text(json.dumps(structure, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"documents": len(corpus), "unique_blocks": len(blocks), "unique_characters": sum(len(b["text"]) for b in blocks.values()), "reading_packs": len(packs), "source_files_scanned": len(structure), "hazard_candidates": len(hazards)}))
