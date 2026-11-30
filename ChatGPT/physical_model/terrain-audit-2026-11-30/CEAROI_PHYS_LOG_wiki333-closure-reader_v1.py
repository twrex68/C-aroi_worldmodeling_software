"""Verify frozen wiki333 identity/context custody; no producer execution."""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).parent
RAW = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/snapshot_r2/out')
CONTEXT = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/wikiroot_r1/out/CEAROI_PHYS_LOG_wiki-root-context-map_v1.json')
def sha(b): return hashlib.sha256(b).hexdigest()
def load(p): return json.loads(p.read_text(encoding='utf-8'))
rootpath = HERE/'CEAROI_PHYS_LOG_wiki-ruling-semantic-coverage_v1.json'
root = load(rootpath)
bodypath = HERE/'CEAROI_PHYS_LOG_wiki333-body-map_v1.json'
body = load(bodypath)
assert sha(rootpath.read_bytes()) == body['frozen_root_coverage_sha256']
rows = {r['line_id']:r for r in root['records']}
pending = {i for i,r in rows.items() if r['state']=='ROW_TITLE_SCREENED_BODY_NOT_READ'}
prior = {i for i,r in rows.items() if r['state']=='FULL_LINE_WITH_SECTION_CONTEXT_READ'}
assert len(pending)==333 and len(prior)==467 and pending|prior==set(range(800))
dictionary = {r['line_id']:r for r in map(json.loads,(RAW/'CEAROI_PHYS_LOG_document-unique-lines_v1.jsonl').read_text(encoding='utf-8').splitlines())}
blob = (RAW/'CEAROI_PHYS_LOG_document-unique-lines_v1.bin').read_bytes()
def raw(i):
    r=dictionary[i]
    b=blob[r['offset']:r['offset']+r['bytes']]
    assert sha(b)==r['sha256']
    return b
context = load(CONTEXT)
assert len(context)==580
occurrences={i:[] for i in pending}
headings={}
for c in context:
    lastheading=None
    pairs=c['root_occurrences']
    assert pairs==sorted(pairs) and all(1<=p<=c['original_line_count'] and 0<=i<800 for p,i in pairs)
    for line,i in pairs:
        if raw(i).lstrip().startswith(b'#'):
            lastheading=i
        if i in pending:
            occurrences[i].append([c['source_sha256'],line,lastheading])
            if lastheading is not None: headings[lastheading]=raw(lastheading).decode('utf-8').strip()
known=set(prior)
closed=[]
for m in body['records']:
    i=m['line_id']; b=raw(i)
    assert i in pending and sha(b)==m['line_sha256'] and len(b)==m['bytes']
    if m['mode']=='EXACT_BASE_ALL_LITERAL_DELTAS':
        assert m['base_line_id'] in known
        old=raw(m['base_line_id']); p=m['keep_prefix_bytes'];s=m['keep_suffix_bytes']
        removed=old[p:len(old)-s if s else len(old)]
        inserted=b[p:len(b)-s if s else len(b)]
        assert sha(removed)==m['removed_sha256'] and sha(inserted)==m['inserted_sha256']
        assert old[:p]+inserted+(old[-s:] if s else b'')==b
    loc=[m['first_source_sha256'],m['first_source_line']]
    assert any(o[:2]==loc for o in occurrences[i])
    out=dict(m)
    out['semantic_review']='FULL_BODY_OR_KNOWN_BASE_ALL_LITERAL_DELTAS_AND_ORDERED_SECTION_CONTEXT_READ'
    out['authority']='EDITORIAL_RECORD_READ_NO_CANON_OR_PHYSICAL_LAW_ADOPTION'
    out['ordered_context_occurrence_count']=len(occurrences[i])
    out['first_source_placement_verified']=True
    out['section_context_line_ids']=sorted({o[2] for o in occurrences[i] if o[2] is not None})
    out['ordered_context_reference']='context_sha256/source_sha256/root_occurrences; all occurrences retained in F-local context map'
    closed.append(out);known.add(i)
assert known==set(range(800)) and set(occurrences)==pending
result=dict(scope='333 formerly title-screened root-wiki byte-line identities only',
    frozen_root_coverage_sha256=sha(rootpath.read_bytes()),root_coverage_modified=False,
    context_path=str(CONTEXT),context_sha256=sha(CONTEXT.read_bytes()),
    dictionary_path=str(RAW/'CEAROI_PHYS_LOG_document-unique-lines_v1.jsonl'),
    input_body_map_sha256=sha(bodypath.read_bytes()),
    manually_read_count=333,prior_parent_full_count=467,
    combined_root_identity_count=800,late_process_scope='800-1627 separate parent/process evidence',
    modes=dict(Counter(r['mode'] for r in closed)),
    exact_body_bytes=sum(r['bytes'] for r in closed),
    pending_context_occurrences=sum(map(len,occurrences.values())),
    context_snapshot_count=580,terrain_generated=False,registry_modified=False,
    canon_adopted=False,records=closed)
outpath=HERE/'CEAROI_PHYS_LOG_wiki333-semantic-coverage_v1.json'
outpath.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='records'},ensure_ascii=False,indent=2))
print('SECTION CONTEXTS')
for i,text in sorted(headings.items()): print(i,text)
