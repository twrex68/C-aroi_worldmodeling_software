"""Verify a preserved, approved construction without accepting its descendants.

This catalog binds executable source, recorded inputs and the exact approved
output. It does not turn a reference recipe or successful replay into class
qualification. Numerical replay remains an explicitly gated operation.
"""
from pathlib import Path
from world_model.safe_io import file_identity,load_json,resolve_asset
from world_model.terrain_quality import F3_SHA256,F3_ACCEPTANCE,require_reusable

CATALOG=Path(__file__).parent/'approved_constructions/lp_f3_v5.json'

def verify_sources(project,manifest):
    """Refuse any silent change to the complete preserved producer."""
    if manifest.get('schema')!='approved-construction-v1':raise ValueError('Unknown construction catalog')
    if not manifest.get('sources'):raise ValueError('Executable source closure required')
    checked={}
    for relative,record in manifest['sources'].items():
        path=resolve_asset(Path(project),relative)
        actual=file_identity(path)
        if actual!=record['identity']:raise ValueError('Approved producer source changed: '+relative)
        checked[relative]=actual
    return checked

def verify_inputs(project,data_root,store,manifest):
    roots={'project':Path(project),'data':Path(data_root),'store':Path(store)}
    checked={}
    for record in manifest['inputs']:
        if record['root'] not in roots:raise ValueError('Unknown input root')
        path=resolve_asset(roots[record['root']],record['path'])
        actual=file_identity(path)
        if actual!=record['identity']:raise ValueError('Preserved construction input changed: '+record['path'])
        checked[record['root']+':'+record['path']]=actual
    return checked

def verify_approved_output(store,manifest):
    approval=manifest['approval']
    if approval['obligation_id']!=F3_ACCEPTANCE or approval['identity']['sha256']!=F3_SHA256:
        raise ValueError('This catalog has no bound morphology acceptance')
    path=resolve_asset(Path(store),approval['path'])
    if file_identity(path)!=approval['identity']:raise ValueError('Approved terrain changed or missing')
    require_reusable(dict(schema='terrain-quality-state-v1',morphology_state='author_accepted',
        origins=[dict(run_id='fv32',sha256=F3_SHA256)],author_acceptance_obligation_id=F3_ACCEPTANCE),'qualification')
    return dict(path=str(path),identity=approval['identity'],acceptance=F3_ACCEPTANCE,
        descendants_accepted=False)

def verify(project,data_root,store,manifest_path=CATALOG):
    manifest=load_json(manifest_path)
    return dict(sources=verify_sources(project,manifest),inputs=verify_inputs(project,data_root,store,manifest),
        approved_output=verify_approved_output(store,manifest))
