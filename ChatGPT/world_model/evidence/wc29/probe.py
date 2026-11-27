"""Measure old physical wet cells belonging to the 11 archival F5 red traces before canonicalization."""
import traceback
from zipfile import ZipFile
import numpy as np
from common import *
def run(out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store,_,seg,water,p,_,key=atlas.get_inputs();assert key==KEY
    coverage=load_json(store/AUTH)['duplicate_authored_subpaths']
    red=[v for v in coverage if v['colour']=='red']
    f5=np.array([v['f5_slot'] for v in red]);f4=np.array(sorted({s for v in red for s in v['canonical_f4_slots']}))
    assert len(f5)==11 and 6359 in f5 and 5218 in f4
    rows=[]
    with np.load(store/SOURCE) as z:parent=z['parent_index'];names=z['feature_id'];plate=z['plate']
    for reg in regions_for(seg,f5):
        rec,path=old_receipt(store,reg);assert file_identity(store/path)==rec['files'][path]
        with ZipFile(store/path) as ar:
            idx=read_array(ar,'stage_slots');nt=read_array(ar,'physical_counts')
            offered=read_array(ar,'offered_slots');offer=read_array(ar,'offered_counts')
            rows.append(dict(region=reg,winning_drawn_red_f5=int(nt[np.isin(idx,f5)].sum()),offered_drawn_red_f5=int(offer[np.isin(offered,f5)].sum()),
                winning_drawn_red_f4=int(nt[np.isin(idx,f4)].sum()),physical_total=rec['summary']['role_counts'][1]))
    geo=load_json(E/'fd29/topology_r1/out/TOPOLOGY.json')
    assert all(x['best_exact_pixel_Dice']==1.0 for x in geo['source_colour_comparison'])
    result=dict(status='MEASURED',f5_red=dict(slots=f5.tolist(),ids=names[f5].tolist()),f4_red=dict(slots=f4.tolist(),ids=names[f4].tolist()),
         f5_drawn_red_active_winners=sum(r['winning_drawn_red_f5'] for r in rows),regions=rows,
         authority='A diagnostic for the directly proven red duplicates. Final geometry uses the complete source ownership and rebindings from fd29.',
         source_sha256=file_identity(E/'fd29/topology_r1/out/TOPOLOGY.json')['sha256'])
    save(out/'SCREEN.json',result)
if __name__=='__main__':
    a=parse()
    try:run(a.out)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
