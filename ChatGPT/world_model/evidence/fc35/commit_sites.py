"""Commit only reopened native rasters endorsed by the matching numerical and visual records."""
import tempfile
from fjord_site import *
from batches import save_group,committed_indices
from faces import DIRECTIONS

def run(a):
    reg=declared.record()['registry_sha256'];root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    visual=load_json(HERE/'VISUAL.json')
    report=load_json(HERE/visual['readback'])
    assert report['registry']==reg and file_identity(HERE/visual['readback'])==visual['readback_identity']
    built=load_json(HERE/report['constructed']);rows={r['identity']['sha256']:r for r in built['products']}
    active,_,_=completed(reg)
    items=[];payload={}
    with tempfile.TemporaryDirectory(dir=a.work) as temp:
        work=Path(temp)
        for read in report['results']:
            sha=read['identity']['sha256']
            if sha not in visual['accepted']:continue
            assert read['numerical_pass'] and not read['failures'] and read['view']['identity']==read['identity']
            assert read['view']['rendered']==file_identity((HERE/visual['readback']).parent/read['view']['shaded_relief'])
            row=rows[sha].copy();rc=tuple(row['tile']);manifest=load_json(STORE/row.pop('staged_release'))
            current=active.get(rc,{});assert not current or current['terrain'] in (row['terrain'],row['prior_same_window'])
            for side,dy,dx in DIRECTIONS:
                owner=active.get((rc[0]+dy,rc[1]+dx))
                if owner:assert read['adjacent'].get(side)==owner['terrain']
            for k in ('terrain','ownership','candidate_restart'):
                path=row[k];assert file_identity(STORE/path)==manifest['files'][path]
                if k!='candidate_restart':payload[path]=(STORE/path,file_identity(STORE/path))
            restart=row.pop('candidate_restart').replace('restart.json','verified.json')
            row['specialist_readback']=read
            row['native_relief_inspection']=visual['accepted'][sha]
            doc=work/(read['tag']+'.json');save(doc,row);payload[restart]=(doc,file_identity(doc))
            items.append(row)
        assert len(items)==len(visual['accepted']) and items
        published=save_group(STORE,work,payload,items,reg,load_json(POLICY))
        batches=committed_indices(STORE,reg)
        for row in published:
            assert any(any(rec['terrain']==row['terrain'] and rec['release']==row['release'] and rec['identity']==row['identity'] for rec in batch['products']) for batch in batches)
    save(a.out/'PUBLISHED.json',dict(status='PASS',registry=reg,products=published,withheld=visual.get('withheld',{})))
if __name__=='__main__':dispatch(run)
