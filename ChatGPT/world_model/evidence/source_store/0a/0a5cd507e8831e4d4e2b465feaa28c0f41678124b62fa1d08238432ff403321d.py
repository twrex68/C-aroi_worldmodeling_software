"""Prove island class replacement cannot alter the full-sheet stamp mask."""
def worker(report,profile):
    import ast
    import numpy as np
    from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
    from launch_carrand_scoped_worker_v5 import bound
    from carrand_water_terrain_reader_v1 import WaterTerrain
    def identity(p):return dict(path=p.relative_to(ROOT).as_posix(),**file_identity(p))
    def canonical(r):
        actual=file_identity(ROOT/r['path']);assert actual['sha256']==r['sha256']
        if 'bytes' in r:assert actual['bytes']==r['bytes']
        return dict(path=r['path'],**actual)
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    for r in cfg['reviewed_sources']:bound(r)
    binding=load_json(bound(cfg['inputs']['source_binding']));partition=canonical(binding['inputs']['partition'])
    with np.load(bound(partition),allow_pickle=False) as f:cls=f['cls']
    assert cls.shape==(7572,8192)
    # PrefixReader's only data-dependent assignment names come from these
    # control dictionaries. Archive mapping explicitly excludes cls.
    control_refs=[]
    for layer in binding['layers']:
        control=load_json(bound(canonical(layer['control'])))
        assert 'cls' not in control.get('constants',{}) and 'cls' not in control.get('aliases',{})
        control_refs.append(canonical(layer['control']))
    source={r['path'].split('/')[-1]:bound(r).read_text(encoding='utf-8') for r in cfg['reviewed_sources']}
    prefix=source['carrand_source_prefix_reader_v2.py']
    assert "key not in ('cls', 'reference', 'lake_id', 'raw_protect')" in prefix
    assert "cls=(ROOT/refs['partition']['path'], 'cls')" in prefix
    from carrand_source_prefix_reader_v2 import FLOAT_FIELDS,BOOL_FIELDS,PASS_FIELDS
    assert 'cls' not in (*FLOAT_FIELDS,*BOOL_FIELDS,*PASS_FIELDS)
    exporter=source['export_carrand_preparation_context_v4.py']
    assert exporter.count("current['cls'][isl]=12")==1
    assert "isl=physical['kind']==2" in exporter
    # Every physical-reader subclass only assigns kind1. Thus its islands
    # are a subset of the original Falls kind2 support. Named lakes also only
    # assign kind1 and explicitly reject overlap with island land.
    kind_writes=[]
    for name,text in source.items():
        if not name.startswith('carrand_saral_terrain_reader_'):continue
        for node in ast.walk(ast.parse(text)):
            if not isinstance(node,ast.Assign):continue
            for target in node.targets:
                if isinstance(target,ast.Subscript) and isinstance(target.value,ast.Subscript):
                    inner=target.value
                    if isinstance(inner.value,ast.Name) and inner.value.id=='out' and isinstance(inner.slice,ast.Constant) and inner.slice.value=='kind':
                        assert isinstance(node.value,ast.Constant) and node.value.value==1,(name,node.lineno)
                        kind_writes.append(dict(source=name,line=node.lineno,value=1))
    terrain=load_json(bound(cfg['inputs']['terrain']));water_ref=canonical(terrain['inputs']['water_terrain']);water=WaterTerrain(bound(water_ref))
    falls=water.falls;queries=0;overlap=[];class_counts={5:0,6:0}
    for start in range(0,7572,64):
        yy,xx=np.nonzero(np.isin(cls[start:start+64],(5,6)));yy=yy+start
        for code in (5,6):class_counts[code]+=int((cls[yy,xx]==code).sum())
        for offset in range(0,len(yy),50000):
            y=yy[offset:offset+50000];x=xx[offset:offset+50000]
            east,north=water.native_to_en(y,x);sample=falls.sample(east,north)
            hit=sample['kind']==2
            if hit.any():overlap.append(y[hit].astype(np.int64)*8192+x[hit])
            queries+=len(y)
    assert queries==sum(class_counts.values())
    indices=np.concatenate(overlap) if overlap else np.empty(0,np.int64)
    payload=report.parent/'CARRAND_GLOBAL_STAMP_ISLAND_OVERLAP_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,native_index=indices)
    equivalent=not len(indices)
    dest=report.parent/'CARRAND_GLOBAL_STAMP_MASK_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=equivalent,inputs=cfg['inputs'],reviewed_sources=cfg['reviewed_sources'],prefix_controls=control_refs,partition=partition,water_terrain=water_ref,falls_control=canonical(water.record['inputs']['falls']),class_counts=class_counts,all_original_stamp_cells_tested=queries,island_stamp_overlap_cells=len(indices),physical_kind_writes=kind_writes,overlap_payload=identity(payload),global_current_stamp_mask_equal_original=equivalent,global_density_operand_equivalence=equivalent,full_driver_prepared=False,new_erosion_admitted=False,proof='Reviewed and hash-bound source route: PrefixReader classes come from partition; numeric layer mapping excludes cls and every actual constants/aliases control is checked; final blend, datum carry and native-bank priority preserve classes. Exporter replaces only island cells by class12. All physical subclass kind writes are1, so current island support is a subset of Falls kind2. Every original class5/6 native cell was sampled against actual Falls support; no overlap means the whole stamp mask and therefore its full-sheet Gaussian density/normalization are unchanged. Other classes need not be identical.'))
    write_new_json(report,dict(passed=equivalent,control=identity(dest)))
