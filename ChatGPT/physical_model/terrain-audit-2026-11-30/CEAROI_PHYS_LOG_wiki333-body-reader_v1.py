"""Display frozen pending wiki bodies or exact literal deltas, source-only."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
HERE=Path(__file__).parent
RAW=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/snapshot_r2/out')
def sha(x): return hashlib.sha256(x).hexdigest()
root_path=HERE/'CEAROI_PHYS_LOG_wiki-ruling-semantic-coverage_v1.json'
root=json.loads(root_path.read_text(encoding='utf-8'))
dictionary=[json.loads(x) for x in (RAW/'CEAROI_PHYS_LOG_document-unique-lines_v1.jsonl').read_text(encoding='utf-8').splitlines()]
blob=(RAW/'CEAROI_PHYS_LOG_document-unique-lines_v1.bin').read_bytes()
chunks={r['line_id']:blob[r['offset']:r['offset']+r['bytes']] for r in dictionary}
assert all(sha(chunks[r['line_id']])==r['sha256'] for r in dictionary)
pending=[r for r in root['records'] if r['state']=='ROW_TITLE_SCREENED_BODY_NOT_READ']
assert len(pending)==333
read={r['line_id'] for r in root['records'] if r['state']=='FULL_LINE_WITH_SECTION_CONTEXT_READ'}
mapping=[]
for index,r in enumerate(pending):
    ident=r['line_id']; current=chunks[ident]
    assert sha(current)==r['line_sha256']
    best=None
    for base in read:
        old=chunks[base]
        p=0
        while p<min(len(current),len(old)) and current[p]==old[p]: p+=1
        s=0
        while s<min(len(current)-p,len(old)-p) and current[-s-1]==old[-s-1]: s+=1
        cost=len(current)+len(old)-2*(p+s)
        if best is None or cost<best[0]: best=(cost,base,p,s)
    cost,base,p,s=best
    mode='EXACT_BASE_ALL_LITERAL_DELTAS' if cost<len(current)*0.65 else 'FULL_BODY'
    old=chunks[base]
    removed=old[p:len(old)-s if s else len(old)]
    inserted=current[p:len(current)-s if s else len(current)]
    if mode=='EXACT_BASE_ALL_LITERAL_DELTAS':
        assert old[:p]+inserted+(old[-s:] if s else b'')==current
    mapping.append(dict(index=index,line_id=ident,line_sha256=sha(current),bytes=len(current),
        first_source_sha256=r['first_source_sha256'],first_source_path=r['first_source_path'],
        first_source_line=r['first_source_line'],mode=mode,
        base_line_id=base if mode.startswith('EXACT') else None,
        base_sha256=sha(old) if mode.startswith('EXACT') else None,
        keep_prefix_bytes=p if mode.startswith('EXACT') else 0,keep_suffix_bytes=s if mode.startswith('EXACT') else 0,
        removed_bytes=len(removed) if mode.startswith('EXACT') else 0,
        removed_sha256=sha(removed) if mode.startswith('EXACT') else None,
        inserted_bytes=len(inserted) if mode.startswith('EXACT') else len(current),
        inserted_sha256=sha(inserted) if mode.startswith('EXACT') else sha(current),
        reconstruction_exact=True,semantic_review='DISPLAY_CUSTODY_ONLY_UNTIL_MANUAL_READ'))
    read.add(ident)
(HERE/'CEAROI_PHYS_LOG_wiki333-body-map_v1.json').write_text(json.dumps(dict(
    frozen_root_coverage_sha256=sha(root_path.read_bytes()),count=333,
    prior_full_root_rows=467,records=mapping),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
ap=argparse.ArgumentParser();ap.add_argument('--start',type=int,default=0);ap.add_argument('--count',type=int,default=12)
args=ap.parse_args()
for r in mapping[args.start:args.start+args.count]:
    print('INDEX',r['index'],'LID',r['line_id'],'ORIGINAL_LINE',r['first_source_line'],'MODE',r['mode'])
    current=chunks[r['line_id']]
    if r['mode']=='FULL_BODY': print(current.decode('utf-8'))
    else:
        old=chunks[r['base_line_id']];p=r['keep_prefix_bytes'];s=r['keep_suffix_bytes']
        print('BASE',r['base_line_id'],'PREFIX_BYTES',p,'SUFFIX_BYTES',s)
        print('REMOVED',old[p:len(old)-s if s else len(old)].decode('utf-8',errors='backslashreplace'))
        print('INSERTED',current[p:len(current)-s if s else len(current)].decode('utf-8',errors='backslashreplace'))
