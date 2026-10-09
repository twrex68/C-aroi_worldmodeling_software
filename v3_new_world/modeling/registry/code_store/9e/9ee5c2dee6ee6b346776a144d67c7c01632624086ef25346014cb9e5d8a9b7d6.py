"""Build a concrete archive review sheet and validate this delivery's links.

Only modifies this task's new draft Markdown files. No project source/model edits.
"""
import csv, json, re
from pathlib import Path

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
RF='v3_new_world/modeling/intermediates/rf1/'

def main():
    rows=list(csv.DictReader((BASE/'analysis_v2/project_files.csv').open(encoding='utf-8-sig')))
    candidates=[]
    dirs=sorted({r['path'][len(RF):].split('/')[0] for r in rows if r['path'].startswith(RF)})
    picks=[('A1',RF+d,'Superseded R7 height trial; preserve generation and defect history') for d in dirs if re.fullmatch(r'heights_r7_20260918(?:_v\d+)?',d)]
    picks += [('A2',RF+'b1','Earlier native terrain build; old scripts still reference it')]
    picks += [('A3',RF+f'heights_v12_20260919_v{i}','Earlier calibrated terrain; v4 explicitly excluded') for i in (1,2,3)]
    picks += [('A4','modeling/cearoi_model/data','Old-map climate; retain reports/source/version log'),('A5','modeling/cearoi_model/_to_delete','Historical holding; folder name is not deletion permission'),('A6','reference/data-archive/v12','Existing archive; old hydrology/storm scripts still read it')]
    for group,p,basis in picks:
        es=[r for r in rows if r['path'].startswith(p+'/')]
        assert es,p
        protected=[r['path'] for r in es if r['status'] in ('CURRENT_FREEZE_ENTRY','TERRAIN_FREEZE_MEMBER','KEEP_AVAILABLE_SUPPORT')]
        candidates.append(dict(group=group,path=p,files=len(es),bytes=sum(int(r['bytes']) for r in es),current_catalog_protection_hits=len(protected),recommendation='CANDIDATE_ONLY_NO_MOVE',reason=basis,required_gate='Full dependency review; whole-bundle hashes; verified archive and restore; author authorization for relocation/removal'))
    with (BASE/'archive_candidates.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(candidates[0]));w.writeheader();w.writerows(candidates)
    # Turn unambiguous existing local resource literals into clickable paths.
    # Inline commands, pseudo-code and abbreviated names are left unchanged.
    docs=['INDEX.md','ARCHIVE_PROPOSAL.md','PROMPT_GUIDE.md','MODEL_CONSOLIDATION_PROPOSAL.md']
    linkcount=0
    for name in docs:
        p=BASE/name;t=p.read_text(encoding='utf-8');parts=t.split('```')
        for i in range(0,len(parts),2):
            def sub(m):
                nonlocal linkcount
                s=m.group(1)
                if '\n' in s or not s or any(c in s for c in ('*','…','<','>')):return m.group(0)
                probes=[ROOT/s]
                if s.startswith('rf1/'):probes.append(ROOT/RF/s[4:])
                if s.startswith('scripts/'):probes.append(ROOT/'v3_new_world/modeling/scripts'/s[8:])
                for q in probes:
                    if q.exists() and (q.is_file() or '/' in s):
                        linkcount+=1;return f'[{s}](<{q.as_posix()}>)'
                return m.group(0)
            parts[i]=re.sub(r'`([^`]+)`',sub,parts[i])
        p.write_text('```'.join(parts),encoding='utf-8')
    missing=[];links=0
    for name in docs:
        t=(BASE/name).read_text(encoding='utf-8')
        for target in re.findall(r'\]\(([^\n]+?)\)',t):
            target=target.strip('<>')
            if target.startswith(('http:','https:','#')):continue
            q=Path(target)
            if not q.is_absolute():q=BASE/q
            links+=1
            if not q.exists():missing.append(dict(document=name,target=target))
    checks=json.loads((BASE/'evidence_v2/preservation_checks.json').read_text())
    report=dict(markdown_links_checked=links,new_resource_links=linkcount,missing_links=missing,archive_candidates=len(candidates),archive_primary_groups_bytes=sum(r['bytes'] for r in candidates if r['group'] in ('A1','A2','A3')),archive_protection_hits=sum(r['current_catalog_protection_hits'] for r in candidates),coverage_note='Zero protection hits is only a shortlist screen, not a complete dependency proof.',preservation_check_entries=len(checks),original_files_moved_or_removed=0,model_solves_run=0)
    (BASE/'delivery_validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
    if missing:raise SystemExit(1)

if __name__=='__main__':main()
