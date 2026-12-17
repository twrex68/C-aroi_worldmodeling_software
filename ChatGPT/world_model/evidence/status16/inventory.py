"""Regenerate the 16 December evidence and reading indexes from project records."""
from pathlib import Path
import ast, csv, hashlib, json
home = Path(__file__).resolve().parent
e = home.parent
def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))
def write(name,lines):
    (home/name).write_text('\n'.join(lines)+'\n',encoding='utf-8')
def verdict(c,key,field):
    return (c.get(key) or {}).get(field,'')
def safe(s):
    return str(s).replace('|','/').replace('\n',' ').strip()
k=read(e.parent/'loop/CANDIDATES.json')
cs=k['candidates'][:69]
assert [c['id'] for c in cs]==[f'C-{i:03}' for i in range(1,70)]
lines=['# Terrain evidence index','', 'Snapshot through C-069 and land112. Blank cells mean no corresponding verdict in the ledger. Author marks apply to the recorded scope. Use [the ledger](../../loop/CANDIDATES.json) for actual wording. A failed close can retain valuable measurements.','', '## Candidate history','', '|ID|Lane|Close|Visual|Goal|Author|Question investigated|','|---|---|---|---|---|---|---|']
for c in cs:
    lines.append('|'+ '|'.join(map(safe,[c['id'],c['lane'],c['state'],verdict(c,'visual','verdict'),verdict(c,'goal','disposition'),verdict(c,'author','verdict'),c['defect']]))+'|')
lines+=['','## Regional diagnostics after C-069','', 'Entries follow investigation order. Multiple jobs may represent retries, readbacks or packaging. A zero exit is a process outcome. See individual reports for scientific failures. Source identity compares saved worker snapshots with the hash registered for that job.','', '|Round|Jobs|Nonzero exits|Seconds|Saved sources matched|Report|','|---|---:|---:|---:|---:|---|']
total=matched=0
warnings=[]
for name in 'origin73 flow74 profile75 source76 heads77 axis78 shore79 spill80 relief81 net82 water83 falls84 split85 erode86 valley87 rotate88 network90 spills91 extent92 crest93 shared94 overlap95 reaches96 basin97 divide98 relief99 saddle100 basins101 audit102 boundary103 domain104 shift105 join106 open107 north108 test109 nest110 slope111 land112'.split():
    d=e/name
    ctl=read(d/'CONTROL.json')['jobs']
    with (d/'jobs.csv').open(encoding='utf-8-sig') as fp: jobs=list(csv.DictReader(fp))
    ok=0
    assert len(jobs)==len(ctl),name
    for j in ctl:
        path=d/(j['id']+'_source.py')
        if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest().lower()==j['sha256'].lower():
            ok+=1
            try:ast.parse(path.read_text(encoding='utf-8-sig'))
            except SyntaxError as exc:warnings.append(f'{name} {j["id"]} retained syntax failure on line {exc.lineno}')
        else:warnings.append(f'{name} {j["id"]} missing snapshot or hash difference')
    total+=len(ctl);matched+=ok
    f=next(file for file in ('REPORT.md','REPORT.txt','REVIEW.md') if (d/file).exists())
    nonzero=sum(int(r['exit'])!=0 for r in jobs)
    seconds=sum(float(r['seconds']) for r in jobs)
    lines.append(f'|[{name}](../{name}/jobs.csv)|{len(jobs)}|{nonzero}|{seconds:.2f}|{ok}|[Read](../{name}/{f})|')
lines+=['',f'{matched} of {total} worker snapshot hashes matched. This checks file identity and syntax, not whether a job met its terrain goal.','']+warnings
write('INDEX.md',lines)
print(total,matched,warnings[:12])
lib=read(e/'reset15/library.json')
refs=['# Terrain reading register','', 'Use the original [library](../reset15/library.json) for exact query and rights records. The [December review](../reset15/review.txt) explains the evidence grades. Titles and pointers here reproduce the project’s recorded reading notes. They do not imply full-text inspection or new licensing.','', '## Later regional checks','']
refs.extend([s.replace('Keep P2 closed and preserve the two western paths.','Preserve both western paths. P2 closure was later withdrawn.') for s in (e/'audit102/RESEARCH.md').read_text(encoding='utf-8-sig').splitlines() if s.startswith('|')])
refs+=['','Génevaux overlaps S01. Recheck [the regional audit](../audit102/REVIEW.md) and [current P2 ruling](../../obligations/records/lp_p2_20261216/RULING.txt) before using historic assumptions.','', '## Individual pointers','']
for row in lib['Sources'][1:]:
    id,by,title,doi,grade,locator,use,limit,url,q,rights=row
    link=f'[{title}]({url})' if url.startswith('http') else title
    refs.extend([f'### {id}   {by}', '',link+'  ',f'{doi}   /   {grade}   /   {q}', '',locator,'',use,'',limit,'',rights,''])
for key in ['Vocabulary','Reuse','Decisions','Searches']:
    header,*rows=lib[key]
    refs+=['## '+key,'','|'+'|'.join(header)+'|','|'+'---|'*len(header)]
    refs+=['|'+'|'.join(map(safe,row))+'|' for row in rows]
    refs+=['']
write('RESEARCH.md',refs)
