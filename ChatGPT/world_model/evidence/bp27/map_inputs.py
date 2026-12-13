"""Select a successfully built and independently checked S3 table for the D-109 plate."""
from collections import Counter
from hashlib import file_digest
import json
from pathlib import Path

from world_model.obligations import declared

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
BD = HERE.parent / 'bd27'
BOX = [0, 0, 7572, 8192]
AUTHORITY = "D-109, 27 November 2026, author: Yes, render one review map"
GEO = ROOT/'ChatGPT/world_model/obligations/records/lp_geology_20261127'
REG = ROOT/'ChatGPT/world_model/obligations/REGISTRY.json'
RULING = HERE.parent/'hv27/RULING.md'
RULING_SHA = '8619170db06fa14e886ae182d2d194ce75ced9138da6de2de4bf171f9756cc82'


def read(path):
    return json.loads(path.read_bytes().decode('utf-8-sig'))


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def write(path, obj):
    path.write_bytes((json.dumps(obj, ensure_ascii=False, indent=2)+'\n').encode())


def owned(path):
    folder = path.parents[1]
    result = read(BD/(folder.name+'_owner.result.json'))
    gate = read(BD/(folder.name+'_owner.obligations.json'))
    return (result['state']=='WORKER_EXITED' and result['exit_code']==0 and
            result['accounting']['active_processes']==0 and gate['allowed'] is True)


def validate_table(doc):
    if (doc['schema']!='lp-block-terrain-bindings-v1' or doc['native_shape']!=BOX[2:]
            or doc['block_width']!=96 or len(doc['instances'])!=105):
        raise ValueError('Expected the complete LP 96-cell district inventory')
    rows = [dict(zip(doc['columns'], r, strict=True)) for r in doc['rows']]
    keys = {(r['block_y'],r['block_x']):r for r in rows}
    owners = Counter(r['instance'] for r in rows if r['instance'])
    if (len(keys)!=len(rows) or set(owners)!=set(doc['instances']) or
            any(doc['instances'][k]['block_count']!=n for k,n in owners.items())
            or sum(owners.values())!=doc['totals']['owned_blocks']):
        raise ValueError('District footprints and table rows disagree')
    residual = doc['residual_high_plain_blocks']
    if (len(residual)!=50 or len({(r['block_y'],r['block_x']) for r in residual})!=50
            or any(keys[r['block_y'],r['block_x']]['instance']!=r['instance'] or
                   r['unresolved_cells']!=r['plain_cells']-r['island_cells']-r['ruled_context_cells']
                   +r['island_and_ruled_context_cells'] for r in residual)):
        raise ValueError('Inconsistent residual high-plain screen')
    return rows


def validate_packet():
    p = read(HERE/'MAP_INPUTS.json')
    for rel, expected in p['sha256'].items():
        if digest(ROOT/rel)!=expected:
            raise ValueError('Changed map input: '+rel)
    table=ROOT/p['table']
    check=ROOT/p['check']
    if not owned(table) or not owned(check):
        raise ValueError('S3 table or independent readback lacks a successful owned run')
    doc=read(table)
    rows=validate_table(doc)
    checked=read(check)
    if (p['table_digest_in_check']!=digest(table) or checked['block_table_sha256']!=digest(table)
            or checked['block_table']!=p['table']):
        raise ValueError('Independent S3 check refers to a different table')
    return p,doc,rows


def prepare(table,check):
    if not owned(table) or not owned(check):
        raise ValueError('Successful S3 table build and independent checker required')
    doc=read(table)
    validate_table(doc)
    identity=digest(table)
    checked=read(check)
    if checked['block_table_sha256']!=identity or checked['block_table']!=table.relative_to(ROOT).as_posix():
        raise ValueError('Independent readback must identify the exact table bytes')
    sources=[table,check,REG,BD/'OBLIGATIONS.json',GEO/'source_masks.json',GEO/'registration.json',RULING]
    if digest(RULING)!=RULING_SHA:
        raise ValueError('Review the author’s D-109 record before using its cartographic labels')
    inputs={p.relative_to(ROOT).as_posix():digest(p) for p in sources}
    table_rel=table.relative_to(ROOT).as_posix()
    check_rel=check.relative_to(ROOT).as_posix()
    write(HERE/'MAP_INPUTS.json',dict(table=table_rel,check=check_rel,table_digest_in_check=identity,
        sha256=inputs,scope=AUTHORITY,regions=[dict(sheet='lp',bbox=BOX)]))
    old=read(BD/'OBLIGATIONS.json')
    if old['regions']!=[dict(sheet='lp',bbox=BOX)]:
        raise ValueError('Whole-sheet source declaration expected')
    accepted={a['obligation_id']:a for a in old['accept']}
    entries=[]
    for row in read(REG)['obligations']:
        if row['status']!='CURRENT' or 'lp' not in row['sheets'] or row['locator'] is None:
            continue
        oid=row['obligation_id']
        if oid in accepted:
            reason=accepted[oid]['reason']
        elif 'D109' in oid or 'D-109' in oid:
            reason='Show the newly ruled geography or water stage in the labels and preserve its stated units and location.'
        else:
            continue
        entries.append(dict(obligation_id=oid,reason='Cartographic review of the checked block table. '+reason,
                            authority=AUTHORITY))
    write(HERE/'OBLIGATIONS.json',dict(regions=old['regions'],accept=entries,
        map_inputs_sha256=digest(HERE/'MAP_INPUTS.json'),scope='one_review_map'))
    validate_packet()


def gated(data_root):
    declared.require_inside('lp',BOX,root=data_root)
    record=declared.record()
    if record['declaration']['map_inputs_sha256']!=digest(HERE/'MAP_INPUTS.json') or record['registry_sha256']!=digest(REG):
        raise ValueError('Map packet and obligations receipt differ')
    return validate_packet()


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('table',type=Path)
    parser.add_argument('check',type=Path)
    args=parser.parse_args()
    prepare(args.table.resolve(strict=True),args.check.resolve(strict=True))
