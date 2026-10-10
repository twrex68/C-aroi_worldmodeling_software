"""Produce a transparent section/finding index of every audit/handoff text.

This does not replace the original documents. Full text and paragraph aliases
are in the corpus index; excerpts retain source line numbers. No semantic
summary is inferred by this tool.
"""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "ChatGPT/model_update_review_20261009/evidence"
docs = json.loads((OUT / "document_manifest.json").read_text(encoding="utf-8"))
seen = set()
packs, pack, size = [], [], 0
register = []
for doc in docs:
    rel = doc["path"]
    if not re.search(r"audit|handoff|hand.?over", Path(rel).name, re.I):
        continue
    register.append({k: doc[k] for k in ("path", "sha256", "bytes", "lines")})
    text = (ROOT / rel).read_text(encoding="utf-8-sig")
    excerpts = []
    for i, line in enumerate(text.splitlines(), 1):
        match = (i <= 15 or line.startswith("#") or re.search(
            r"\b(P[0123]|F\d\d|D\d\d|G\d\d|TH-\d+|ECO-\d+|A\d+)\b|\b(error|defect|bug|fail|wrong|missing|limitation|debt|weakness|risk|TODO|unresolved|lesson|superseded|NEXT|pending|refus|not implemented)", line, re.I))
        if not match or not line.strip():
            continue
        normalized = line.strip()
        if normalized in seen:
            continue
        seen.add(normalized)
        excerpts.append(f"L{i}: {line}")
    header = f"\nDOCUMENT {rel}\n"
    pack.append(header)
    size += len(header)
    for excerpt in excerpts:
        entry = excerpt + "\n"
        if size + len(entry) > 24000 and pack:
            packs.append(pack)
            pack, size = [header], len(header)
        pack.append(entry)
        size += len(entry)
if pack:
    packs.append(pack)
for i, entries in enumerate(packs, 1):
    (OUT / f"finding_index_{i:02}.txt").write_text("".join(entries), encoding="utf-8")
(OUT / "audit_handoff_register.json").write_text(json.dumps(register, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"audit_handoff_paths": len(register), "unique_hashes": len({r["sha256"] for r in register}), "finding_packs": len(packs), "excerpt_characters": sum(sum(map(len,p)) for p in packs)}))
