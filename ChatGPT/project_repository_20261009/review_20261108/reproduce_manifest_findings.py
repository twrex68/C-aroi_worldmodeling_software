"""Read-only audit probes; modify only in-memory manifest copies.

Reuse: production_readiness.audit_manifest and the existing manifest/tests.
These probes document missing checks, not scientific qualification or fixes.
"""
from copy import deepcopy
import json
from pathlib import Path
import time

from world_model.production_readiness import audit_manifest

root = Path(__file__).resolve().parents[3]
source = root / 'ChatGPT/world_model/profiles/lp_production_manifest_v1.json'
doc = json.loads(source.read_text(encoding='utf-8'))
started = time.perf_counter()
baseline = audit_manifest(doc, root, verify_local_assets=True)

# Corrupt only the source-bank binding; leave the separately checked asset
# inventory untouched. Local verification must detect the disagreement.
bad_asset = deepcopy(doc)
asset = bad_asset['reference_banks'][0]['examples'][0]['assets'][0]
asset['path'] = 'nonexistent-bank-source.npz'
asset['sha256'] = '0' * 64
asset_report = audit_manifest(bad_asset, root, verify_local_assets=True)
assert not (root / asset['path']).exists()
assert asset_report['manifest_valid'] and asset_report['local_assets_verified']

# A valid bank name does not imply that the bank covers this district.
# Use an existing hash-bound record to exercise structural scope validation.
bad_scope = deepcopy(doc)
district = bad_scope['districts'][0]
bank = bad_scope['reference_banks'][0]
district['bank_ids'] = [bank['id']]
district['subclass_status'] = 'verified'
district['binding_evidence'] = [deepcopy(doc['reused_evidence']['soft_profile_join_qualification_20261107'])]
assert district['id'] not in bank['district_ids']
scope_report = audit_manifest(bad_scope, root)
assert scope_report['manifest_valid']
assert district['id'] not in scope_report['unverified_districts']

print(json.dumps({
    'baseline': {k: baseline[k] for k in (
        'manifest_valid', 'production_ready', 'production_authorized',
        'local_assets_verified', 'checked_file_identities')},
    'missing_bank_asset': {
        'path': asset['path'], 'sha256': asset['sha256'],
        'manifest_valid': asset_report['manifest_valid'],
        'local_assets_verified': asset_report['local_assets_verified'],
        'checked_file_identities': asset_report['checked_file_identities']},
    'out_of_scope_bank': {
        'district': district['id'], 'class_id': district['class_id'],
        'bank': bank['id'], 'bank_district_ids': bank['district_ids'],
        'manifest_valid': scope_report['manifest_valid'],
        'district_still_unverified': district['id'] in scope_report['unverified_districts']},
    'seconds': time.perf_counter() - started,
    'production_files_modified': False,
}, indent=2))
