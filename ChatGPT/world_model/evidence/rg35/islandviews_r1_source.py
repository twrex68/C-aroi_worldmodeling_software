"""Publish georeferenced relief for individually inspected continuation islands."""
from pathlib import Path
from world_model.evidence.is35.catalogue import install
from world_model.evidence.wa33.common import dispatch
from world_model.safe_io import file_identity,load_json
HERE=Path(__file__).resolve().parent

def main(args):
    selected=load_json(HERE/'ISLAND_REVIEW.json')
    ids=selected['reviewed'];rows=[];sources={}
    for name in selected['numerical_checks']:
        path=HERE.parent/name;sources[name]=file_identity(path)
        report=load_json(path)
        if not rows:
            variant=report['variant'];reg=report['registry']
        assert report['variant']==variant and report['registry']==reg
        for site in report['sites']:
            if site['island'] in ids:rows.append(site)
    assert len(ids)==len(set(ids))==len(rows)
    install(args,dict(reviewed=ids,readback=selected['numerical_checks']),dict(sites=rows,variant=variant,registry=reg),sources)
if __name__=='__main__':dispatch(main)
