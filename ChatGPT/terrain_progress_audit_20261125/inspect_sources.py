"""Read versioned S0 objects and retained receipts. Writes no files; stdout is the evidence."""
import hashlib
import json
import random
import re
import subprocess
import sys
from collections import Counter
from functools import cache
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[2]
MAIN = ROOT.parents[2]
END = "ed3d1f5cad0ca35c2b18b30e0b8bc58ad0c134a2"
START = "5e6af48dc"
AUDITED = "40b6bb8ea"
PR = "8b45b69d2"
W = "ChatGPT/world_model/"
REG = W + "obligations/REGISTRY.json"
S = W + "evidence/s025/"
PRIOR = "ChatGPT/terrain_progress_audit_20261124/"
def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, stderr=subprocess.DEVNULL)

@cache
def source(path, rev=END):
    return git("show", rev + ":" + path)

def txt(path):
    return source(path).decode("utf-8-sig")

def obj(path, rev=END):
    return json.loads(source(path, rev))

def sha(b):
    return hashlib.sha256(b).hexdigest()

def index(rev):
    return {r["obligation_id"]: r for r in obj(REG, rev)["obligations"]}

def delta(a, b):
    changed = {i: [k for k in b[i] if a[i].get(k) != b[i][k]] for i in a.keys() & b.keys() if a[i] != b[i]}
    return dict(added=sorted(b.keys()-a.keys()), removed=sorted(a.keys()-b.keys()), changed=changed)

rows = index(END)
live = {i:r for i,r in rows.items() if r["status"] == "CURRENT"}
seed = 20261125
sample = random.Random(seed).sample(sorted(live), 40)
docs = ["README.md","CEAROI_CLAUDE_TO_CODEX_HANDOFF_2026-11-25.md",
        W+"LP_DISTRICT_CARVER_ARCHITECTURE_2026-11-20.md", W+"LP_BUILD_PLAN_UPDATE_2026-11-24.md",
        "consulting - claude/proposed_prompts/CEAROI_CODING_MASTER_PROMPT_2026-11-24.md",
        "CEAROI_CURRENT_STATE_MANIFEST.md", W+"profiles/lp_production_manifest_v6.json",
        W+"obligations/records/out/D09_BLOCKS_r2.json", W+"obligations/records/out/LEDGER.json"]

def check_source(r):
    p = r["source_file"]
    try:
        return txt(p), "commit"
    except subprocess.CalledProcessError:
        main = MAIN / p
        if main.is_file():
            return main.read_text(encoding="utf-8-sig"), "retained main copy"
        return "", "unavailable"

def quote_result(r, body):
    q = r.get("author_verbatim")
    return "absent" if not q else "unavailable" if not body else "exact" if q in body else "layout only" if " ".join(q.split()) in " ".join(body.split()) else "mismatch"

def row_record(i):
    r=rows[i]
    body, origin = check_source(r)
    return dict(id=i, file=r["source_file"], line=r["source_line"], origin=origin, decision=r["decision"],
                values=r["values"], quote=quote_result(r,body), standing=r["status"])

def sample_context(lo,hi):
    for i in sample[lo:hi]:
        r=rows[i]
        body,_=check_source(r)
        n=r["source_line"] or 1
        print(i, "L"+str(n), r["decision"], "|",r["values"],"| quote", quote_result(r,body))
        print("  ", " ".join(body.splitlines()[max(0,n-2):n+14])[:1450])

def receipts():
    start=obj(S+"checkpoint/CHECKPOINT.json")
    inv=obj(S+"checkpoint/RETENTION.json")["files"]
    tracked = set(git("ls-tree", "-r", "--name-only", "-z", END).decode().split("\0"))
    hashes={"match":0,"unavailable":0,"different":0}
    bad=[]
    for e in inv:
        p=ROOT/e["path"]
        body = source(e["path"]) if e["path"] in tracked else p.read_bytes() if p.is_file() else None
        status = "unavailable" if body is None else "match" if sha(body)==e["sha256"] else "different"
        hashes[status]+=1
        if status!="match": bad.append([e["path"],status])
    out=[]
    for i in range(1,4):
        stem=S+f"tests_r{i}"
        result=obj(stem+"_owner.result.json")
        report=obj(stem+"/out/TESTS.json")
        gate=obj(stem+"_owner.obligations.json")
        out.append(dict(id=i,exit=result["exit_code"],active=result["accounting"]["active_processes"],
                        seconds=result["elapsed_seconds"],max_memory=result["accounting"]["reported_peak_job_memory_bytes"],
                        tests=report["tests_run"],failed=len(report["failures"]),errors=len(report["errors"]),
                        skipped=len(report["skipped"]),test_hashes_match=sum(sha(source(W+t["path"]))==t["sha256"] for t in report["test_sources"]),
                        test_hashes=len(report["test_sources"]),registry_match=gate["registry_sha256"]==sha(source(REG)),
                        precheck_match=gate==obj(stem+"_precheck.obligations.json"),warnings=gate["warnings"],allowed=gate["allowed"]))
    ledger=W+"evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json"
    state="v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json"
    inv_growth=sum(x["growth"] for x in inv)
    charge=inv_growth+len(source(S+"checkpoint/RETENTION.json"))+len(source(S+"checkpoint/CHECKPOINT.json"))
    charge+=sum(max(0,len(source(p))-len(source(p,PR))) for p in (ledger,state))
    layout=obj(W+"obligations/records/out/LAYOUT_USE.json")
    plate=MAIN/"ChatGPT/lp_instance_ledger_20261123/out"/layout["file"]
    return dict(owners=out,inventory_entries=len(inv),payload_hashes=hashes,payload_discrepancies=bad,
                inventory_growth=inv_growth,charge_formula=charge,charge_checkpoint=start["new_payload_bytes"],
                remaining=start["remaining_output_bytes"],old_plate_hash=sha(plate.read_bytes()) if plate.exists() else None,
                plate_receipt=layout["sha256"],inventory_sha=sha(source(S+"checkpoint/RETENTION.json")))

def make():
    sheets={}
    for sh in sorted({s for r in live.values() for s in r["sheets"]}):
        li=[r for r in live.values() if sh in r["sheets"]]
        sheets[sh]=dict(current=len(li),carriers=dict(Counter(r["carrier"] for r in li)))
    refs={}
    for p in docs:
        content=txt(p)
        refs[p] = dict(explicit_row_ids=sorted(i for i in live if re.search(re.escape(i)+r"(?![\w-])",content)),
                       registry_pointer=("REGISTRY" in content or "obligations/" in content))
    old=obj(PRIOR+"CARRY_OVER_LP.json")
    uncarried={"NOT_CARRIED","STAGED_CONTROL","DESIGN_PAYLOAD","RULING_ONLY","HYDROLOGY_LAYER"}
    needed={i for i,r in live.items() if "lp" in r["sheets"] and r["carrier"] in uncarried}
    oldtext=json.dumps(old)
    carry_missing=sorted(i for i in needed if '"'+i+'"' not in oldtext)
    result=dict(revision=END,seed=seed,readme_sha256=sha(source("README.md")),registry_sha256=sha(source(REG)),
        current_ids=sorted(live),sample=[row_record(i) for i in sample],sheets=sheets,docs=refs,
        source_check_all=dict(Counter(quote_result(r,check_source(r)[0]) for r in live.values())),
        carry_missing=carry_missing,delta_before_previous_report=delta(index(START),index(AUDITED)),
        delta_after_previous_report=delta(index(AUDITED),rows),receipts=receipts())
    print(json.dumps(result, ensure_ascii=False, indent=1))

if __name__=="__main__":
    if len(sys.argv)==3:
        sample_context(int(sys.argv[1]),int(sys.argv[2]))
    else:
        make()
