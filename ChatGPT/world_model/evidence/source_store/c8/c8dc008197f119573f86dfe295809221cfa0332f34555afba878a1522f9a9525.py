"""Measure actual initial driver grouping over known carried source support.

Unknown cells are holes in coverage, never claimed as held boundary terrain.
The local groups are lower bounds until actual pass preparation and closure.
"""
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read

PROFILE=PKG/'profiles/carrand_contact_driver_groups_v1.json'


def worker(report):
    cfg=load_json(PROFILE); driver=ROOT/cfg['inputs']['driver']['path']
    assert file_identity(driver)['sha256']==cfg['inputs']['driver']['sha256']
    rows=[read(cfg['inputs'][k]) for k in ('carried_1','carried_2')]
    box=[min(r['bbox'][0] for r in rows),max(r['bbox'][1] for r in rows),min(r['bbox'][2] for r in rows),max(r['bbox'][3] for r in rows)]
    shape=(box[1]-box[0],box[3]-box[2]); known=np.zeros(shape,bool)
    cls=np.zeros(shape,np.uint8); prot=np.ones(shape,bool); u=np.zeros(shape,np.float32); extra=np.zeros(shape,bool)
    lones=np.zeros(shape,np.int32); upl_group=np.zeros(shape,np.int32); pcol=np.zeros(shape,bool)
    for r in rows:
        b=r['bbox'];sl=(slice(b[0]-box[0],b[1]-box[0]),slice(b[2]-box[2],b[3]-box[2]))
        assert not known[sl].any();known[sl]=True
        assert file_identity(ROOT/r['payload']['path'])['sha256']==r['payload']['sha256']
        with np.load(ROOT/r['payload']['path'],allow_pickle=False) as f:
            cls[sl]=f['cls'];prot[sl]=f['protect'];u[sl]=f['u_shape'];extra[sl]=f['lem_extra']
            lones[sl]=f['lone_stamp_label'];upl_group[sl]=f['upl_group'];pcol[sl]=f['pass_col']
    tree=ast.parse(driver.read_text(encoding='utf-8'))
    names={'DOMAIN_CLS','GROUP_PX','BUFFER_PX','SMALL_PX','BUCKET_PX'}
    constants=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in names for t in n.targets)]
    domain=next(n for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='dom' for t in n.targets) and 'DOMAIN_CLS' in ast.unparse(n.value))
    func=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='make_tiles')
    env=dict(np=np,ndimage=ndimage,prot=prot,u=u,cls=cls,extra=extra)
    exec(compile(ast.Module(constants+[domain,func],[]),str(driver)+'[initial-groups-only]','exec'),env)
    dom=env['dom'];lab,tog,tiles=env['make_tiles'](dom,*shape)
    # A one-cell unknown frame also handles the outer edge of the union canvas.
    margin=ndimage.distance_transform_edt(np.pad(known,1))[1:-1,1:-1]
    target_rows=[]
    for label in (100,103,108):
        mask=(lones==label)&dom;groups=np.unique(lab[mask]);assert len(groups)==1 and groups[0]>0
        g=int(groups[0]);m=lab==g;yy,xx=np.nonzero(m)
        tile=tiles[int(tog[g])];tb=tile['bbox'];ts=(slice(tb[0],tb[1]),slice(tb[2],tb[3]))
        dist=float(margin[m].min()); group_ids=sorted(map(int,np.unique(upl_group[m])));
        touches=np.zeros(shape,bool);touches[m]=margin[m]<=2*env['GROUP_PX']+1
        target_rows.append(dict(lone=label,initial_local_group=g,initial_local_group_cells=int(m.sum()),
            initial_local_group_bbox=[int(yy.min()+box[0]),int(yy.max()+1+box[0]),int(xx.min()+box[2]),int(xx.max()+1+box[2])],
            minimum_distance_to_unknown_cells=dist,domain_cells_near_unknown=int(touches.sum()),
            group_can_connect_to_unknown=dist<=2*env['GROUP_PX']+1,full_held_buffer_inside_known=dist>env['BUFFER_PX'],
            local_tile_bbox=[tb[0]+box[0],tb[1]+box[0],tb[2]+box[2],tb[3]+box[2]],
            unknown_cells_inside_local_tile=int(np.count_nonzero(~known[ts])),upland_fit_groups_seen=group_ids,
            whole_upland_fit_groups_proven=False,actual_pass_preparation_applied=False,driver_ready=False))
    checks=dict(known_cells_equal_saved_cores=int(known.sum())==sum((r['bbox'][1]-r['bbox'][0])*(r['bbox'][3]-r['bbox'][2]) for r in rows),
        no_unknown_cell_treated_as_domain=not bool((dom&~known).any()),all_three_target_mountains_in_initial_groups=len(target_rows)==3)
    assert all(checks.values())
    dest=report.parent/'CARRAND_CONTACT_DRIVER_GROUPS_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],checks=checks,bbox=box,known_cells=int(known.sum()),
        initial_domain_cells=int(dom.sum()),initial_local_groups=int(lab.max()),initial_local_tiles=len(tiles),
        constants={k:env[k] for k in sorted(names)},targets=target_rows,
        held_pass_cells_in_known_support=int(np.count_nonzero(known&prot&np.isin(cls,[7,9])&~pcol)),
        scope='Actual D47 initial domain and grouping operator on the union of known source cores, before pass preparation. Groups are local lower bounds. No unknown cell becomes a physical boundary or final outlet; no driver tile ran. Complete pass, growth, fit and receiving-network support must be closed before execution.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))


if __name__=='__main__':
    roots=(Path(__file__).parent,ROOT/'v3_new_world/modeling/scripts');seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=next((r/(name.split('.')[0]+'.py') for r in roots if (r/(name.split('.')[0]+'.py')).exists()),None)
                if child is not None and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
