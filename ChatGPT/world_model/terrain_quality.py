"""Keep rejected terrain out of reuse; shape approval is independent of software.

The exact LV87 candidate is rejected, not the approved FV32/F3 family.
New structural experiments carry explicit origin records, including parents.
This is not a classifier that can recognize undeclared, transformed geometry.
"""
from pathlib import PurePosixPath
from pathlib import Path
import json

REJECTED_RUNS = frozenset({'lv87'})
# Author-approved 1 December disposition: whole-model outputs are historical,
# while useful helpers inside these modules remain callable and tested.
RETIRED_GENERATOR_ROOTS = frozenset({'tf111'})
REJECTED_SHA256 = frozenset({
    '409164eba4403df7a894ee51bddbc1bdc7a9b51b1974a3ab000a0dba040bce75',
})
REUSE_PURPOSES = frozenset({'development_input', 'seed', 'restart', 'qualification', 'production'})
F3_SHA256 = '14a4da0f00781d08a03dc7971e70aba73b7f3358ba2dc44663f14784854b7d34'
F3_ACCEPTANCE = 'OBL-D126-LP-TERRAIN-DETAIL-STANDARD'


def _rejected_experiments():
    # Only negative decisions. This data can never grant acceptance.
    path=Path(__file__).parent/'profiles/worlds/cearoi/rejected_terrain_v1.json'
    data=json.loads(path.read_bytes())
    if data.get('schema')!='rejected-terrain-assets-v1':
        raise ValueError('Unknown rejected terrain inventory')
    return data


def check_origins(origins):
    """Walk explicit ancestry, including renamed or independently wrapped assets."""
    if not isinstance(origins, list) or not origins:
        raise ValueError('Terrain origin records required')
    rejected=_rejected_experiments()
    runs=REJECTED_RUNS | {r['run_id'].casefold() for r in rejected['experiments']}
    hashes=REJECTED_SHA256 | {asset['sha256'] for r in rejected['experiments'] for asset in r['assets']}
    for origin in origins:
        if not isinstance(origin, dict) or not isinstance(origin.get('run_id'), str) or not origin['run_id']:
            raise ValueError('Terrain origin run_id required')
        root=origin['run_id'].replace('\\','/').split('/')[0].casefold()
        if origin['run_id'].casefold() in runs or root in RETIRED_GENERATOR_ROOTS or origin.get('sha256') in hashes:
            raise ValueError('Known rejected or retired terrain cannot be reused; author rejection and internal failure remain distinct')
        if 'parents' in origin:
            check_origins(origin['parents'])


def require_reusable(record, purpose):
    if purpose not in REUSE_PURPOSES:
        raise ValueError('Unknown terrain reuse purpose')
    if record.get('schema') != 'terrain-quality-state-v1':
        raise ValueError('Explicit terrain quality state required')
    check_origins(record.get('origins'))
    state = record.get('morphology_state')
    if state not in {'development', 'proposed', 'author_accepted'}:
        raise ValueError('Rejected or unknown morphology state cannot be reused')
    if purpose in {'qualification', 'production'}:
        # Software tests, an engineering-pass flag or a qualified source bank
        # are never a substitute for the actual morphology decision.
        if state != 'author_accepted' or not record.get('author_acceptance_obligation_id'):
            raise ValueError('Author morphology acceptance required for qualification or production')
        # At this boundary only the existing exact F3 sample has an admitted
        # morphology decision. An accepted ancestor never accepts a new child.
        origins=record['origins']
        if (len(origins)!=1 or origins[0].get('run_id')!='fv32' or
            origins[0].get('sha256')!=F3_SHA256 or 'parents' in origins[0] or
            record['author_acceptance_obligation_id']!=F3_ACCEPTANCE):
            raise ValueError('No bound author acceptance for this candidate geometry')
        registry=Path(__file__).parent/'obligations/REGISTRY.json'
        rows=json.loads(registry.read_bytes())['obligations']
        accepted=[r for r in rows if r['obligation_id']==F3_ACCEPTANCE and r['status']=='CURRENT']
        if len(accepted)!=1 or not any(F3_SHA256 in str(v) for v in accepted[0]['values']):
            raise ValueError('Exact F3 acceptance is not current in the registry')
    return record


def check_publication_sources(files, summary):
    """Publication boundary: known direct payloads and declared ancestry.

    Historical manifests keep their formats. Structural recovery products must
    carry terrain_quality. The structural producer checks it before any input.
    """
    rejected=_rejected_experiments()
    hashes=REJECTED_SHA256 | {asset['sha256'] for r in rejected['experiments'] for asset in r['assets']}
    prefixes={tuple(r['source_path_pair']) for r in rejected['experiments']}
    for source, identity in files.values():
        parts = PurePosixPath(str(source).replace('\\', '/')).parts
        pairs=set(zip(parts,parts[1:]))
        if (any(part.casefold() in REJECTED_RUNS | RETIRED_GENERATOR_ROOTS for part in parts) or
            identity['sha256'] in hashes or pairs & prefixes):
            raise ValueError('Rejected terrain payload cannot be published')
        _check_channel_archive(source, summary)
    if 'terrain_quality' in summary:
        require_reusable(summary['terrain_quality'], 'production')


def _check_channel_archive(source, summary):
    """Inspect joined sparse tributary graphs, including renamed NPZ files."""
    from zipfile import is_zipfile
    if not is_zipfile(source):
        return
    import numpy as np
    with np.load(source, allow_pickle=False) as data:
        keys = set(data.files)
        for key in sorted(keys):
            if key != 'donors' and not key.endswith('_donors'):
                continue
            prefix = key[:-len('donors')]
            if prefix+'watershed' not in keys or prefix+'receivers' not in keys:
                continue
            if prefix+'counts' not in keys:
                raise ValueError('Missing tributary accumulation counts')
            pitch = summary.get('spacing_m')
            for field in (prefix+'spacing_m', 'spacing_m'):
                if field in keys:
                    pitch = data[field]
                    break
            if pitch is None:
                raise ValueError('Missing tributary grid spacing in metres')
            from .production_research.tributary_quality import require_geometry
            shape = data[prefix+'watershed'].shape
            # Archived cells cannot be edited at publication time.
            require_geometry(shape, data[key], data[prefix+'receivers'],
                             data[prefix+'counts'], pitch, np.broadcast_to(False, shape))
