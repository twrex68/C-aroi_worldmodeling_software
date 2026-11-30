"""Record exact mixed-scope documentary reading without promoting screened rows."""
import hashlib
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


FULL = set(range(190)) | set(range(428, 458)) | set(range(458, 482))
FULL.update([
    199,200,204,205,213,216,217,218,222,223,224,225,226,
    233,234,235,236,238,239,240,241,242,243,249,250,251,255,259,
    266,269,270,271,272,273,280,281,282,284,285,288,290,293,294,295,
    296,297,298,300,301,303,304,308,310,
    313,314,316,318,320,321,322,323,324,326,328,329,
    337,338,339,341,342,347,353,354,355,357,358,363,364,365,366,
    370,372,375,381,383,399,401,402,403,406,407,408,410,413,414,415,416,
    483,484,485,486,487,500,512,513,514,515,516,518,520,522,523,524,526,
    525,528,529,530,532,536,537,538,539,545,546,547,565,566,567,568,569,
    570,571,572,574,575,576,577,578,579,580,581,582,583,584,
    592,593,597,599,600,602,603,604,605,606,607,
    608,610,611,612,617,618,619,620,621,623,624,625,626,627,628,629,630,634,
    642,643,662,664,672,675,676,677,678,680,682,683,688,689,690,691,
    694,696,698,699,700,
    705,706,707,708,709,710,713,714,716,719,720,726,729,730,733,734,
    736,737,738,740,741,742,755,766,769,771,796,797,
])


def main(a):
    assert declared.record()['declaration']['no_world_region']
    base = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/snapshot_r2/out')
    dictionary = base / 'CEAROI_PHYS_LOG_document-unique-lines_v1.jsonl'
    rows = [json.loads(line) for line in dictionary.read_text(encoding='utf-8').splitlines()]
    assert file_identity(dictionary)['sha256'] == '49ef69af8805ea3693189d0051e7300006bab3e9d8a94a822e8c0ced379d1cd5'
    records = []
    raw = base / 'CEAROI_PHYS_LOG_document-unique-lines_v1.bin'
    with raw.open('rb') as stream:
        for row in rows[:800]:
            stream.seek(row['offset'])
            block = stream.read(row['bytes'])
            assert hashlib.sha256(block).hexdigest() == row['sha256']
            records.append(dict(
                line_id=row['line_id'], line_sha256=row['sha256'],
                first_source_sha256=row['first_source_sha256'],
                first_source_path=row['first_source_path'], first_source_line=row['first_line'],
                state=('FULL_LINE_WITH_SECTION_CONTEXT_READ' if row['line_id'] in FULL
                       else 'ROW_TITLE_SCREENED_BODY_NOT_READ'),
                authority='EDITORIAL_RECORD_PRIMARY_SOURCE_RECONCILIATION_SEPARATE',
            ))
    contexts = []
    sequences = {}
    delta = base / 'CEAROI_PHYS_LOG_document-snapshot-deltas_v1.jsonl'
    for text in delta.read_text(encoding='utf-8').splitlines():
        row = json.loads(text)
        if row['family'] != 'WIKI_REVIEW_RULINGS.md':
            continue
        old = sequences.get(row['previous_source_sha256'], [])
        prefix, suffix = row['keep_prefix_lines'], row['keep_suffix_lines']
        sequence = old[:prefix] + row['insert_line_ids'] + (old[-suffix:] if suffix else [])
        assert len(sequence) == row['lines']
        sequences[row['source_sha256']] = sequence
        contexts.append(dict(source_sha256=row['source_sha256'],
                             original_line_count=len(sequence),
                             occurrence_columns=['original_line', 'line_id'],
                             root_occurrences=[[i+1, ident] for i, ident in enumerate(sequence) if ident < 800],
                             chronology='COMPRESSION_ORDER_NOT_AUTHORITY_CHRONOLOGY'))
    assert len(contexts) == 580
    folder = a.root / 'ChatGPT/physical_model/terrain-audit-2026-11-30'
    coverage = dict(dictionary_path=str(dictionary), dictionary_identity=file_identity(dictionary),
                    records=records, full_line_count=len(FULL), screened_only_count=800-len(FULL),
                    unread_late_ids='800-1627 assigned to process reviewer',
                    whole_wiki_body_review_complete=False, terrain_generated=False)
    path = folder / 'CEAROI_PHYS_LOG_wiki-ruling-semantic-coverage_v1.json'
    path.write_text(json.dumps(coverage, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    context_path = a.out / 'CEAROI_PHYS_LOG_wiki-root-context-map_v1.json'
    context_path.write_text(json.dumps(contexts, ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8')
    result = dict(passed=True, exact_byte_lines_checked=800, source_contexts=580,
                  full_line_count=len(FULL), screened_only_count=800-len(FULL),
                  coverage=file_identity(path), context_map=file_identity(context_path),
                  no_target_imports=True, no_world_data=True)
    (a.out / 'CEAROI_PHYS_LOG_wiki-root-refresh_v1.json').write_text(
        json.dumps(result, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
