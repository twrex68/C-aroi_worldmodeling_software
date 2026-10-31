"""REUSE CHECK: next version of comparator v2 after actual saved-footprint check.

The first real comparison centre was protected rift floor, not editable plain.
Bind and sample actual source classes/protection; reject a mismatched core.
Also mark thresholds below cell area and curvature below spacing unresolved.
All Earth subclass banks and 250 m shaping remain unqualified/held.
"""
from pathlib import Path
import ast
import hashlib

HERE=Path(__file__).resolve().parents[1]

INVENTORY=r'''
        inventory=record.get('class_inventory')
        _need(isinstance(inventory,dict),'saved class/protection inventory required')
        inventory_path=_checked_asset(inventory,cache)
        _need(inventory_path.stat().st_size < 64*2**20,'oversized class sample archive')
        prefix=inventory['prefix'];origin=np.asarray(inventory['origin_yx'],dtype=float)
        my=y-origin[0];mx=x-origin[1]
        sampled={}
        with np.load(inventory_path,allow_pickle=False) as data:
            for key in ('class','district','held','water'):
                values=data[prefix+key]
                _need(values.ndim==2 and values.size<=3_000_000,'invalid inventory raster')
                _need(my.min()>=0 and mx.min()>=0 and my.max()<=values.shape[0]-1
                      and mx.max()<=values.shape[1]-1,'inventory does not cover comparison window')
                sampled[key]=ndimage.map_coordinates(values.astype(np.float64),[my,mx],order=0,mode='nearest')
        eligible=((sampled['class']==record['expected_partition_class'])
                  & (sampled['district']==record['expected_district'])
                  & (sampled['held']==0) & (sampled['water']==0))
        # Match the actual metric core, not merely its named district or centre.
        coord=(np.arange(result.shape[0])+.5)*step_km
        core=((coord[:,None]>=collar_km)&(coord[:,None]<=size_km-collar_km)
              &(coord[None,:]>=collar_km)&(coord[None,:]<=size_km-collar_km))
        _need(core.sum()>=16 and eligible[core].all(),'comparison core includes wrong class or protected/water cells')
        geo['class_inventory']={'sha256':inventory['sha256'],'expected_partition_class':record['expected_partition_class'],
            'expected_district':record['expected_district'],'core_cells':int(core.sum()),
            'eligible_core_cells':int((eligible&core).sum()),'eligible_view_fraction':float(eligible.mean()),
            'held_view_fraction':float((sampled['held']!=0).mean()),
            'partition_counts':{str(int(k)):int(v) for k,v in zip(*np.unique(sampled['class'],return_counts=True))}}
'''


def render():
    pins={'cearoi_f5_metrics_v2.py':'2c3468e10e5431a85073846f67395563eaae40398a119ec5db8dfb15302b292d',
          'c1_dem_anchors_v2.py':'1ceb5c1164afe18c49ced61c6fb4ceb5d63c7be36c47efd9d58ad198923b024d',
          's13_complete_v7.py':'e3dc0661a07a82d1d2595f55a262f6e205e9295d061c67ef85de1962eeac85b8',
          'c1_s12_medium_chain_v45.py':'d6d040ad3747afad57434b594c52c6899ecba30948f66e9494019c50984d325c'}
    src={}
    for name,digest in pins.items():
        raw=(HERE/name).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=digest:raise ValueError('changed parent '+name)
        src[name]=raw.decode('utf-8')
    metric=src['cearoi_f5_metrics_v2.py'].replace(
        '    for threshold in (.25, 1., 4., 16., 40.):\n',
        "    for threshold in (.25, 1., 4., 16., 40.):\n        if threshold < dy*dx:\n            networks[str(threshold)]={'resolved':False,'reason':'threshold below single cell area'}\n            continue\n")
    metric=metric.replace("networks[str(threshold)] = {\n", "networks[str(threshold)] = {\n            'resolved':True,\n")
    metric=metric.replace("np.percentile(curvature[core],[10,50,90]).tolist(),",
                          "np.percentile(curvature[core],[10,50,90]).tolist() if max(dy,dx)<=1.0 else None,")
    anchor=src['c1_dem_anchors_v2.py'].replace('import cearoi_f5_metrics_v2 as F5V2','import cearoi_f5_metrics_v3 as F5V2')
    anchor=anchor.replace('def source_grid(record, size_km, step_km, cache):','def source_grid(record, size_km, step_km, cache, collar_km=15.):')
    needle="             'sampling':'linear diagnostic view at near-native spacing; no new detail'}\n"
    if anchor.count(needle)!=1:raise ValueError('native geometry anchor changed')
    anchor=anchor.replace(needle,needle+INVENTORY)
    anchor=anchor.replace('source_grid(row,size,step,cache)','source_grid(row,size,step,cache,float(task[\'collar_km\']))')
    complete=src['s13_complete_v7.py'].replace('c1_dem_anchors_v2.py','c1_dem_anchors_v3.py')
    needle="    if rec.get('source_hashes')!=source_paths:\n"
    complete=complete.replace(needle,"    for r in expected:\n        if r.get('class_inventory'):\n            a=r['class_inventory'];source_paths[str(Path(a['path']).resolve())]=a['sha256']\n"+needle)
    complete=complete.replace("    for row in rec['records']:\n", "    for row in rec['records']:\n        if row['source']['format']=='cearoi_native_npy':\n            inv=row['geometry']['class_inventory']\n            if inv['core_cells']!=inv['eligible_core_cells'] or inv['core_cells']<16:\n                raise ValueError('wrong or protected terrain in comparison core')\n")
    runner=src['c1_s12_medium_chain_v45.py'].replace('import s13_complete_v7 as COMPLETE','import s13_complete_v8 as COMPLETE')
    results={'cearoi_f5_metrics_v3.py':metric,'c1_dem_anchors_v3.py':anchor,
             's13_complete_v8.py':complete,'c1_s12_medium_chain_v46.py':runner}
    for name,data in results.items():ast.parse(data,filename=name)
    return {name:data.encode('utf-8') for name,data in results.items()}


if __name__=='__main__':
    for name,data in render().items():
        path=HERE/name
        if path.exists():
            if path.read_bytes()!=data:raise SystemExit('refuse different installed '+name)
        else:
            with path.open('xb') as f:f.write(data)
        print(name,hashlib.sha256(data).hexdigest())
