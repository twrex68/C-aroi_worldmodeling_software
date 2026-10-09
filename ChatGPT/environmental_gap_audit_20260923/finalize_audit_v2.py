"""Export the human-reviewed audit tables and validate local links; no model work."""
from pathlib import Path
from datetime import datetime, timezone
import csv, json, re, hashlib, sys

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parent.parent
OUT=HERE/'delivery_v2'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    OUT.mkdir(exist_ok=False)
    report=HERE/'AUDIT.md'
    text=report.read_text(encoding='utf-8')
    special={
      'G01':('verified defect','OA-01','Separate land continentality and ocean calibration masks; demonstrate seasonal land pressure response.'),
      'G02':('verified defect','OA-02','Hemisphere-aware friction; test pressure-driven flow toward low pressure in both hemispheres.'),
      'G03':('verified input mismatch','TH-01','Use authored surface pressure through one planetary interface; bounded PET/runoff comparison.'),
      'G04':('verified equation defect; world impact unmeasured','TH-02','Balance wet and dry depression areas consistently; independently check lake water accounting.'),
      'G05':('verified validation weakness','TH-03','Independently total physical sources, sinks and storage; calculate residual afterward.'),
      'G06':('authorized source not numerically implemented','TH-04','Represent ET lake 2 source with explicit amount and phase distribution.'),
      'G07':('known unresolved model conflict','TH-04','Diagnose ten lake deficits after upstream corrections; preserve author geography.'),
      'G08':('known nonconvergence and normalization','TH-05','Solve periodic storage without concealed rescaling; export lake state and residuals.')}
    rows=[]
    for m in re.finditer(r'^### (G\d+) — (.*?) — (P\d), (.*?)$', text, re.M):
        ident,title,priority,classification=m.groups()
        status,evidence,action=special[ident]
        rows.append(dict(id=ident,priority=priority,finding=title,status=status,evidence=evidence,next_step=action,report_section='3'))
    mapping={'G09':'OA-03/04','G10':'OA-05/07; ECO-10','G11':'OA-06/07','G12':'TH-11',
      'G13':'TH-13; OA-08','G14':'TH-10; OA-11','G15':'TH-09; ECO-04','G16':'TH-05/06/07/12/14',
      'G17':'TH-08; ECO-02/03/07','G18':'TH-12','G19':'AUDIT section 6; independent_arithmetic.json',
      'G20':'OA-09/10','G21':'ECO-01/04','G22':'ECO-02/04','G23':'ECO-06/07/08','G24':'ECO-05',
      'G25':'ECO-09/10','G26':'ECO-12','G27':'current canon, constants and handoff comparison',
      'G28':'TH-14; OA-11/12; array_headers.json','G29':'OA-08'}
    for line in text.splitlines():
        if not re.match(r'\| \*\*G\d{2} /', line): continue
        cols=[c.strip() for c in line.strip('|').split('|')]
        ident,priority=cols[0].replace('**','').split(' / ',1)
        rows.append(dict(id=ident,priority=priority,finding=cols[1].replace('**',''),
                         status='method limitation / incomplete layer / interface; see narrative for distinctions',
                         evidence=mapping[ident],next_step=cols[2],report_section='4'))
    rows.sort(key=lambda x:int(x['id'][1:]))
    assert [r['id'] for r in rows]==[f'G{i:02}' for i in range(1,30)]
    with (OUT/'GAP_REGISTER.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (OUT/'GAP_REGISTER.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
    start=text.index('## 5. Layer completeness')
    end=text.index('## 6. Tides:')
    layers=[]
    for line in text[start:end].splitlines():
        if line.startswith('|') and not line.startswith('|---'):
            layers.append([c.strip() for c in line.strip('|').split('|')])
    with (OUT/'LAYER_MATRIX.csv').open('w',encoding='utf-8-sig',newline='') as f: csv.writer(f).writerows(layers)
    failures=[]; checked=[]
    docs=[report]+list(HERE.glob('reviewer_*.md'))
    for p in docs:
        t=p.read_text(encoding='utf-8')
        for link in re.findall(r'\]\(([^)]+)\)',t):
            target=link.strip('<>')
            if target.startswith('C:/'):
                path=re.sub(r':\d+$','',target)
                ok=Path(path).exists()
                checked.append(dict(document=p.name,target=target,exists=ok))
                if not ok: failures.append(checked[-1])
    evidence=json.loads((HERE/'evidence_v2/summary.json').read_text(encoding='utf-8'))
    check=dict(created_utc=datetime.now(timezone.utc).isoformat(),gap_count=len(rows),layer_count=len(layers)-1,
       local_links_checked=len(checked),broken_local_links=failures,
       checked_freeze_entries=evidence['checked_freeze_entries'],
       freeze_mismatch_interpretation='One known E003 loader FREEZE-pointer change; preserved source hashes and current arrays verified. Not classified as new corruption.',
       model_changes=False,production_reruns=False,notes='Audit producer v1 failed before evidence writes; v2 completed. Registry refresh is inventory maintenance, not physics.')
    (OUT/'VALIDATION.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf-8')
    prov=dict(created_utc=check['created_utc'],authority='User comprehensive environmental audit request, 2026-09-23',
       producer=dict(path=str(Path(__file__)),sha256=sha(Path(__file__))),command=sys.argv,
       reviewers='Three parallel read-only reviews explicitly authorized by user',
       inputs=[dict(path=str(p),sha256=sha(p)) for p in docs]+[dict(path=str(HERE/'evidence_v2/summary.json'),sha256=sha(HERE/'evidence_v2/summary.json'))],
       outputs=[dict(path=str(p),sha256=sha(p)) for p in OUT.iterdir() if p.is_file()],
       scientific_status='Proposed audit; does not modify adoption, canon, arrays or model code')
    (OUT/'PROVENANCE.json').write_text(json.dumps(prov,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(check,ensure_ascii=False))
    if failures: raise SystemExit(1)

if __name__=='__main__': main()

