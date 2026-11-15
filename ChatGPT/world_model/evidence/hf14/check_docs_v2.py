"""Check current links, evidence claims and unchanged software identities."""
import argparse,hashlib,json,re,subprocess,traceback
from pathlib import Path
from urllib.parse import unquote,urlsplit
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    names=['CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-14.md','consulting - claude/proposed_prompts/CEAROI_CODING_MASTER_PROMPT_2026-11-14.md',
        'consulting - claude/proposed_prompts/CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v4.md','README.md','prompts/CEAROI_MASTER_PROMPT_physical.md']
    links=[];texts={}
    for rel in names:
        path=a.root/rel;text=path.read_text(encoding='utf-8-sig');texts[rel]=text
        if rel.startswith('prompts/'):
            old=subprocess.check_output(['git','show','HEAD:'+rel],cwd=a.root);assert path.read_bytes().endswith(old.removeprefix(b'\xef\xbb\xbf'))
            text=text[:text.index('**2 November')]
        for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)',text):
            target=target.strip('<>');url=urlsplit(target)
            if url.scheme or not url.path:continue
            resolved=(path.parent/unquote(url.path)).resolve();assert resolved.exists(),(rel,target)
            relative=resolved.relative_to(a.root).as_posix()
            tracked=subprocess.check_output(['git','ls-files','--',relative],cwd=a.root).decode('utf-8').strip()
            assert tracked or relative in names,(rel,target,'link would be missing from published checkout')
            links.append(dict(source=rel,target=target))
        if rel!='README.md':assert '\u2014' not in text,rel
    handoff=texts[names[0]];master=texts[names[1]];audit=texts[names[2]]
    for term in ('106,731','3,593,524.126826877','3,589,530.4949564757','3,571,137.969143552','443','10,956','600','350,414,367'):
        assert term in handoff,term
    for text in (handoff,master,audit):
        for term in ('Palan','Libera','Kunis','T6','D3','P1f','600','50 m'):assert term in text,term
    er=read(D.parent/'er14/verify_r1/out/VERIFY.json');assert er['passed'] and er['no_selected_pair'] and not er['all_shared_tree_excluded_stages']
    assert er['proposals']['pointwise']['blocked_cells']==106731
    assert er['proposals']['prior_pair_guided']['sse_lower_bounds']['final']==3593524.126826877
    source=D.parent/'cg14/TEST_INPUTS.json';identity=read(source)
    actual=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*identity['pathspecs']],cwd=a.root).decode('utf-8').strip('\0').split('\0')))
    assert actual==[v['path'] for v in identity['files']]
    for row in identity['files']:assert sha(a.root/row['path'])==row['sha256'],row['path']
    attpath=a.root/'ChatGPT/world_model/attestations/20261114_cg14_local.json';att=read(attpath)
    assert att['passed'] and att['tests_run']==443 and not att['skips'] and att['full_suite_rerun']
    for row in att['files']:assert sha(a.root/row['path'])==row['sha256'],row['path']
    historical=['ChatGPT/world_model/runbooks/nine_class_20261112/AUTHOR_MASTER_PROMPT_SOURCE.md','consulting - claude/proposed_prompts/CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v3.md','ChatGPT/world_model/profiles/lp_production_manifest_v6.json']
    for rel in historical:assert hashlib.sha256(subprocess.check_output(['git','show','HEAD:'+rel],cwd=a.root)).hexdigest()==sha(a.root/rel),rel
    save(a.out/'IDENTITY.json',dict(passed=True,tests_passed=443,skips=0,full_suite_rerun=False,input_files=len(actual),all_hashes_match=True,file_set_unchanged=True,
        source_identity=dict(path=source.relative_to(a.root).as_posix(),sha256=sha(source)),carried_attestation=dict(path=attpath.relative_to(a.root).as_posix(),sha256=sha(attpath)),
        documents=[dict(path=rel,sha256=sha(a.root/rel)) for rel in names],checked_local_links=len(links),links=links,
        er14_verification_sha256=sha(D.parent/'er14/verify_r1/out/VERIFY.json'),physical_prompt_historical_bytes_preserved=True,
        historical_prompt_manifest_bytes_preserved=True,numerical_experiments_run=False,terrain_attempts=0,layouts=0,scientific_acceptance=False,production_adoption=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
