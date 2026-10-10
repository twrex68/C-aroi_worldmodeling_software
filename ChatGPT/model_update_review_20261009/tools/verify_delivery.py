"""Check saved review links, evidence hashes, and the complete audit register."""
from pathlib import Path
import ast
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "ChatGPT/model_update_review_20261009"
docs = [OUT / n for n in ("REVIEW_AND_PLAN.md", "TEST_MATRIX.md", "REUSE_AND_SOURCES.md", "AUDIT_CROSSWALK.md", "PRIORITIES.md")]
errors = []
links = 0
word_counts = {}
for doc in docs:
    text = doc.read_text(encoding="utf-8")
    word_counts[doc.name] = len(text.split())
    for target in re.findall(r"\]\(<([^>]+)>\)", text):
        if not target.startswith("C:/"):
            continue
        links += 1
        match = re.match(r"^(.*?)(?::(\d+))?$", target)
        path, line = Path(match[1]), match[2]
        if not path.is_file():
            errors.append(f"Missing link: {doc.name}: {target}")
        elif line and int(line) > len(path.read_text(encoding="utf-8-sig").splitlines()):
            errors.append(f"Bad line: {doc.name}: {target}")

register = json.loads((OUT/"evidence/audit_handoff_register.json").read_text(encoding="utf-8"))
crosswalk = (OUT/"AUDIT_CROSSWALK.md").read_text(encoding="utf-8")
for row in register:
    assert row["path"] in crosswalk, row["path"]
    actual = hashlib.sha256((ROOT/row["path"]).read_bytes()).hexdigest()
    if actual != row["sha256"]:
        errors.append(f"Audit changed: {row['path']}")
facts = json.loads((OUT/"evidence/checked_facts.json").read_text(encoding="utf-8"))
for name, row in facts["source_hashes"].items():
    actual = hashlib.sha256((ROOT/row["path"]).read_bytes()).hexdigest()
    if actual != row["sha256"]:
        errors.append(f"Source changed: {name}")
for p in (OUT/"tools").glob("*.py"):
    ast.parse(p.read_text(encoding="utf-8"), filename=str(p))

result = dict(passed=not errors, errors=errors, local_links_checked=links,
              audit_handoff_paths=len(register), unique_audit_handoff_hashes=len({r['sha256'] for r in register}),
              current_sources_rehashed=len(facts['source_hashes']), word_counts=word_counts,
              scope="documentation, preserved-source identity and coverage checks; not model acceptance")
(OUT/"evidence/delivery_validation.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
print(json.dumps(result))
if errors:
    raise SystemExit(1)
