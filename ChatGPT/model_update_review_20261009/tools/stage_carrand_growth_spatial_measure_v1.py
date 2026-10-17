"""Extract the existing spatial-dependency measurements without changing equations."""
import textwrap
from prepare_carrand_region143_context_v3 import ROOT,T,E,ref
from carrand_durable_metadata_v1 import save
old='verify_carrand_texture_saddle_context_v1.py';new='carrand_growth_spatial_measure_v1.py'
source=(ROOT/T/old).read_text(encoding='utf-8-sig')
start=source.index('        core=(slice(cb[0]-b[0]');end=source.index('        local={k:bool(v)',start)
block=textwrap.dedent(source[start:end]);changed=block.replace('texture_region_','growth_region_');assert changed.replace('growth_region_','texture_region_')==block
header='''"""Original spatial measurement block applied to certified computation masks."""
import numpy as np
from scipy import ndimage as ndi
from verify_carrand_fit_region_context_v5 import global_density
def measure(cfg,report,label,a,b,cb):
    h,w=a['candidate_growth_own'].shape
    yy,xx=np.indices((h,w));own=a['candidate_growth_own'];dom=a['post_saddle_domain']
    local={};step=(2.246173509136839+1.8429919900679752)/2
'''
tail='''    return dict(geometry=geometry,checks={k:bool(v) for k,v in local.items()},preparation_context_checks={k:bool(v) for k,v in prep.items()},
        context_upland_cells=int(um.sum()),owned_upland_cells=int((own&um).sum()),needed_plateau_clock_cells=int(clock_needed.sum()),
        missing_water_donor_cells=int(water_bad.sum()),missing_clock_donor_cells=int(clock_bad.sum()),stamp_components=components,whole_sheet_stamp_density_max=maximum)
'''
text=header+textwrap.indent(changed,'    ')+tail;compile(text,new,'exec')
with (ROOT/T/new).open('x',encoding='utf-8',newline='\n') as f:f.write(text)
save(E+'carrand_growth_spatial_measure_adaptation_v1.json',dict(passed=True,metadata_only=True,original=ref(T+old),adapted=ref(T+new),original_block=block,original_equations_unchanged=True,ownership='candidate_growth_own is selected explicitly; saved_own initial masks remain untouched',scope='Spatial dependency inventory only. Failed preparation gates are retained as unresolved requirements; not erosion or preparation admission.'))
print('Original spatial measurement block staged.')
