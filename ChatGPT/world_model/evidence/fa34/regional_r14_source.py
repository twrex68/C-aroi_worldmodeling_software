"""Use F's signed numerical quality exclusions when choosing a working regional catalogue."""
import sys
from pathlib import Path
SOURCE=Path(__file__).resolve().parents[1]/'fa33'
sys.path.insert(0,str(SOURCE))
from world_model.safe_io import file_identity,load_json
from sites import STORE,dispatch
import batches
import lineage
from quality import FILE,BATCH

def withheld():
    meta=load_json(STORE/('releases/'+BATCH+'.json'))
    assert file_identity(STORE/FILE)==meta['files'][FILE]
    r=load_json(STORE/FILE);assert r['registry']==meta['summary']['registry']
    return {r['terrain']} if r['active_exclusion'] else set()

def install():
    blocked=withheld();base_resolve=lineage.active_products
    def accepted(records):
        result=base_resolve(records)
        removed=set(blocked)
        previous=-1
        while len(removed)!=previous:
            previous=len(removed)
            for rec in result.values():
                neighbours=[c.get('neighbour') for c in rec.get('seam_controls',{}).values()]+[rec.get('west')]
                if any(n in removed for n in neighbours):removed.add(rec['terrain'])
        return {k:v for k,v in result.items() if v['terrain'] not in removed}
    lineage.active_products=accepted
    def valid_catalogue(store,reg):
        for path in sorted((store/'restart/fjords/v5').glob('northern-*/installation.json'),key=lambda f:f.stat().st_mtime_ns,reverse=True):
            key=path.parent.name.split('-')[-1];manifest=store/f'releases/northern-fjords-v5-{key}.json'
            if not manifest.is_file():continue
            pub=load_json(manifest);ii=path.relative_to(store).as_posix()
            if pub['summary']['registry']!=reg:continue
            assert file_identity(path)==pub['files'][ii];note=load_json(path);q=note['queue']
            assert file_identity(store/q)==pub['files'][q];queue=load_json(store/q)
            if any(r['terrain'] in blocked for r in queue['completed']):continue
            assert file_identity(store/note['vrt'])==pub['files'][note['vrt']]
            return note,queue
        return None,None
    batches.verified_installation=valid_catalogue
    return accepted

def run(a):
    install()
    # Job name is supplied by the production supervisor and retained in its source manifest.
    kind=a.out.parent.name.split('_')[0]
    if kind=='regional':
        import regional
        regional.produce(a)
    elif kind=='check':
        import importlib.util
        spec=importlib.util.spec_from_file_location('approved_production_readback',SOURCE/'check.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.run(a)
    else:raise ValueError('Unsupported numerical worker')
if __name__=='__main__':
    dispatch(run)
