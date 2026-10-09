#!/usr/bin/env python3
"""
c1_generation_registry_v1.py -- the whole-project GENERATION REGISTRY (R73-1, 2026-09-23).

The author: "make sure all data we produce for this project is saved and tracked by generation
and what drove its creation in the meta data."

What it does (read-only on every existing file; it writes only under modeling/registry/):

 1. FILE INVENTORY: every file in the project, sha256 + bytes + mtime, classed by root
    (produced / source-art & reference / codex-side / legacy / docs). Hashes are cached in
    registry/hash_cache.json keyed on (size, mtime); the verified archive manifests and the S10
    preservation manifest seed the cache when size and mtime agree.
 2. CODE STORE: a content-addressed copy of every code file (.py .sh .ps1 .bat) into
    registry/code_store/<sha[:2]>/<sha>.<ext>, and a code index path -> sha256. Any script
    version a generation names can therefore be recovered even if the working file changes.
 3. GENERATIONS: each directory under intermediates/rf1 (and rf2_baseline, _pre-rerun), each
    loose file-generation in rf1 (grouped with its .integrity/_meta sidecars), each release and
    replay, each render/climate product. For each one it records what drove its creation:
      - producer: DECLARED (from the generation's own JSON: 'producer'), from a tracked run's
        PROVENANCE.json, from the replay state, or INFERRED (scripts that name the generation and
        write files); the producer's current sha256 and its code-store copy;
      - authority: DECLARED ('authority' keys) or INFERRED (rulings / derivations / records that
        name the generation);
      - inputs, seeds, constants/parameters, date, tag: harvested from its JSON, unchanged;
      - status: production (current climate freeze v16 / latest detail freeze) / frozen
        (historical freezes) / experiment / replay / archived (verified copy on F:) / superseded
        / checkpoint / working;
      - rerunnable: producer present, declared inputs still present, seeding safe;
      - grade A..D for how completely its provenance is recorded.
 4. GAPS: every generation below grade A with what is missing, every stochastic producer that
    does not use the stable seed library, every declared input that no longer exists.

Historical generation directories are NOT modified: backfilled provenance lives here, in the
registry, marked DECLARED vs INFERRED with its evidence.

Run:  python c1_generation_registry_v1.py            (next free version for today)
"""
import argparse
import json
import os
import re
import sys
import time
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

import cearoi_provenance_v1 as PV

PROJECT, MOD, REG = PV.PROJECT, PV.MOD, PV.REGISTRY
RF = MOD / "intermediates/rf1"
CACHE_P = REG / "hash_cache.json"
CODE_EXT = {".py", ".sh", ".ps1", ".bat"}
SKIP_DIRS = {REG.resolve(), (MOD / "scripts/__pycache__").resolve()}

ROOT_CLASS = [  # first match wins; paths relative to PROJECT
    ("v3_new_world/modeling/intermediates", "produced:data"),
    ("v3_new_world/modeling/render", "produced:render"),
    ("v3_new_world/modeling/climate", "produced:climate"),
    ("v3_new_world/modeling/releases", "produced:release"),
    ("v3_new_world/modeling/logs", "produced:log"),
    ("v3_new_world/modeling/derivations", "produced:derivation"),
    ("v3_new_world/modeling/archive_plans", "produced:archive-plan"),
    ("v3_new_world/modeling/scripts", "code"),
    ("v3_new_world/layers", "produced:layer"),
    ("v3_new_world", "produced:other"),
    ("Claude outputs", "produced:claude-outputs"),
    ("working", "produced:working"),
    ("Review", "source:author-art-and-review"),
    ("reference", "source:reference"),
    ("references", "source:reference"),
    ("maps", "source:maps"),
    ("canon_final", "canon"),
    ("guidelines", "docs"),
    ("layers", "docs:layers"),
    ("prompts", "docs:prompts"),
    ("ChatGPT", "codex-side (read-only here)"),
    ("modeling", "legacy:modeling"),
    ("_archive-legacy", "legacy:archive"),
    ("backups", "backup"),
]


def rootclass(relpath):
    for pre, c in ROOT_CLASS:
        if relpath == pre or relpath.startswith(pre + "/"):
            return c
    return "docs:root" if "/" not in relpath else "other"


# ------------------------------------------------------------ hashing ----
def load_cache():
    c = {}
    if CACHE_P.exists():
        c = json.loads(CACHE_P.read_text(encoding="utf-8"))
    seeds = [MOD / "archive_plans/A1_heights_r7_20260918_manifest.json",
             MOD / "archive_plans/A2_b1_terrain_build_manifest.json",
             MOD / "logs/S10_PRESERVATION_MANIFEST_2026-09-22.json"]
    n = 0
    for s in seeds:
        if not s.exists():
            continue
        d = json.loads(s.read_text(encoding="utf-8"))
        for m in d.get("members") or d.get("entries") or []:
            if m.get("path") and m.get("sha256") and m["path"] not in c:
                c[m["path"]] = dict(bytes=m["bytes"], mtime_s=m.get("mtime"), sha256=m["sha256"], src=s.name)
                n += 1
    print(f"hash cache: {len(c)} entries ({n} seeded from verified manifests)")
    return c


def mtime_s(p):
    return datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds")


def hash_all(cache):
    inv, t0, done, hashed_bytes = [], time.time(), 0, 0
    for root, dirs, files in os.walk(PROJECT):
        rp = Path(root)
        dirs[:] = [d for d in dirs if (rp / d).resolve() not in SKIP_DIRS]
        for fn in files:
            p = rp / fn
            r = PV.rel(p)
            try:
                st = p.stat()
            except OSError:
                continue
            ms = mtime_s(p)
            c = cache.get(r)
            if c and c["bytes"] == st.st_size and c.get("mtime_s") == ms:
                h = c["sha256"]
            else:
                h = PV.sha256(p)
                hashed_bytes += st.st_size
                cache[r] = dict(bytes=st.st_size, mtime_s=ms, sha256=h, src="hashed")
            inv.append(dict(path=r, bytes=st.st_size, mtime=ms, sha256=h, cls=rootclass(r)))
            done += 1
            if done % 2000 == 0:
                CACHE_P.write_text(json.dumps(cache), encoding="utf-8")
                print(f"  {done} files, {hashed_bytes/2**30:.1f} GiB newly hashed, {time.time()-t0:.0f} s", flush=True)
    live = {e["path"] for e in inv}
    for k in [k for k in cache if k not in live]:
        cache.pop(k)                               # cache mirrors the live tree only
    CACHE_P.write_text(json.dumps(cache), encoding="utf-8")
    print(f"inventory: {len(inv)} files, {sum(e['bytes'] for e in inv)/2**30:.2f} GiB; "
          f"newly hashed {hashed_bytes/2**30:.2f} GiB in {time.time()-t0:.0f} s")
    return inv


# --------------------------------------------------------- code store ----
def build_code_store(inv):
    idx = {}
    for e in inv:
        if Path(e["path"]).suffix.lower() in CODE_EXT:
            p = PROJECT / e["path"]
            dst = PV.CODE_STORE / e["sha256"][:2] / f"{e['sha256']}{p.suffix}"
            if not dst.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(p.read_bytes())
            idx[e["path"]] = dict(sha256=e["sha256"], bytes=e["bytes"], mtime=e["mtime"],
                                  stored=PV.rel(dst))
    print(f"code store: {len(idx)} code files indexed")
    return idx


# ------------------------------------------------------ doc/script text ----
def text_index(inv, pred):
    out = {}
    for e in inv:
        if pred(e) and e["bytes"] < 3_000_000:
            try:
                out[e["path"]] = (PROJECT / e["path"]).read_text(encoding="utf-8", errors="replace")
            except OSError:
                pass
    return out


WRITE_HINT = re.compile(r"savez|np\.save\(|write_text|to_json|json\.dump|\.save\(|mkdir|imwrite|to_csv")
RNG_RAW = re.compile(r"default_rng\(|np\.random\.(seed|rand|normal|uniform|randint|RandomState|choice|shuffle)|^import random", re.M)
PY_NAME = re.compile(r"([A-Za-z0-9_\-]+\.(?:py|sh))")


def infer_producers(name, scripts):
    pats = [name]
    s = re.sub(r"(\.integrity)?\.json$|\.(npz|npy|png|jpg|json|csv|md)$", "", name)
    if s != name:
        pats.append(s)
    s2 = re.sub(r"_v\d+[a-z]?$", "", s)
    if s2 != s:
        pats.append(s2 + "_v")
    s3 = re.sub(r"_\d{8}(_v\d+)?$", "", s)
    if s3 != s and len(s3) >= 6:
        pats.append(s3 + "_20")
    skip = re.compile(r"registry|manifest|archive|preservation|freeze|audit|_bak_|loader|replay|test_|provenance|tracked_run")
    for pat in pats:
        hits = [p for p, t in scripts.items() if pat in t and WRITE_HINT.search(t)
                and not skip.search(Path(p).name)]
        if hits:
            return pat, sorted(hits, key=lambda p: (-scripts[p].count(pat), p))[:5]
    return None, []


def script_path_for(declared, code_idx):
    if not declared:
        return None
    m = PY_NAME.findall(str(declared))
    for nm in m:
        cands = [p for p in code_idx if p.endswith("/" + nm)]
        pref = [p for p in cands if p.startswith("v3_new_world/modeling/scripts/")]
        if pref or cands:
            return (pref or cands)[0]
    return None


# -------------------------------------------------------- generations ----
def json_meta(paths):
    meta = {}
    for p in paths:
        if p.suffix == ".json" and p.stat().st_size < 5_000_000 and not p.name.endswith(".provenance.json"):
            try:
                d = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                continue
            h = PV.harvest(d)
            if h:
                meta[p.name] = h
    return meta


def first(meta, key):
    for v in meta.values():
        if isinstance(v, dict):
            for k, x in v.items():
                if str(k).lower() == key:
                    return x
    return None


def collect_generations(inv):
    by_dir = defaultdict(list)
    for e in inv:
        by_dir[str(Path(e["path"]).parent).replace("\\", "/")].append(e)
    gens = []

    def dir_gen(d_rel, kind):
        files = [e for k, v in by_dir.items() if k == d_rel or k.startswith(d_rel + "/") for e in v]
        gens.append(dict(id=Path(d_rel).name, path=d_rel, kind=kind, files=files))

    for base, kind in (("v3_new_world/modeling/intermediates/rf1", "rf1-dir"),
                       ("v3_new_world/modeling/intermediates/rf2_baseline", "rf2-dir"),
                       ("v3_new_world/modeling/intermediates/_pre-rerun", "pre-rerun-dir")):
        bp = PROJECT / base
        if bp.exists():
            for d in sorted(p for p in bp.iterdir() if p.is_dir()):
                dir_gen(PV.rel(d), kind)
    # loose rf1 files: group sidecars with their primary
    loose = [e for e in by_dir.get("v3_new_world/modeling/intermediates/rf1", [])]
    groups = defaultdict(list)
    for e in loose:
        n = Path(e["path"]).name
        key = re.sub(r"\.integrity\.json$|\.provenance\.json$", "", n)
        key = re.sub(r"_meta\.json$", "", key)
        key = re.sub(r"\.(npz|npy|json|png|jpg|csv|md)$", "", key)
        groups[key].append(e)
    for key, fs in sorted(groups.items()):
        gens.append(dict(id=key, path="v3_new_world/modeling/intermediates/rf1/" + key + ".*",
                         kind="rf1-loose", files=fs))
    for base, kind in (("v3_new_world/modeling/releases", "release"),):
        bp = PROJECT / base
        for d in sorted(p for p in bp.iterdir() if p.is_dir()):
            dir_gen(PV.rel(d), kind)
            for q in sorted(x for x in d.iterdir() if x.is_dir()):
                dir_gen(PV.rel(q), kind + "-sub")
    for base, kind in (("v3_new_world/modeling/render", "render"), ("v3_new_world/modeling/climate", "climate"),
                       ("v3_new_world/layers", "layer")):
        for e in inv:
            if e["path"].startswith(base + "/"):
                gens.append(dict(id=Path(e["path"]).name, path=e["path"], kind=kind, files=[e]))
    return gens


def freeze_membership():
    fz = {}
    for p in sorted(RF.glob("*freeze*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        paths = set()

        def walk(o):
            if isinstance(o, dict):
                for v in o.values():
                    walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)
            elif isinstance(o, str) and o.startswith("v3_new_world/"):
                paths.add(o)
        walk(d)
        fz[p.name] = paths
    climate = sorted(n for n in fz if n.startswith("climate_stage_freeze_") and "_exp_" not in n)
    detail = sorted(n for n in fz if n.startswith("detail_stage_freeze_"))
    cur_climate = "climate_stage_freeze_20260922_v16.json" if "climate_stage_freeze_20260922_v16.json" in fz else (climate[-1] if climate else None)
    cur_detail = detail[-1] if detail else None
    return fz, {cur_climate, cur_detail} - {None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default=None)
    a = ap.parse_args()
    REG.mkdir(parents=True, exist_ok=True)
    day = date.today().strftime("%Y%m%d")
    v = a.version or next(f"v{i}" for i in range(1, 999) if not (REG / f"GENERATION_REGISTRY_{day}_v{i}.json").exists())
    OUT = REG / f"GENERATION_REGISTRY_{day}_{v}.json"
    if OUT.exists():
        raise SystemExit(f"REFUSED: {OUT.name} exists")

    cache = load_cache()
    inv = hash_all(cache)
    code_idx = build_code_store(inv)
    scripts = text_index(inv, lambda e: e["cls"] == "code" or (Path(e["path"]).suffix in CODE_EXT
                                                                 and e["cls"].startswith(("legacy", "codex"))))
    docs = text_index(inv, lambda e: e["path"].endswith(".md") and (e["cls"] in ("docs:root", "produced:derivation",
                                                                                  "produced:release", "produced:archive-plan")))
    fz, current = freeze_membership()
    a1a2 = set()
    for m in ("A1_heights_r7_20260918_manifest.json", "A2_b1_terrain_build_manifest.json"):
        p = MOD / "archive_plans" / m
        if p.exists():
            for r in json.loads(p.read_text(encoding="utf-8"))["roots"]:
                a1a2.add(r)
    replay = {}
    st = MOD / "releases/R71/replay_rp1/state.json"
    if st.exists():
        for sid, rec in json.loads(st.read_text(encoding="utf-8"))["stages"].items():
            if rec.get("output"):
                replay[str(Path(rec["output"]).parent).replace("\\", "/")] = dict(
                    stage=sid, command=rec.get("command"), authority="R72-4 (M1 replay)", freeze=rec.get("freeze_used"))
    ledger = defaultdict(list)
    lp = REG / "RUN_LEDGER.jsonl"
    if lp.exists():
        for line in lp.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                for n in r.get("new", []):
                    ledger[n].append(r)

    gens = collect_generations(inv)
    print(f"generations: {len(gens)}")
    out = []
    for g in gens:
        paths = [PROJECT / e["path"] for e in g["files"]]
        meta = json_meta(paths)
        prov_files = [p for p in paths if p.name == "PROVENANCE.json" or p.name.endswith(".provenance.json")]
        prov = json.loads(prov_files[0].read_text(encoding="utf-8")) if prov_files else None
        base_path = g["path"][:-2] if g["path"].endswith(".*") else g["path"]
        # producer
        dec = first(meta, "producer")
        src = "declared" if dec else None
        if prov:
            dec, src = prov["code"]["producer"]["path"], "tracked-run PROVENANCE.json"
        elif g["path"] in replay:
            dec, src = " ".join(replay[g["path"]]["command"][:1]), "replay state (R72-4)"
        sp = script_path_for(dec, code_idx) if dec else None
        pat, cands = (None, [])
        if not sp:
            pat, cands = infer_producers(g["id"], scripts)
        producer = dict(declared=dec, source=src, script=sp,
                        script_sha256=code_idx.get(sp, {}).get("sha256") if sp else None,
                        code_store=code_idx.get(sp, {}).get("stored") if sp else None,
                        inferred_candidates=cands, inferred_by_pattern=pat)
        # authority
        auth = prov["why"]["authority"] if prov else (replay.get(g["path"], {}).get("authority") or first(meta, "authority"))
        name_keys = {g["id"], Path(base_path).name}
        mentions = sorted(p for p, t in docs.items() if any(k in t for k in name_keys if len(k) >= 6))
        rulings = [p for p in mentions if "AUTHOR_RULINGS" in p]
        authority = dict(declared=auth, rulings_naming_it=rulings[:10],
                         other_docs_naming_it=[p for p in mentions if p not in rulings][:10])
        # status
        if g["kind"] == "rf1-loose":
            members = {e["path"] for e in g["files"]}
            hit = lambda x: x in members
        else:
            hit = lambda x: x == base_path or x.startswith(base_path + "/")
        fz_hits = sorted(nm for nm, ps in fz.items() if any(hit(x) for x in ps))
        n = g["id"]
        if n.startswith("_ckpt_"):
            status = "checkpoint (solver scratch)"
        elif g["path"] in a1a2:
            status = "archived: verified copy on F:\\Cearoi_cold_archive\\S10_R72 (R72-3); working copy kept"
        elif set(fz_hits) & current:
            status = "PRODUCTION (in the current freeze: " + ", ".join(sorted(set(fz_hits) & current)) + ")"
        elif "_rp1" in n or g["path"] in replay or "replay_rp1" in g["path"]:
            status = "replay evidence (R72-4, byte-identical to adopted)"
        elif any(x in n.lower() for x in ("_superseded", "pre-rerun", "_to_delete")) or g["kind"] == "pre-rerun-dir" \
                or any("SUPERSEDED" in (PROJECT / e["path"]).name.upper() for e in g["files"]):
            status = "superseded (kept)"
        elif "_exp_" in n or all("_exp_" in h for h in fz_hits) and fz_hits:
            status = "experiment"
        elif fz_hits:
            status = "frozen input of historical freeze(s)"
        else:
            status = "working / historical"
        # inputs, seeds, params
        inputs = prov["inputs"] if prov else (first(meta, "input_graph") or first(meta, "inputs") or first(meta, "provenance")
                                              or first(meta, "baseline") or first(meta, "sources") or first(meta, "source"))
        seeds = prov.get("seeds") if prov else {k: v for m in meta.values() for k, v in PV.seeds_of(m).items()}
        params = prov.get("parameters") if prov else (first(meta, "constants") or first(meta, "parameters") or first(meta, "params"))
        missing_inputs = []
        blob = json.dumps(inputs, default=str) if inputs else ""
        for x in set(re.findall(r"v3_new_world/[^\"'\s,]+", blob)):
            if not (PROJECT / x).exists():
                missing_inputs.append(x)
        # rerunnable
        ptxt = scripts.get(sp, "") if sp else ""
        stochastic = bool(RNG_RAW.search(ptxt)) if ptxt else None
        stable = ("cearoi_seeds" in ptxt) if ptxt else None
        rerun = dict(producer_present=bool(sp and (PROJECT / sp).exists()),
                     inputs_present=not missing_inputs,
                     stochastic_raw_rng=stochastic, uses_stable_seed_lib=stable,
                     seeding_ok=None if stochastic is None else (not stochastic or stable or bool(seeds)))
        has_prod = bool(sp)
        has_auth = bool(auth) or bool(rulings)
        has_inputs = bool(inputs)
        grade = "A" if (has_prod and has_auth and has_inputs and src in ("declared", "tracked-run PROVENANCE.json", "replay state (R72-4)")) \
            else "B" if (has_prod and has_auth) \
            else "C" if (has_prod or cands or has_auth) else "D"
        if status.startswith("checkpoint"):
            grade = "-"
        out.append(dict(id=g["id"], path=g["path"], kind=g["kind"], status=status, grade=grade,
                        date=first(meta, "date"), tag=first(meta, "tag"),
                        producer=producer, authority=authority, inputs=inputs, missing_inputs=missing_inputs,
                        seeds=seeds or None, parameters=params, freezes=fz_hits, rerunnable=rerun,
                        tracked_runs=[r["run_id"] for r in ledger.get(g["path"], [])],
                        metadata_files=sorted(meta.keys()), provenance_file=PV.rel(prov_files[0]) if prov_files else None,
                        files=len(g["files"]), bytes=sum(e["bytes"] for e in g["files"]),
                        file_hashes=[dict(path=e["path"], sha256=e["sha256"], bytes=e["bytes"]) for e in g["files"]]))

    # ------------------------------------------------------------ write ----
    cls = Counter(e["cls"] for e in inv)
    cls_b = defaultdict(int)
    for e in inv:
        cls_b[e["cls"]] += e["bytes"]
    reg = dict(schema="cearoi-generation-registry-v1", producer="c1_generation_registry_v1.py",
               producer_sha256=PV.sha256(Path(__file__)), created=datetime.now().isoformat(timespec="seconds"),
               authority="R73-1 (author: save and track everything by generation, with what drove it)",
               project=str(PROJECT), current_freezes=sorted(current),
               totals=dict(files=len(inv), bytes=sum(e["bytes"] for e in inv), generations=len(out),
                           by_class={k: dict(files=cls[k], bytes=cls_b[k]) for k in sorted(cls)}),
               environment=PV.environment(), generations=out)
    OUT.write_text(json.dumps(reg, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    (REG / f"FILE_INVENTORY_{day}_{v}.json").write_text(json.dumps(dict(
        schema="cearoi-file-inventory-v1", created=reg["created"], files=inv), ensure_ascii=False), encoding="utf-8")
    (REG / f"CODE_INDEX_{day}_{v}.json").write_text(json.dumps(dict(
        schema="cearoi-code-index-v1", created=reg["created"], code_store=PV.rel(PV.CODE_STORE), files=code_idx),
        indent=1, ensure_ascii=False), encoding="utf-8")

    # markdown summary + gaps
    gc = Counter(o["grade"] for o in out)
    sc = Counter(o["status"].split(" (")[0].split(":")[0] for o in out)
    L = [f"# Generation registry {day} {v}", "",
         f"Created {reg['created']} by `c1_generation_registry_v1.py` (R73-1). Full data: `{OUT.name}`; every file's "
         f"hash: `FILE_INVENTORY_{day}_{v}.json`; every code version: `CODE_INDEX_{day}_{v}.json` + `code_store/`.", "",
         f"**{len(inv):,} files, {reg['totals']['bytes']/2**30:.2f} GiB; {len(out)} generations.** "
         f"Current freezes: {', '.join('`'+c+'`' for c in sorted(current))}.", "",
         "| provenance grade | generations |", "|---|---:|"]
    for k in ("A", "B", "C", "D", "-"):
        L.append(f"| {k} | {gc.get(k, 0)} |")
    L += ["", "A = producer + authority + inputs DECLARED in the generation's own metadata; B = producer and authority "
              "known (some inferred); C = only a candidate producer or authority; D = nothing; - = solver checkpoint.", "",
          "| status | generations |", "|---|---:|"]
    for k, n in sc.most_common():
        L.append(f"| {k} | {n} |")
    L += ["", "| class | files | GiB |", "|---|---:|---:|"]
    for k in sorted(cls):
        L.append(f"| {k} | {cls[k]:,} | {cls_b[k]/2**30:.2f} |")
    L += ["", "## Generations", "", "| id | kind | status | grade | producer | authority | files | MiB |", "|---|---|---|---|---|---|---:|---:|"]
    for o in out:
        pr = o["producer"]
        pname = Path(pr["script"]).name if pr["script"] else ("? " + ", ".join(Path(c).name for c in pr["inferred_candidates"][:2]) if pr["inferred_candidates"] else "—")
        au = o["authority"]["declared"] or (", ".join(Path(r).stem.replace("AUTHOR_RULINGS_", "") for r in o["authority"]["rulings_naming_it"][:3]) or "—")
        au = str(au).replace("|", "/").replace("\n", " ")[:70]
        L.append(f"| `{o['id']}` | {o['kind']} | {o['status'][:60]} | {o['grade']} | {pname} | {au} | {o['files']} | {o['bytes']/2**20:.1f} |")
    (REG / f"GENERATION_REGISTRY_{day}_{v}.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    G = [f"# Provenance gaps {day} {v}", "",
         "Generations whose recorded provenance is incomplete. Nothing here is lost data: every file is hashed in the "
         "inventory and every code version is in the code store. What is missing is the RECORD of what drove the "
         "generation. The fixes are: (a) the registry's inferred producer/ruling, to be confirmed; (b) for anything "
         "re-made from now on, `c1_tracked_run_v1.py` writes PROVENANCE.json automatically.", ""]
    for gr in ("D", "C", "B"):
        rows = [o for o in out if o["grade"] == gr]
        G += [f"## Grade {gr} ({len(rows)})", ""]
        for o in rows:
            miss = []
            if not o["producer"]["script"]:
                miss.append("producer" + (f" (candidates: {', '.join(Path(c).name for c in o['producer']['inferred_candidates'][:3])})" if o["producer"]["inferred_candidates"] else ""))
            if not o["authority"]["declared"]:
                miss.append("declared authority" + (f" (rulings naming it: {', '.join(Path(r).stem.replace('AUTHOR_RULINGS_', '') for r in o['authority']['rulings_naming_it'][:4])})" if o["authority"]["rulings_naming_it"] else ""))
            if not o["inputs"]:
                miss.append("inputs")
            G.append(f"- `{o['id']}` ({o['status'][:40]}): missing " + "; ".join(miss))
        G.append("")
    risky = [o for o in out if o["rerunnable"]["seeding_ok"] is False]
    G += [f"## Stochastic producers without stable seeding ({len(risky)})", ""]
    G += [f"- `{o['id']}` <- `{Path(o['producer']['script']).name}` (raw numpy/random RNG, no cearoi_seeds, no seed recorded)" for o in risky]
    mi = [o for o in out if o["missing_inputs"]]
    G += ["", f"## Declared inputs that no longer exist ({len(mi)})", ""]
    G += [f"- `{o['id']}`: " + ", ".join(f"`{x}`" for x in o["missing_inputs"][:5]) for o in mi]
    (REG / f"GAPS_{day}_{v}.md").write_text("\n".join(G) + "\n", encoding="utf-8")
    print(f"wrote {PV.rel(OUT)} (+ .md, GAPS, FILE_INVENTORY, CODE_INDEX); grades {dict(gc)}")


if __name__ == "__main__":
    main()
