"""Freeze the full local producer source set before a manufactured workload."""
import importlib.metadata,json,shutil
from pathlib import Path
from world_model.safe_io import file_identity

def freeze(a):
    folder=a.root/'ChatGPT/world_model/evidence/ph115';target=a.out/'SOURCE';target.mkdir()
    identities={}
    for path in sorted(folder.glob('*.py')):
        shutil.copyfile(path,target/path.name)
        identities[path.name]=file_identity(target/path.name)
    versions={name:importlib.metadata.version(name) for name in ('landlab','numpy','scipy','numba')}
    record=dict(sources=identities,versions=versions,
        registry=file_identity(a.root/'ChatGPT/world_model/obligations/REGISTRY.json'),
        world_data_read=False,terrain_accepted=False)
    (a.out/'PROVENANCE.json').write_text(json.dumps(record,indent=2)+'\n')
    return record
