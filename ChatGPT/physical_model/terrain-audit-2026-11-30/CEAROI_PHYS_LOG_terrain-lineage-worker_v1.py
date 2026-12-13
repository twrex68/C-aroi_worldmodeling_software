"""Join dataset headers to exact execution/release metadata, never cell values.

This produces evidence edges, not terrain acceptance or a choice of current
geography. An owned worker is an execution container; its success is not a
claim that every emitted payload is scientifically or visually qualified.
"""
import collections
import csv
import json
import re
import time
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


INVENTORY_POINTER = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/INVENTORY_CURRENT.json')
REPORT_NAMES = ('BUILD.json', 'PROCESS.json', 'PROVENANCE.json', 'STATE.json',
                'EXPORT.json', 'PUBLISHED.json', 'REPLAY.json', 'VERIFY.json')
FIELDS = {'schema', 'status', 'review_only', 'author_accepted', 'active', 'propagation_allowed',
          'visual_qualified', 'morphology_state', 'registry_sha256', 'registry',
          'baseline', 'baseline_identity', 'baseline_manifest', 'baseline_restart',
          'baseline_restart_identity', 'inputs', 'input_files', 'source_files', 'sources',
          'source_profiles', 'source_masks', 'producer', 'producer_sha256', 'versions',
          'runtime', 'spacing_m', 'pitch_m', 'native_spacing_m', 'effective_resolution',
          'manufactured_landscape', 'no_world_binding', 'actual_terrain', 'parameters'}


def key(path):
    return str(path).replace('\\', '/').rstrip('/').casefold()


def safe_metadata(value):
    if isinstance(value, str) and '://' in value and '?' in value:
        return value.split('?', 1)[0]+' [query omitted in audit index]'
    if isinstance(value, dict):
        return {k: safe_metadata(v) for k, v in value.items()}
    if isinstance(value, list):
        return [safe_metadata(v) for v in value]
    return value


def dataset_role(record):
    path = record['path'].casefold()
    header = record.get('header', {})
    suffix = Path(path).suffix
    if suffix == '.gpx':
        return 'route_reference_not_a_dem'
    if suffix == '.vrt':
        return 'virtual_dataset_mapping_not_qualified_ground'
    types = header.get('dtypes', [])
    if header.get('bands') in (3, 4) and types and all(t == 'uint8' for t in types):
        return 'display_or_mask_raster_not_assumed_elevation'
    descriptions = ' '.join(str(t) for t in header.get('descriptions', []))
    members = header.get('members', {})
    if re.search(r'terrain|bed elevation|elevation', descriptions, re.I):
        return 'elevation_or_bed_by_band_description'
    if any(re.search(r'elev|height|bedrock|terrain|surface_m|bed_m', name, re.I) for name in members):
        return 'array_bundle_with_possible_elevation_members'
    if members and any(re.search(r'cls|class|mask|lake_id|region', name, re.I) for name in members):
        return 'geography_control_or_mask_bundle'
    return 'unresolved_from_header_alone'


def main(a):
    assert declared.record()['declaration']['no_world_region']
    pointer = load_json(INVENTORY_POINTER)
    if pointer.get('complete') is not True:
        raise ValueError('Inventory pointer must explicitly declare complete=true after combined coverage review')
    inventory = Path(pointer['directory'])
    inventory_summary = load_json(inventory/'CEAROI_PHYS_LOG_inventory-summary_v1.json')
    roots = {r['name']: Path(r['path']) for r in inventory_summary['roots']}
    starts, releases, errors = [], [], []
    with (inventory/'CEAROI_PHYS_LOG_file-inventory_v1.csv').open(encoding='utf-8', newline='') as stream:
        for row in csv.DictReader(stream):
            relative = row['path'].replace('\\', '/')
            absolute = roots[row['root']]/relative
            if relative.endswith('_owner.start.json') or relative.endswith('owner.start.json'):
                starts.append(absolute)
            if row['root'] == 'FSTORE' and relative.startswith('releases/') and relative.endswith('.json'):
                releases.append(absolute)
    owners = collections.defaultdict(dict)
    for path in starts:
        try:
            record = load_json(path)
            if record.get('schema') != 'owned-process-start-v1' or not record.get('out'):
                continue
            job = record.get('job_name', str(path))
            command = record.get('command', [])
            script = next((t for t in command if isinstance(t, str) and t.casefold().endswith('.py')), None)
            result_path = path.with_name(path.name.replace('.start.json', '.result.json'))
            result = load_json(result_path) if result_path.is_file() else {}
            source_path = (path.with_name(path.name.replace('_owner.start.json', '_source.py'))
                           if path.name.endswith('_owner.start.json') else None)
            source_identity = file_identity(source_path) if source_path and source_path.is_file() else None
            owners[key(record['out'])][str(path)] = dict(job_name=job, start_record=str(path), start_identity=file_identity(path),
                written_utc=record.get('written_utc'), execution_container_script=script,
                archived_worker_source=str(source_path) if source_identity else None,
                archived_worker_source_identity=source_identity, result_record=str(result_path) if result else None,
                state=result.get('state', 'NO_RESULT_RECORD'), exit_code=result.get('exit_code'),
                active_processes=result.get('accounting', {}).get('active_processes'),
                scientific_completion=result.get('scientific_completion'))
        except Exception as exc:
            errors.append(dict(path=str(path), operation='owner_metadata', error=str(exc)))
    release_index = collections.defaultdict(list)
    for path in releases:
        try:
            release = load_json(path)
            for relative, identity in release.get('files', {}).items():
                if not isinstance(identity, dict):
                    continue
                release_index[key(roots['FSTORE']/relative)].append(dict(manifest=str(path),
                    manifest_identity=file_identity(path), listed_payload_identity=identity,
                    summary=safe_metadata(release.get('summary', {})),
                    whole_lp_complete=release.get('whole_lp_complete'),
                    payload_hash_independently_verified_in_this_worker=False))
        except Exception as exc:
            errors.append(dict(path=str(path), operation='release_metadata', error=str(exc)))
    catalog_path = a.root/'ChatGPT/world_model/approved_constructions/lp_f3_v5.json'
    catalog = load_json(catalog_path)
    accepted_path = key(roots['FSTORE']/catalog['approval']['path'])
    rejected_path = a.root/'ChatGPT/world_model/profiles/worlds/cearoi/rejected_terrain_v1.json'
    rejected = {key(asset['path']): dict(run_id=run['run_id'], decision=run['decision'],
        author_rejection=run['author_rejection'], identity={k:asset[k] for k in ('sha256','bytes')})
        for run in load_json(rejected_path)['experiments'] for asset in run['assets']}
    cached_reports = {}
    counts = collections.Counter()
    roles = collections.Counter()
    requested_names = collections.defaultdict(list)
    started = time.perf_counter()
    output = a.out/'CEAROI_PHYS_LOG_dataset-lineage_v1.jsonl'
    with output.open('w', encoding='utf-8') as stream, \
         (inventory/'CEAROI_PHYS_LOG_data-headers_v1.jsonl').open(encoding='utf-8') as source:
        for line in source:
            record = json.loads(line)
            absolute = roots[record['root']]/record['path']
            matched, parent = [], absolute.parent
            while key(parent) != key(parent.parent):
                if key(parent) in owners:
                    matched = list(owners[key(parent)].values())
                    break
                parent = parent.parent
            reports = []
            if matched:
                cache_key = key(parent)
                if cache_key not in cached_reports:
                    items = []
                    for basename in REPORT_NAMES:
                        report_path = parent/basename
                        if not report_path.is_file():
                            continue
                        if report_path.stat().st_size > 524288:
                            items.append(dict(path=str(report_path), read_status='DEFERRED_LARGE_METADATA',
                                              bytes=report_path.stat().st_size))
                            continue
                        try:
                            report = load_json(report_path)
                            if isinstance(report, dict):
                                items.append(dict(path=str(report_path), identity=file_identity(report_path),
                                    reported=safe_metadata({k:v for k,v in report.items() if k in FIELDS})))
                        except Exception as exc:
                            errors.append(dict(path=str(report_path), operation='job_report', error=str(exc)))
                    cached_reports[cache_key] = items
                reports = cached_reports[cache_key]
            classification = 'UNRESOLVED_LINEAGE'
            if matched:
                classification = 'EXACT_EXECUTION_CONTAINER, TRANSITIVE_INPUTS_NOT_FULLY_RESOLVED'
            declared_releases = release_index.get(key(absolute), [])
            if declared_releases:
                classification = 'EXACT_RELEASE_MANIFEST_ENTRY, PAYLOAD_IDENTITY_LISTED_NOT_REHASHED'
            quality = 'NO_QUALIFICATION_INFERRED_FROM_CONTAINER_OR_HEADER'
            if key(absolute) == accepted_path:
                quality = 'EXACT_F3_SAMPLE_APPROVAL_DECLARED_IN_PINNED_CATALOG'
            if key(absolute) in rejected:
                quality = 'EXPLICIT_NEGATIVE_TERRAIN_INVENTORY'
            role = dataset_role(record)
            # Store shared source reports once. Per-dataset rows keep exact references.
            report_refs = [{k:v for k,v in report.items() if k != 'reported'} for report in reports]
            row = dict(root=record['root'], path=record['path'], bytes=record['bytes'],
                header=record['header'], role_hint=role, lineage_status=classification,
                execution_container_index_key=key(parent) if matched else None,
                execution_container_start_records=[m['start_record'] for m in matched],
                nearby_report_references=report_refs, release_entries=declared_releases,
                qualification_state=quality, negative_record=rejected.get(key(absolute)),
                v2_consistency='NOT_ESTABLISHED; attachment and later base rulings require reconciliation')
            stream.write(json.dumps(row, ensure_ascii=False, default=str)+'\n')
            counts[classification] += 1
            roles[role] += 1
            basename = absolute.name.casefold()
            for term in ('g9_land_v2', 'g9_masks_v2', 'g9_elev_v2', 'l6_precip_v2', 'l7_koppen_v2', 'l8_hydro_v2'):
                if basename.startswith(term+'.'):
                    requested_names[term].append(str(absolute))
            if sum(counts.values()) % 2000 == 0:
                stream.flush()
                print(sum(counts.values()), 'datasets', round(time.perf_counter()-started, 2), flush=True)
    metadata_index = a.out/'CEAROI_PHYS_LOG_lineage-metadata-index_v1.json'
    metadata_index.write_text(json.dumps(dict(execution_containers=dict(owners), nearby_reports=cached_reports),
        ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    summary = dict(inventory_pointer=str(INVENTORY_POINTER), inventory_pointer_identity=file_identity(INVENTORY_POINTER),
        inventory_directory=str(inventory), dataset_records=sum(counts.values()), lineage_counts=dict(counts), role_counts=dict(roles),
        unique_owner_out_paths=len(owners), owner_records_seen=len(starts), release_manifests_seen=len(releases),
        exact_literal_requested_names=dict(requested_names),
        note_on_version_names='Missing literal basenames do not prove missing generations; the prompt can use shorthand.',
        output=dict(path=str(output), **file_identity(output)),
        metadata_index=dict(path=str(metadata_index),**file_identity(metadata_index)), errors=errors,
        elapsed_seconds=time.perf_counter()-started, cells_decoded=0,
        acceptance='No source admitted, no author approval inherited, no terrain arrays reused or changed.',
        coverage='All dataset-header records processed. Unresolved lineage, deferred metadata and authority conflicts remain explicit.')
    (a.out/'CEAROI_PHYS_LOG_lineage-summary_v1.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
