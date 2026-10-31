"""Saved-input survey extending bed_full_contacts_20261030, no terrain execution.
REUSE CHECK: inspected installed seam7/glacial10/F11, runner35 contracts,
CODE_INTEGRATION_RECORD_2026-10-19 and bed_full_contacts. Reuse installed
component/geometry/ice-source definitions; pilot seam8/glacial15 are uninstalled
reference candidates and cannot be imported as a second pipeline.
"""
import hashlib,json,os,time,sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import l3_glacial_v10 as G
import cearoi_s12_sheet_geom_v1 as SG
root=Path(__file__).resolve().parents[4];rf=root/'v3_new_world/modeling/intermediates/rf1';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';start=time.perf_counter()
if '--diagnose-plains' in sys.argv:
    import argparse
    import l3_source_support_v2 as SOURCE
    ap=argparse.ArgumentParser();ap.add_argument('--diagnose-plains',action='store_true');ap.add_argument('--contract',required=True);ap.add_argument('--receipt-dir',required=True);args=ap.parse_args()
    cfg=json.loads(Path(args.contract).read_text());row=cfg['stages'][0];cmd=row['command'];out=Path(args.receipt_dir);assert not out.exists()
    current=np.load(row['height_output'],mmap_mode='r');before=np.load(row['before'],mmap_mode='r');slug=cfg['slug']
    with np.load(Path(cmd[cmd.index('--field')+1])/f'{slug}_uplift_field.npz') as f:
        cls=f['source_cls'];wet=f['source_selected_water']|np.isin(cls,(0,1,2))|(f['source_lake_id']>0)
        reference=SOURCE.reference_from_field(f,np.s_[:,:],np.load(rf/cfg['partition']/f'{slug}_elev_feathered.npy',mmap_mode='r'))
        controls={k:f[k] for k in ('protect','source_fixed_bank','source_valley_active','source_water_island','outlets')}
        minimum=f['source_minimum_land_height_m'];source=f['z_start'];ceiling=f['ceiling'];upl=f['upl_type']
    threshold=np.minimum(reference,0)-.001;bad=~wet&(cls!=10)&(current<threshold);oldbad=~wet&(cls!=10)&(before<threshold)
    yy,xx=np.where(bad);rows=[]
    for y,x in zip(yy[:100],xx[:100]):rows.append(dict(y=int(y),x=int(x),cls=int(cls[y,x]),before=float(before[y,x]),after=float(current[y,x]),reference=float(reference[y,x]),source=float(source[y,x]),minimum=float(minimum[y,x]) if np.isfinite(minimum[y,x]) else None,**{k:bool(v[y,x]) for k,v in controls.items()}))
    stages={}
    for name,p in [('prepared',rf/'mountain_lem_20261030_lone225_carve_v63_lp/lp_lem_start.npy'),('raw',rf/'mountain_lem_20261030_lone225_carve_v63_lp/lp_lem_raw.npy'),('fitted',rf/'mountain_lem_20261030_lone225_carve_v63_lp/lp_lem.npy'),('accepted',rf/'drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy'),('seam',Path(cmd[cmd.index('--lem')+1])/f'{slug}_lem.npy'),('glacial',Path(row['before']))]:
        q=np.load(p,mmap_mode='r');bb=~wet&(cls!=10)&(q<threshold)
        stages[name]=dict(total_bad=int(bb.sum()),same_bad_cells=int((bb&bad).sum()),bad_min_m=float(q[bad].min()),bad_max_m=float(q[bad].max()))
    below,n=nd.label(current<=0,np.ones((3,3),bool));sea_ids=np.unique(below[np.isin(cls,(0,1))]);sea_ids=sea_ids[sea_ids>0]
    connected=np.isin(below,sea_ids);components=[]
    for label in np.unique(below[bad]):
        sel=bad&(below==label);ys,xs=np.where(sel)
        components.append(dict(label=int(label),bad_cells=int(sel.sum()),bbox=[int(ys.min()),int(xs.min()),int(ys.max()+1),int(xs.max()+1)],min_m=float(current[sel].min()),subsea_connected_to_marine=bool(label in sea_ids)))
    with np.load(rf/f'l8_routing_20260924_v16_p2d_{slug}'/f'{slug}_l8.npz') as l8:dest=l8['dest_kind'][bad]
    domain=np.load(Path(cmd[cmd.index('--lem')+1])/f'{slug}_lem_domain.npy',mmap_mode='r')
    prepared=np.load(rf/'mountain_lem_20261030_lone225_carve_v63_lp/lp_lem_start.npy',mmap_mode='r')
    fitted=np.load(rf/'mountain_lem_20261030_lone225_carve_v63_lp/lp_lem.npy',mmap_mode='r')
    ftp=domain&np.isin(upl,(1,2))&~controls['protect']&~nd.binary_dilation(cls==5,iterations=3)&~np.isin(cls,(7,9))
    floor=np.minimum(np.minimum(prepared,1.),np.where(np.isfinite(ceiling),ceiling,np.inf))
    needs_floor=ftp&(fitted<floor);yyf,xxf=np.where(needs_floor)
    bound_proposal=dict(cells=int(needs_floor.sum()),bbox=[int(yyf.min()),int(xxf.min()),int(yyf.max()+1),int(xxf.max()+1)],
        max_raise_m=float((floor-fitted)[needs_floor].max()),selected_water_cells=int((wet&needs_floor).sum()),
        controls={k:int((v&needs_floor).sum()) for k,v in controls.items()},lone225_context_cells=int(needs_floor[3714:3786,3691:3785].sum()),
        bad_cells_in_fit_scope=int((bad&ftp).sum()),rule='Reapply the existing pre-fit min(prepared_start,1m,finite_ceiling) lower bound after texture-preserving fit; no new level choice, no array written')
    result=dict(bad_cells=int(bad.sum()),incoming_bad_cells=int(oldbad.sum()),new_bad_cells=int((bad&~oldbad).sum()),changed_bad_cells=int((bad&(current!=before)).sum()),
        bad_source_ceiling_min_max=[float(ceiling[bad].min()),float(ceiling[bad].max())],bad_domain_cells=int((bad&domain).sum()),bad_at_ceiling=int(np.count_nonzero(current[bad]==ceiling[bad])),
        bad_l8_destination_kinds={int(k):int(v) for k,v in zip(*np.unique(dest,return_counts=True))},
        proposed_existing_bound=bound_proposal,
        origin_stages=stages,subsea_components=components,marine_connected_bad=int((connected&bad).sum()),
        bad_by_class={int(k):int(v) for k,v in zip(*np.unique(cls[bad],return_counts=True))},examples=rows,seconds=time.perf_counter()-start,
        provenance_issue='Tracker v2 snapshots top-level generations only; precreated owner bundle hides nested generation. Producer log and ledger retain zero exit; no PROVENANCE was written and no COMPLETE exists.')
    out.mkdir()
    with (out/'DIAGNOSIS.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(result));raise SystemExit(0)
if '--final-native-hydrology' in sys.argv:
    # Extend existing source survey and actual-height E4 descent checks. Full
    # sheet support avoids treating a crop boundary as a proved downstream outlet.
    # Water adjacency is a physical-preservation graph, not a hydraulic solver.
    import argparse,gc
    import cearoi_erosion_v4 as E4
    import s13_complete_v5 as COMPLETE
    ap=argparse.ArgumentParser();ap.add_argument('--final-native-hydrology',action='store_true')
    ap.add_argument('--contract',required=True);ap.add_argument('--receipt-dir',required=True)
    ap.add_argument('--regression-reference');ap.add_argument('--spill-point',nargs=2,type=int)
    args=ap.parse_args();cfg=json.loads(Path(args.contract).read_text(encoding='utf8'));out=Path(args.receipt_dir);assert not out.exists()
    trace_sources=[];repair_traces={};spill_screens=[]
    if args.regression_reference:
        prior=json.loads(Path(args.regression_reference).read_text(encoding='utf8'))
        trace_sources=[r['source_yx'] for r in prior['stages'][0]['traces']]
    def digest(path):
        h=hashlib.sha256()
        with Path(path).open('rb') as f:
            for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
        return h.hexdigest()
    rows=cfg['stages'];slug=cfg['slug'];heights=Path(next(r for r in rows if r['stage']=='final_integrity')['height_output'])
    plains=next(r for r in rows if r['stage']=='stageF')
    predecessor=Path(plains['before']);field=Path(plains['command'][plains['command'].index('--field')+1])/f'{slug}_uplift_field.npz'
    for group in ('frozen_inputs','frozen_code'):
        for rel,expected in cfg[group].items():assert digest(root/rel)==expected,(group,rel)
    for row in rows:
        folder=Path(row['command'][row['command'].index('--out')+1]);rec=json.loads((folder/'COMPLETE.json').read_text())
        ok,reasons=COMPLETE.validate_complete(folder,rec['input_hashes'],rec['code_hashes']);assert ok,reasons
        assert json.loads((folder/'READBACK.json').read_text())['passed']
    z=np.load(heights,mmap_mode='r');old=np.load(predecessor,mmap_mode='r');H,W=z.shape
    with np.load(field) as f:
        cls=f['source_cls'];lake=f['source_lake_id'];wet=f['source_selected_water'];valley=f['source_valley_active'];outlets=f['outlets'];bank=f['source_fixed_bank']
        water=wet|np.isin(cls,(0,1,2))|(lake>0);ids=f['source_water_feature_id'];body=f['source_water_body_code'];physical_surface=f['source_water_surface_m'];bed=f['source_water_bed_m'];depth=f['source_water_depth_m'];working=f['z_start'];reference=f['source_reference_m']
    dry_bad=~water&(cls!=10)&(z<np.minimum(reference,0)-.001)
    gates=dict(frozen_inputs_code_exact=True,all_stages_saved_readback=True,source_water_exact=bool(np.array_equal(z[wet],working[wet])),
        final_land_above_sea=bool(not dry_bad.any()),
        source_valleys_exact=bool(np.array_equal(z[valley],old[valley])),source_outlets_exact=bool(np.array_equal(z[outlets],old[outlets])),
        source_banks_exact=bool(np.array_equal(z[bank],old[bank])),physical_datum=bool(np.allclose(physical_surface[wet]-bed[wet],depth[wet],atol=1e-6,rtol=0)))
    # Full native selected-water connected components and every touching feature
    # pair; independent of filled land routing, with actual float64 water levels.
    components,n=nd.label(wet,np.ones((3,3),bool));features=[]
    # Group selected cells once; never scan the whole sheet per feature.
    wet_index=np.flatnonzero(wet);feature_order=np.lexsort((ids.ravel()[wet_index],body.ravel()[wet_index]));ordered=wet_index[feature_order];ordered_ids=ids.ravel()[ordered];ordered_body=body.ravel()[ordered]
    breaks=np.r_[0,np.flatnonzero((ordered_ids[1:]!=ordered_ids[:-1])|(ordered_body[1:]!=ordered_body[:-1]))+1,len(ordered)]
    for lo,hi in zip(breaks[:-1],breaks[1:]):
        take=ordered[lo:hi];yy,xx=np.divmod(take,W);code=ordered_ids[lo]
        features.append(dict(body_code=int(ordered_body[lo]),feature_id=int(code),cells=int(hi-lo),bbox=[int(yy.min()),int(xx.min()),int(yy.max()+1),int(xx.max()+1)],
            components=np.unique(components.ravel()[take]).tolist(),source_lake_ids=np.unique(lake.ravel()[take]).tolist(),
            surface_min_max_m=[float(physical_surface.ravel()[take].min()),float(physical_surface.ravel()[take].max())],
            height_unchanged=bool(np.array_equal(z.ravel()[take],old.ravel()[take]))))
    del wet_index,feature_order,ordered,ordered_ids,ordered_body
    gates['physical_feature_coverage']=sum(r['cells'] for r in features)==int(wet.sum())
    graph={};interface_count=0
    for dy,dx in ((0,1),(1,-1),(1,0),(1,1)):
        sa=np.s_[max(0,-dy):H-max(0,dy),max(0,-dx):W-max(0,dx)]
        sb=np.s_[max(0,dy):H-max(0,-dy),max(0,dx):W-max(0,-dx)]
        m=wet[sa]&wet[sb]&((ids[sa]!=ids[sb])|(body[sa]!=body[sb]));interface_count+=int(m.sum());aa=ids[sa][m];bb=ids[sb][m];ba=body[sa][m];bbd=body[sb][m];delta=physical_surface[sb][m]-physical_surface[sa][m]
        first=(ba<bbd)|((ba==bbd)&(aa<=bb))
        pairs=np.stack([np.where(first,ba,bbd),np.where(first,aa,bb),np.where(first,bbd,ba),np.where(first,bb,aa)],axis=1);delta=np.where(first,delta,-delta)
        order=np.lexsort(tuple(pairs[:,j] for j in (3,2,1,0)));sorted_pairs=pairs[order]
        breaks=np.r_[0,np.flatnonzero(np.any(sorted_pairs[1:]!=sorted_pairs[:-1],axis=1))+1,len(order)]
        for lo,hi in zip(breaks[:-1],breaks[1:]):
            if lo==hi:continue
            take=order[lo:hi];key=tuple(map(int,sorted_pairs[lo]));v=graph.setdefault(key,dict(cells=0,min_delta_m=float('inf'),max_delta_m=-float('inf')))
            v['cells']+=int(hi-lo);v['min_delta_m']=min(v['min_delta_m'],float(delta[take].min()));v['max_delta_m']=max(v['max_delta_m'],float(delta[take].max()))
    gates['physical_adjacency_coverage']=sum(r['cells'] for r in graph.values())==interface_count
    del components,ids,body,physical_surface,bed,depth,working,bank,reference,dry_bad;gc.collect()
    geo=SG.sheet_geom(slug,H,W);gm=geo.geom_grid(np.arange(H),np.arange(W));metric=[np.ascontiguousarray(gm[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')];del gm
    edge=np.zeros(z.shape,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True;seeds=water|edge
    # Sanctioned endorheic identity stays separate from accidental raw sinks.
    basin=np.load(heights.parent/f'{slug}_integrity_basins.npy',mmap_mode='r');sanction=np.isin(basin,(1,2))
    masks={'prescribed_dry_valley':valley&~water,'prescribed_dry_outlet':outlets&~water,'all_dry_land':~water}
    terms={};descent=[];prescribed_endpoints={}
    prescribed_flat=np.flatnonzero((masks['prescribed_dry_valley']|masks['prescribed_dry_outlet']).ravel())
    for name,height in [('incoming_glacial',old),('final',z)]:
        recv,dist=E4.steepest_receivers(np.asarray(height,dtype=np.float64).ravel(),seeds,*metric,H,W,False);del dist
        traced=[]
        for sy,sx in trace_sources:
            cur=sy*W+sx;path=[]
            for _ in range(H*W):
                yy,xx=divmod(cur,W);path.append([int(yy),int(xx),float(height[yy,xx])]);nxt=int(recv[cur])
                if nxt<0:break
                cur=nxt
            else:raise AssertionError('Repair trace did not terminate')
            traced.append(dict(source_yx=[sy,sx],terminal_yx=[int(yy),int(xx)],terminal_water=bool(water[yy,xx]),path=path))
        repair_traces[name]=traced
        end=np.where(recv<0,np.arange(H*W,dtype=np.int32),recv);del recv
        for _ in range(32):
            nxt=end[end]
            if np.array_equal(nxt,end):break
            end=nxt
        else:raise AssertionError('Raw descent closure failed')
        classes=np.where(water.ravel()[end],1,np.where(edge.ravel()[end],2,np.where(sanction.ravel()[end],3,np.where(basin.ravel()[end]==3,5,4)))).astype(np.uint8)
        prescribed_endpoints[name]=end[prescribed_flat].copy()
        terms[name]=classes
        summaries={}
        for label,mask in masks.items():
            counts=np.bincount(classes[mask.ravel()],minlength=6)
            summaries[label]=dict(cells=int(mask.sum()),water=int(counts[1]),sheet_edge_unproven=int(counts[2]),sanctioned_basin=int(counts[3]),raw_sink_or_flat=int(counts[4]),final_integrity_unresolved_basin=int(counts[5]))
        descent.append(dict(surface=name,groups=summaries));del end,nxt
    regression=(terms['incoming_glacial']==1)&(terms['final']>=4)
    raw_regression={label:int((regression&mask.ravel()).sum()) for label,mask in masks.items()}
    e0=prescribed_endpoints['incoming_glacial'];e1=prescribed_endpoints['final'];connected=water.ravel()[e0]
    with np.load(field) as f:
        bid=f['source_water_body_code'].ravel();fid=f['source_water_feature_id'].ravel()
    same=water.ravel()[e1]&(bid[e0]==bid[e1])&(fid[e0]==fid[e1]);del bid,fid
    gates['prescribed_receiving_water_preserved']=bool(np.all(same[connected]))
    gates['flagged_approaches_reconnected']=all(r['terminal_water'] for r in repair_traces['final'])
    receiving_identity=dict(initially_connected=int(connected.sum()),regressions=int(np.count_nonzero(connected&~same)))
    prescribed_examples=[]
    for j in np.flatnonzero(regression[prescribed_flat])[:40]:
        p=int(prescribed_flat[j]);end=int(prescribed_endpoints['final'][j]);oldend=int(prescribed_endpoints['incoming_glacial'][j])
        prescribed_examples.append(dict(source_yx=list(map(int,divmod(p,W))),incoming_terminal_yx=list(map(int,divmod(oldend,W))),final_terminal_yx=list(map(int,divmod(end,W))),final_integrity_basin_code=int(basin.ravel()[end])))
    # Contextualize the seam's retained existing-basin deepening screen against
    # the accepted carving, with complete local components and source contacts.
    import l3_mountain_lem_v62 as D
    accepted=np.load(cfg['stages'][0]['before'],mmap_mode='r');local_screens=[]
    y0,x0,y1,x1=cfg['subject_bbox'];ty,tx=cfg['subject_point']
    subject=np.s_[y0:y1,x0:x1];subject_mask=cls[subject]==5
    source_audit=json.loads((ev/'bed_full_contacts_20261030.json').read_text())
    source_row=next(r for r in source_audit['rows'] if r['bbox']==cfg['subject_bbox'])
    assert int(subject_mask.sum())==source_row['full_footprint_cells']
    subject_delta=z[subject][subject_mask]-accepted[subject][subject_mask]
    subject_change=dict(source_label=source_row['lone'],bbox=cfg['subject_bbox'],complete_cells=int(subject_mask.sum()),changed_cells=int(np.count_nonzero(subject_delta)),max_raise_m=float(subject_delta.max()),max_lower_m=float(subject_delta.min()))
    for pad in (48,96,128):
        a,b,c,d=y0-pad,x0-pad,y1+pad,x1+pad;ss=np.s_[a:c,b:d]
        za=np.asarray(accepted[ss],float);zf=np.asarray(z[ss],float)
        da=D._fill_from_edge(za,np.ones(za.shape,bool))-za;df=D._fill_from_edge(zf,np.ones(zf.shape,bool))-zf
        if args.spill_point:
            sy,sx=args.spill_point;iy0,ix0=sy-a,sx-b
            assert 0<=iy0<za.shape[0] and 0<=ix0<za.shape[1]
            spill_screens.append(dict(pad_cells=pad,yx=[sy,sx],incoming_closure_m=float(da[iy0,ix0]),final_closure_m=float(df[iy0,ix0]),floor_change_m=float(zf[iy0,ix0]-za[iy0,ix0])))
        delta=df-da;iy,ix=np.unravel_index(np.argmax(delta),delta.shape)
        labels,_=nd.label(df>.01,np.ones((3,3),bool));label=int(labels[iy,ix]);component=(labels==label) if label else np.zeros(labels.shape,bool)
        cy,cx=np.where(component);touch=bool(component[[0,-1]].any() or component[:,[0,-1]].any())
        local_screens.append(dict(pad_cells=pad,at_yx=[int(a+iy),int(b+ix)],max_extra_closed_depth_m=float(delta[iy,ix]),
            accepted_closed_depth_m=float(da[iy,ix]),final_closed_depth_m=float(df[iy,ix]),height_change_m=float(zf[iy,ix]-za[iy,ix]),
            component_cells=int(component.sum()),component_touches_context_edge=touch,
            component_bbox=[int(a+cy.min()),int(b+cx.min()),int(a+cy.max()+1),int(b+cx.max()+1)] if label else None,
            source_water_contact_cells=int((component&water[ss]).sum()),source_valley_contact_cells=int((component&valley[ss]).sum()),
            source_outlet_contact_cells=int((component&outlets[ss]).sum()),accepted_outlet_closure_m=float(df[ty-a,tx-b])))
    # A raw D8 flat is a screen; positive regressions need contextual tracing and
    # cannot be renamed a certified hydrologic blockage without that evidence.
    qa=json.loads((Path(rows[-1]['command'][rows[-1]['command'].index('--out')+1])/'routing_qa.json').read_text())
    integrity=json.loads((heights.parent/'integrity.json').read_text())
    gates['target_spill_not_deepened']=all(r['final_closure_m']<=r['incoming_closure_m']+.5 for r in spill_screens)
    gates['accepted_outlet_open']=all(r['accepted_outlet_closure_m']<.01 for r in local_screens)
    result=dict(receiving_identity=receiving_identity,repair_traces=repair_traces,spill_screens=spill_screens,passed=all(gates.values()),gates=gates,final_sha256=digest(heights),field_sha256=digest(field),checker_sha256=digest(Path(__file__)),contract_sha256=digest(Path(args.contract)),
        selected_water_components=int(n),physical_features=features,physical_adjacency=[dict(features=[dict(body_code=k[0],feature_id=k[1]),dict(body_code=k[2],feature_id=k[3])],**v) for k,v in sorted(graph.items())],
        raw_full_sheet_descent=descent,new_raw_sink_or_flat_screens=raw_regression,prescribed_regression_examples=prescribed_examples,accepted_subject_change=subject_change,local_existing_basin_screens=local_screens,integrity_residuals=integrity['after'],
        conditioned_network={k:qa[k] for k in ('conditioning','agreement','long_profiles')},
        limitation='Physical graph and exact preservation of source water/valleys/outlets; raw D8 flats and sheet edges are unresolved screens. Conditioned connectivity is separate. P3 authored branching and complete lake/river hydraulics are not certified.',seconds=time.perf_counter()-start)
    out.mkdir()
    with (out/'READBACK.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps({k:v for k,v in result.items() if k not in ('physical_features','physical_adjacency','conditioned_network')}));raise SystemExit(0 if result['passed'] else 1)
if '--qualify-downstream-consumers' in sys.argv:
    # Extend the existing interface qualification; no production terrain writes.
    import ast,importlib,argparse
    out=Path(sys.argv[sys.argv.index('--receipt-dir')+1]);assert not out.exists();out.mkdir()
    receipt=out/'READBACK.json';records=[]
    pairs=[('l3_glacial_v10','l3_glacial_v12'),('l3_plains_stage_v11','l3_plains_stage_v12'),
           ('l3_mountain_interiors_v11','l3_mountain_interiors_v12'),('l3_drainage_integrity_v7','l3_drainage_integrity_v8'),
           ('l3_spike_grade_v1','l3_spike_grade_v2'),('l3_sea_cliff_collapse_v1','l3_sea_cliff_collapse_v2'),
           ('c1_terrain_routing_qa_v4','c1_terrain_routing_qa_v5')]
    allowed={'main','interior_floor','raise_interior_lakes','pass_plains','basin_outlets','coastal_classes'}
    for old,new in pairs:
        ps=[Path(__file__).parents[1]/(s+'.py') for s in (old,new)]
        trees=[ast.parse(p.read_text(encoding='utf8')) for p in ps]
        fs=[{n.name:ast.dump(n,include_attributes=False) for n in tr.body if isinstance(n,ast.FunctionDef)} for tr in trees]
        changed=[n for n in fs[0] if fs[0][n]!=fs[1].get(n)]
        assert set(changed)<=allowed,(new,changed)
        records.append(dict(parent=old,producer=new,sha256=hashlib.sha256(ps[1].read_bytes()).hexdigest(),changed_functions=changed,other_functions_ast_identical=True))
    import l3_mountain_interiors_v11 as IP,l3_mountain_interiors_v12 as IN
    class Captured(Exception):pass
    original=argparse.ArgumentParser.parse_args
    def capture(self,*args,**kwargs):
        ns=original(self,['--slug','lp','--heights','unused','--partition','unused','--field','unused','--out','unused'])
        raise Captured(ns)
    argparse.ArgumentParser.parse_args=capture
    try:
        try:IN.main()
        except Captured as e:args=e.args[0]
    finally:argparse.ArgumentParser.parse_args=original
    args.pass_flank_min=0;args.pass_open_grade=.05;args.stable_seed=True
    shape=(80,80);z=np.full(shape,500.,np.float32);cls=np.full(shape,int(IN.PASS_CLS[0]),np.uint8)
    mtn=np.zeros(shape,bool);mtn[:,:15]=True;mtn[:,65:]=True;z[mtn]=4500.;cls[mtn]=IN.RANGE
    land=np.ones(shape,bool);area=np.full(shape,4.)
    zp,_=IP.pass_plains(z,cls,land,mtn,area,2.,args,{},np.random.default_rng(31))
    zn,_=IN.pass_plains(z,cls,land,mtn,area,2.,args,{},np.random.default_rng(31))
    assert np.array_equal(zp,zn) and np.any(zn!=z)
    args._native_held=np.zeros(shape,bool);args._native_held[40,15:65]=True
    args._native_minimum=np.full(shape,-np.inf);args._native_minimum[41,40]=550.
    active,_=IN.pass_plains(z,cls,land,mtn,area,2.,args,{},np.random.default_rng(31))
    assert np.array_equal(active[args._native_held],z[args._native_held]) and active[41,40]>=550.
    import l3_sea_cliff_collapse_v1 as CP,l3_sea_cliff_collapse_v2 as CN
    c=np.full((33,33),12,np.uint8);c[:,0]=0;l=np.zeros(c.shape,np.int32);zz=np.full(c.shape,600.,np.float32);zz[:,0]=0
    old=CP.coastal_classes(c,l,zz);null=CN.coastal_classes(c,l,zz)
    assert np.array_equal(old[0],null[0])
    for k in old[1]:
        for a,b in zip(old[1][k],null[1][k]):assert (a is None and b is None) or np.array_equal(a,b)
    wet=np.zeros(c.shape,bool);wet[10:20,16]=True
    active_classes=CN.coastal_classes(c,l,zz,wet)
    assert not (active_classes[0]&wet).any() and active_classes[1]['channel'][0].any()
    import l3_source_support_v15 as NS
    height=np.load(rf/'drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy',mmap_mode='r')
    with np.load(rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz') as f:
        native=NS.native_downstream_field(f,np.s_[:,:],height)
        source=NS.check_native_downstream(native,height,height)
        assert native['summary']['explicit_water_outside_class_pool']==2673
    result=dict(passed=True,producer_checks=records,pass_null_bit_exact=True,pass_case_changed_cells=int(np.count_nonzero(zn!=z)),
        pass_held_and_minimum=True,coastal_null_bit_exact=True,explicit_flow_is_channel_not_lake=True,
        full_source=source,source_summary=native['summary'],seconds=time.perf_counter()-start,
        limitation='Interface/kernel qualification only; every full saved stage still requires independent source/outlet/provenance readback. No final network or morphology certificate.')
    with receipt.open('x',encoding='utf8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(result));raise SystemExit(0)
receipt=ev/('input_descent_qualification_20261030/READBACK.json' if '--qualify-input-descent' in sys.argv else 'native_floor_qualification_20261030/READBACK.json' if '--qualify-native-floor' in sys.argv else 'native_downstream_qualification_20261030/READBACK.json' if '--qualify-native-seam' in sys.argv else 'downstream_native_interfaces_20261030.json' if '--native-interfaces' in sys.argv else 'stage_d_downstream_survey_20261030.json');assert not receipt.exists()
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()
if '--qualify-input-descent' in sys.argv:
    if '--receipt-dir' in sys.argv:receipt=Path(sys.argv[sys.argv.index('--receipt-dir')+1])/'READBACK.json'
    receipt.parent.mkdir(exist_ok=False)
    sys.stderr=(receipt.parent/'diagnostic.log').open('x',encoding='utf8',buffering=1)
    import l3_seam_grade_v9 as P
    import l3_seam_grade_v10 as N
    if '--repair-producer' in sys.argv:
        import importlib
        N=importlib.import_module(sys.argv[sys.argv.index('--repair-producer')+1])
    import l3_mountain_lem_v62 as D
    tests=[]
    for level,nxt in ((548.636962890625,548.635131835938),(100.,100.),(100.,101.),(100.,99.),(100.,99.99999)):
        legacy=N.input_descent_level(level,nxt,False);active=N.input_descent_level(level,nxt,True)
        assert legacy==level-.01
        assert active<level and (active>=nxt if nxt<level else active<nxt)
        tests.append(dict(level=level,input_next=nxt,legacy=legacy,active=active))
    box=[3535,3209,5082,4032];y0,x0,y1,x1=box;sw=np.s_[y0:y1,x0:x1]
    lem=rf/'mountain_lem_20261030_lone225_carve_v63_lp';seam=rf/'seam_grade_20261030_native_downstream_v9_lp'
    with np.load(rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz') as f:
        cls=f['source_cls'][sw];water=np.isin(cls,(0,1,2,3))|(f['source_lake_id'][sw]>0)|f['source_selected_water'][sw]
        frozen=water|np.isin(cls,(5,7,9))
        for key in ('protect','outlets','canyon_trunk','source_water_island','source_fixed_bank','source_valley_active'):frozen|=f[key][sw]
        dom=np.load(lem/'lp_lem_domain.npy',mmap_mode='r')[sw]
        frozen|=(f['u_shape'][sw]>0)&(np.isin(cls,(4,5,6,11))|f['lem_extra'][sw])&~dom
        minimum=f['source_minimum_land_height_m'][sw];ceil=f['ceiling'][sw]
    with np.load(lem/'pass_frame_v19.npz') as f:frozen|=f['crest'][sw]|f['released'][sw]
    with np.load(lem/'pass_ramp_v24.npz') as f:q=f['fill'][sw];frozen|=np.isfinite(q)&(q!=0)
    zi=np.array(np.load(rf/'drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy',mmap_mode='r')[sw])
    zo=np.array(np.load(seam/'lp_lem.npy',mmap_mode='r')[sw]);changed=zo!=zi
    # The output surface is the effective upper bound of this read-only repair test.
    # No accepted height may be newly raised by this qualification.
    ceil=np.maximum(ceil,zo);dy,dx=SG.sheet_geom('lp').mean_step_km()
    a=zo.copy();b=zo.copy();args=(zi,changed,water,frozen,ceil,dy,dx)
    ra=P.repair_drainage(a,*args,minimum=minimum);rb=N.repair_drainage(b,*args,minimum=minimum)
    assert np.array_equal(a,b) and ra==rb
    q=zo.copy();rows=[]
    for k in range(8):
        current=N.repair_drainage(q,zi,q!=zi,water,frozen,ceil,dy,dx,pass_no=k+1,minimum=minimum,input_descent=True)
        for row in current:row['pass']=k+1
        rows+=current
        if sum(row['new_basins'] for row in current)==0:break
    seeds=water.copy();seeds[[0,-1]]=True;seeds[:,[0,-1]]=True
    labs,new,filled,_=N._new_basins(zi,q,seeds)
    blocked=[]
    fi=N.E5.fill_epsilon(zi.astype(float),seeds,1e-4,np.ones(8),False).reshape(zi.shape)
    rec=N.d8_receivers(fi,dy,dx).ravel()
    for j in new:
        cells=np.flatnonzero(labs.ravel()==j);cur=int(cells[np.argmin(q.ravel()[cells])]);lev=float(q.flat[cur]);initial=cur
        for counter in range(20000):
            nxt=int(rec[cur])
            if nxt<0:break
            lev=N.input_descent_level(lev,float(zi.flat[nxt]),True)
            if q.flat[nxt]>lev:
                if q.flat[nxt]!=zi.flat[nxt] and not frozen.flat[nxt] and zi.flat[nxt]<=lev:pass
                else:
                    blocked.append(dict(basin=int(j),cells=len(cells),start_yx=[int(initial//q.shape[1]+y0),int(initial%q.shape[1]+x0)],at_yx=[int(nxt//q.shape[1]+y0),int(nxt%q.shape[1]+x0)],steps=counter,level=lev,input_m=float(zi.flat[nxt]),output_m=float(q.flat[nxt]),frozen=bool(frozen.flat[nxt])));break
            else:lev=float(q.flat[nxt])
            cur=nxt
    depth=D._fill_from_edge(q.astype(float),np.ones(q.shape,bool))-q
    closure=float(depth[3754-y0,3724-x0])
    assert np.array_equal(q[frozen],zo[frozen]) and not np.any(q<minimum) and np.isfinite(q).all()
    result=dict(passed=closure<.01,seconds=time.perf_counter()-start,bbox=box,unit_cases=tests,null_kernel_byte_exact=True,held_exact=True,minimum_preserved=True,
        accepted_outlet_closure_m=closure,new_basins_after=len(new),changed_cells=int((q!=zo).sum()),repair_rows=rows,blockers=blocked,code_sha256=sha(Path(N.__file__)),producer=Path(N.__file__).name,
        limitation='In-memory qualification on complete reported seam zone, no terrain published. Full producer and independent readback still required.')
    with receipt.open('x',encoding='utf8') as stream:json.dump(result,stream,indent=2);stream.flush();os.fsync(stream.fileno())
    print(json.dumps(result));raise SystemExit(0 if result['passed'] else 1)
if '--qualify-native-floor' in sys.argv:
    import ast
    import l3_seam_grade_v8 as P
    import l3_seam_grade_v9 as N
    scripts=root/'v3_new_world/modeling/scripts'
    functions=lambda path:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(path.read_text(encoding='utf8')).body if isinstance(n,ast.FunctionDef)}
    old=functions(scripts/'l3_seam_grade_v8.py');new=functions(scripts/'l3_seam_grade_v9.py')
    assert old.keys()==new.keys() and all(old[k]==new[k] for k in old if k not in ('main','repair_drainage'))
    with np.load(rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz') as f:
        minimum=f['source_minimum_land_height_m'];held=f['protect']|f['outlets']|f['source_fixed_bank']|f['source_valley_active'];cls=f['source_cls'];wet=f['source_selected_water']|(f['source_lake_id']>0)|np.isin(cls,(0,1,2,3));ceil=f['ceiling']
    candidates=np.isfinite(minimum)&~held&~wet;y,x=map(int,np.argwhere(candidates)[0]);pad=48
    ss=np.s_[max(0,y-pad):y+pad+1,max(0,x-pad):x+pad+1];base=np.array(np.load(rf/'drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy',mmap_mode='r')[ss]);floor=minimum[ss];frozen=held[ss];water=wet[ss]
    cy,cx=y-ss[0].start,x-ss[1].start;changed=np.zeros(base.shape,bool);changed[max(0,cy-3):cy+4,max(0,cx-3):cx+4]=True;changed&=~frozen&~water
    trial=base.copy();trial[changed]+=20;assert changed.any()
    args=(base,changed,water,frozen,ceil[ss],2.246,1.843)
    a=trial.copy();b=trial.copy();ra=P.repair_drainage(a,*args);rb=N.repair_drainage(b,*args)
    assert ra==rb and np.array_equal(a,b)
    trial[cy,cx]=floor[cy,cx]-10;assert trial[cy,cx]<floor[cy,cx]
    constrained=np.maximum(trial,floor).astype(np.float32);N.repair_drainage(constrained,*args,minimum=floor)
    assert not np.any(constrained<floor) and np.array_equal(constrained[frozen],base[frozen])
    result=dict(passed=True,seconds=time.perf_counter()-start,real_source_center_yx=[y,x],context_shape=list(base.shape),
        disabled_floor_kernel_byte_exact=True,active_lower_bound_and_held_checks=True,fixture_perturbations_m=[20,-10],
        other_scientific_functions_ast_exact=True,code_sha256=sha(scripts/'l3_seam_grade_v9.py'),
        limitation='Perturbed actual shore context exercises the existing kernel; no terrain publication or catchment/morphology claim.')
    receipt.parent.mkdir()
    with receipt.open('x',encoding='utf8') as stream:json.dump(result,stream,indent=2);stream.flush();os.fsync(stream.fileno())
    print(json.dumps(result));raise SystemExit(0)
if '--qualify-native-seam' in sys.argv:
    import ast
    import l3_source_support_v15 as S
    import l3_seam_grade_v7 as P
    import l3_seam_grade_v8 as N
    scripts=root/'v3_new_world/modeling/scripts'
    functions=lambda path:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(path.read_text(encoding='utf8')).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    old=functions(scripts/'l3_seam_grade_v7.py');new=functions(scripts/'l3_seam_grade_v8.py')
    assert old.keys()==new.keys() and all(old[k]==new[k] for k in old if k not in ('main','build_units'))
    oldsource=functions(scripts/'l3_source_support_v14.py');newsource=functions(scripts/'l3_source_support_v15.py')
    assert all(oldsource[k]==newsource[k] for k in oldsource)
    field=rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz';terrain=rf/'drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy'
    f=np.load(field);z=np.load(terrain,mmap_mode='r');native=S.native_downstream_field(f,np.s_[:,:],z)
    assert S.check_native_downstream(native,z,z)['held_bit_exact'];cases=[]
    points=[(3754,3724),tuple(np.argwhere(native['wet']&~(np.isin(native['cls'],(0,1,2,3))|(native['lake']>0)))[0]),tuple(np.argwhere(native['island'])[0])]
    class Fields(dict):
        @property
        def files(self):return list(self)
    for y,x in points:
        sl=np.s_[max(0,y-16):y+17,max(0,x-16):x+17];window=Fields({k:f[k][sl] for k in ('upl_type','upl_group','region_id','upl_mean','upl_peak','lem_extra')})
        c=native['cls'][sl];l=native['lake'][sl];ref=native['reference'][sl];args=(c,l,window,np.s_[:,:],ref,{},lambda _:None)
        a=P.build_units(*args);b=N.build_units(*args)
        assert all(np.array_equal(v,w) for v,w in zip(a,b))
        active=N.build_units(*args,explicit_water=native['water'][sl]);assert not (active[-2]&native['wet'][sl]).any()
        assert not (active[-1]&native['island'][sl]).any()
        cases.append(dict(center_yx=[int(y),int(x)],shape=list(c.shape),null_arrays_exact=True,explicit_wet_and_island_ownership=True))
    # Negative checks must reject changed held pixels and a lowered dry minimum.
    y,x=np.argwhere(native['wet'])[0];small={k:(v[y:y+1,x:x+1] if isinstance(v,np.ndarray) else v) for k,v in native.items()};before=np.array(z[y:y+1,x:x+1]);after=before+1
    try:S.check_native_downstream(small,before,after)
    except ValueError:pass
    else:raise AssertionError('Changed water accepted')
    result=dict(passed=True,seconds=time.perf_counter()-start,source_sha256=sha(field),terrain_sha256=sha(terrain),summary=native['summary'],cases=cases,
        all_inherited_source_functions_ast_exact=True,all_seam_scientific_functions_ast_exact_except_optional_unit_mask=True,changed_water_rejected=True,
        code={k:sha(scripts/k) for k in ('l3_source_support_v15.py','l3_seam_grade_v8.py')},
        limitation='Real source-interface and unit-kernel qualification, not full seam execution or catchment proof. Full-sheet seam retains complete global unit/calibration context.')
    receipt.parent.mkdir()
    with receipt.open('x',encoding='utf8') as stream:json.dump(result,stream,indent=2);stream.flush();os.fsync(stream.fileno())
    print(json.dumps(result));raise SystemExit(0)
if '--native-interfaces' in sys.argv:
    field=rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz'
    terrain=rf/'drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy'
    partition=rf/'partition_20260924_v17d_lp/lp_partition.npz'
    with np.load(field) as f:
        cls=f['source_cls'];lake=f['source_lake_id'];wet=f['source_selected_water'];minimum=f['source_minimum_land_height_m']
        prot=f['protect'];outlets=f['outlets'];island=f['source_water_island'];body=f['source_water_body_code'];zs=f['z_start']
    with np.load(partition) as p:oldcls=p['cls'];oldlake=p['lake_id']
    legacy_predicate=np.isin(cls,(0,1,2))|(lake>0);missing=wet&~legacy_predicate;physical=legacy_predicate|wet
    z=np.load(terrain,mmap_mode='r')
    hist=lambda a:{str(k):int(n) for k,n in zip(*np.unique(a,return_counts=True))}
    checks=dict(selected_water_exact=bool(np.array_equal(z[wet],zs[wet])),minimum_violations=int((z<minimum).sum()),
        physical_water_minimum_overlap=int((physical&np.isfinite(minimum)).sum()),physical_water_island_overlap=int((physical&island).sum()),
        unmatched_selected_held=bool(prot[missing].all()),unmatched_selected_outlets=int(outlets[missing].sum()))
    assert checks['selected_water_exact'] and checks['minimum_violations']==0 and checks['physical_water_minimum_overlap']==0 and checks['physical_water_island_overlap']==0
    costs=[]
    for name in ('seam_grade_20260929_r1_lp','glacial_20260929_r1_lp','heights_v17_20260929_r1_lp','drainage_integrity_20260929_r1_lp','routing_qa_20261001_c2_lp','interiors_a_20261003_m2_ela_tarem','interiors_b_20261003_m2_ela_tarem','interiors_b2_20261003_m2_ela_tarem'):
        d=rf/name;pv=read(d/'PROVENANCE.json');files=[p for p in d.iterdir() if p.is_file()]
        costs.append(dict(generation=name,seconds=pv['run']['seconds'],files=len(files),bytes=sum(p.stat().st_size for p in files)))
    result=dict(status='INTERFACE_AUDIT_ONLY_NOT_ROUTING',source_sha256=sha(field),terrain_sha256=sha(terrain),partition_sha256=sha(partition),
        class_changes=int((cls!=oldcls).sum()),lake_id_changes=int((lake!=oldlake).sum()),lake_membership_changes=int(((lake>0)!=(oldlake>0)).sum()),
        selected_water_cells=int(wet.sum()),selected_water_missing_from_old_predicate=int(missing.sum()),unmatched_classes=hist(cls[missing]),unmatched_body_codes=hist(body[missing]),
        checks=checks,measured_prior_costs=costs,seconds=time.perf_counter()-start,
        limitations='Read-only source interface and prior-cost audit. Explicit selected water includes flowing water; lake IDs alone are not a wet mask. No downstream generation, route proof, or new terrain approval.')
    with receipt.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(result));raise SystemExit(0)
out=rf/'mountain_lem_20261029_bed_review_v62_lp';report=read(out/'report.json');audit=read(ev/'bed_full_contacts_20261030.json');row=next(r for r in audit['rows'] if r['lone']==225)
field=rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz'
with np.load(field) as f:cls=f['source_cls'];fam=f['family'];prot=f['protect'];minimum=f['source_minimum_land_height_m'];lake=f['source_lake_id']
H,W=cls.shape;geo=SG.sheet_geom('lp',H,W);a,b,c,d=row['bbox'];dy,dx=geo.step_at((a+c)/2,(b+d)/2)
with np.load(rf/report['partition']/'lp_partition.npz') as f:legacy=f['cls'];legacy_lake=f['lake_id']
class_diff=int(np.count_nonzero(cls!=legacy));lake_diff=int(np.count_nonzero(lake!=legacy_lake))
labels,n=nd.label(cls==5,np.ones((3,3),bool));m=labels[a:c,b:d]==225;assert int(m.sum())==row['full_footprint_cells']
z=np.load(out/'lp_lem.npy',mmap_mode='r');dom=np.load(out/'lp_lem_domain.npy',mmap_mode='r')
overlay=rf/'glacial_overlay_20260920_v1/lp_glacial.npz';l8=rf/'l8_routing_20260924_v16_p2d_lp/lp_l8.npz'
with np.load(overlay) as f:gflag=G.blocks_to_px(f['glacial'].astype('uint8'),H,W).astype(bool)
with np.load(l8) as f:swe=np.nan_to_num(np.asarray(f['swe_peak_mm'],np.float32),nan=0.)
assert swe.shape==(H,W)
rows=[]
for collar in (0,35,100):
    py,px=int(np.ceil(collar/dy)),int(np.ceil(collar/dx));y0,x0,y1,x1=max(0,a-py),max(0,b-px),min(H,c+py),min(W,d+px);ss=np.s_[y0:y1,x0:x1]
    subject=labels[ss]==225;active=dom[ss]&~prot[ss];top=subject&(z[ss]>=float(z[a:c,b:d][m].max())-.5)
    # Source predicates copied from installed G.main; no routing or carving is run.
    ice_flag=gflag[ss]&active&~top;ice_family=np.isin(fam[ss],(8,17))&active&~top;ice_swe=(swe[ss]>=G.SWE_G)&dom[ss];ice=ice_flag|ice_family|ice_swe
    rows.append(dict(collar_km=collar,bbox=[y0,x0,y1,x1],complete_lone_cells=int(subject.sum()),class_differences=int(np.count_nonzero(cls[ss]!=legacy[ss])),
        lake_differences=int(np.count_nonzero(lake[ss]!=legacy_lake[ss])),lone_protected=int((subject&prot[ss]).sum()),summit_top_cells=int(top.sum()),
        source_ice_cells=int(ice.sum()),source_ice_on_lone=int((ice&subject).sum()),ice_flag_on_lone=int((ice_flag&subject).sum()),ice_family_on_lone=int((ice_family&subject).sum()),
        ice_swe_on_lone=int((ice_swe&subject).sum()),swe_lone_min_max=[float(swe[ss][subject].min()),float(swe[ss][subject].max())],
        families_on_lone={int(v):int(np.count_nonzero(fam[ss][subject]==v)) for v in np.unique(fam[ss][subject])},
        active_domain_edge_cells=int(active[0].sum()+active[-1].sum()+active[1:-1,0].sum()+active[1:-1,-1].sum()),
        finite_minimum_on_lone=int((subject&np.isfinite(minimum[ss])).sum())))
result=dict(status='SAVED_INPUT_SURVEY_ONLY',seconds=time.perf_counter()-start,subject=dict(generation=out.name,lone=225,bbox=row['bbox']),
    source_sha256=sha(field),report_sha256=sha(out/'report.json'),ice_overlay_sha256=sha(overlay),l8_sha256=sha(l8),sheet_class_differences=class_diff,sheet_lake_differences=lake_diff,
    inspected_producers={name:sha(root/'v3_new_world/modeling/scripts'/name) for name in ('l3_seam_grade_v7.py','l3_glacial_v10.py','l3_plains_stage_v11.py')},rows=rows,
    limitations='No downstream stage, drainage network, complete catchment proof or morphology prediction. L8 ice proxy is historical. Local class equality cannot qualify whole-sheet source binding.')
with receipt.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
