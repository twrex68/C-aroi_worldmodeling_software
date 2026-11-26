"""Verify the saved S1 sample, or redraw it from the exact registry reviewed."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
REGISTRY = "ChatGPT/world_model/obligations/REGISTRY.json"
BASE = "f50416349756c17e74cc56140642f144ae29046f"
EXPECTED = "5063f1f01d9c7883a57dd881fa867410bc8121b8fb46f54ef6fb8b1d288b0bac"
SNAPSHOT_SHA256 = "37819f57986ea6b6a91767402bb3812002be0575508019c2566e0a5da90bb521"
SEED = "20261125-s1-interim"
OUT = Path(__file__).resolve().parents[1] / "INTERIM_SAMPLE_60.json"

def digest(data):
    return hashlib.sha256(data).hexdigest()

def git_file(commit, path):
    return subprocess.check_output(["git","show",commit+":"+path],cwd=ROOT)

def check_snapshot():
    raw = OUT.read_bytes()
    if digest(raw) != SNAPSHOT_SHA256:
        raise SystemExit("Saved sample bytes differ from the reviewed snapshot")
    saved = json.loads(raw)
    rows = saved["rows"]
    if (saved["base"], saved["registry_sha256"], saved["seed"]) != (BASE, EXPECTED, SEED):
        raise SystemExit("Snapshot metadata differs")
    if len(rows) != 60 or len({row["id"] for row in rows}) != 60:
        raise SystemExit("Expected 60 unique sampled rows")
    drawn = {"new": 26, "decision, status or source file changed": 4, "other changed fields": 30}
    for group, count in drawn.items():
        ids = [row["id"] for row in rows if row["stratum"] == group]
        if len(ids) != count or ids != sorted(ids, key=lambda k: digest((SEED+"|"+k).encode())):
            raise SystemExit("Unexpected draw count or rank order in "+group)
    sources = {}
    quoted = 0
    for row in rows:
        path = row["source_file"]
        if path not in sources:
            sources[path] = git_file(BASE, path).decode("utf-8-sig").replace("\r\n", "\n")
        quote = row["quote"]
        if quote is None:
            if row["quote_literal"] is not None or row["status"] != "CLOSED_QUESTION":
                raise SystemExit("Unexpected missing quote in "+row["id"])
            continue
        if row["quote_literal"] is not True or quote not in sources[path]:
            raise SystemExit("Cannot confirm literal quote in "+row["id"])
        quoted += 1
    if quoted != 59:
        raise SystemExit("Expected 59 populated quotations")
    print("Verified saved snapshot, 60 unique rows across 3 strata, 59 literal quotations, 1 closed question.")

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--revision", help="Read the reviewed registry from a Git commit")
    ap.add_argument("--write", action="store_true")
    args=ap.parse_args()
    if not args.revision and not args.write:
        check_snapshot()
        return
    raw=git_file(args.revision, REGISTRY) if args.revision else (ROOT/REGISTRY).read_bytes()
    if digest(raw) != EXPECTED:
        raise SystemExit("Wrong registry revision; use --revision naming the reviewed bytes.")
    original={r["obligation_id"]:r for r in json.loads(git_file(BASE,REGISTRY))["obligations"]}
    rows={r["obligation_id"]:r for r in json.loads(raw)["obligations"]}
    groups={"new":[], "decision, status or source file changed":[], "other changed fields":[]}
    for name,row in rows.items():
        if name not in original:
            groups["new"].append(name)
        elif any(row[k] != original[name][k] for k in ("decision","status","source_file")):
            groups["decision, status or source file changed"].append(name)
        elif row != original[name]:
            groups["other changed fields"].append(name)
    selected=[]
    for group,names in groups.items():
        ranked=sorted(names,key=lambda key:digest((SEED+"|"+key).encode()))
        for key in ranked[:60-len(selected)]:
            row=rows[key]
            src=git_file(BASE,row["source_file"]).decode("utf-8-sig").replace("\r\n","\n")
            q=row.get("author_verbatim")
            selected.append(dict(stratum=group,id=key,decision=row["decision"],status=row["status"],
                source_file=row["source_file"],source_line=row["source_line"],values=row["values"],
                quote=q,quote_literal=q in src if q else None))
    result=dict(base=BASE,registry_sha256=EXPECTED,seed=SEED,
        strata_sizes={g:len(ns) for g,ns in groups.items()},rows=selected)
    if len(selected)!=60:
        raise AssertionError("Insufficient changed rows")
    if args.write:
        OUT.write_text(json.dumps(result,ensure_ascii=False,indent=1)+"\n",encoding="utf-8",newline="\n")
    elif json.loads(OUT.read_bytes())!=result:
        raise SystemExit("Saved sample differs")
    print(result["strata_sizes"])
    for n,r in enumerate(selected,1):
        print(n,r["id"],r["source_file"],r["source_line"],r["quote_literal"])

if __name__=="__main__":
    main()
