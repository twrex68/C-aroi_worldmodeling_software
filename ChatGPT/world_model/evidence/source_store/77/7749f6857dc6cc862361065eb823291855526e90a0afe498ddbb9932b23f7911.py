"""Run the original D47 saddle statements with certified global noise moments."""
import ast
import hashlib
import sys
import textwrap
from types import SimpleNamespace
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, load_json
from launch_carrand_scoped_worker_v4 import bound

OUTPUTS = ('zs','ceil','u','km','dmf','accf','fam','prot','outl','dom','ps_rel','ps_crest','ps_spur','ps_wapp','ps_uzone')
SOURCE_NAMES = dict(zs='z_start',ceil='ceiling',u='u_shape',km='k_mult',dmf='d_mult',accf='acc_crit_km2',fam='family',prot='driver_protect',outl='driver_outlets')


def digest(a):
    return hashlib.sha256(memoryview(np.ascontiguousarray(a)).cast('B')).hexdigest()


def load_source(cfg, box=None):
    doc=load_json(bound(cfg['inputs']['regional_source']));b=doc['native_bbox']
    box=b if box is None else box
    assert b[0]<=box[0]<box[1]<=b[1] and b[2]<=box[2]<box[3]<=b[3]
    sl=(slice(box[0]-b[0],box[1]-b[0]),slice(box[2]-b[2],box[3]-b[2]))
    with np.load(bound(doc['payload']),allow_pickle=False) as z:
        fields={k:z[k][sl].copy() for k in z.files if k != 'native_bbox'}
    return fields,box,doc


def setup(cfg, f, box):
    source=bound(cfg['inputs']['driver']).read_text(encoding='utf-8');tree=ast.parse(source)
    nodes=[]
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id.startswith('PASS_') for target in node.targets for t in ([target] if isinstance(target,ast.Name) else (target.elts if isinstance(target,ast.Tuple) else []))):nodes.append(node)
        if isinstance(node,ast.FunctionDef) and node.name in ('_smooth01','_grid_graph','_geodesic','pass_geometry'):nodes.append(node)
    h,w=f['cls'].shape
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as SGEO
    nt=SGEO.sheet_geom('lp',7572,8192)
    dom=~f['driver_protect']&(f['u_shape']>0)&(np.isin(f['cls'],(4,5,6,11))|f['lem_extra'])
    env=dict(np=np,ndimage=ndimage,S8_=np.ones((3,3),bool),a=SimpleNamespace(pass_saddles=True),nt=nt,slug='lp',
             H=h,W=w,Hf=7572,Wf=8192,y0w=box[0],x0w=box[2],sw=(slice(*box[:2]),slice(*box[2:])),
             step=float(np.mean(nt.mean_step_km())),cls=f['cls'],pcol=f['pass_col'],z_rec=f['carrand_reference_m'],upl=f['upl_type'],dom=dom)
    env.update({k:f[v] for k,v in SOURCE_NAMES.items()})
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'<original D47 pass definitions>','exec'),env)
    original=source[source.index('    ps_all = None; ps_rows = None;'):source.index('    fam_over = []')]
    return env,textwrap.dedent(original),original


class GlobalMoments:
    def __init__(self, raw, doc):self.raw=raw;self.doc=doc
    def astype(self, dtype):
        assert np.dtype(dtype).str==self.doc['driver_moment_dtype']
        self.raw=self.raw.astype(dtype);return self
    def mean(self):return self.raw.dtype.type(self.doc['driver_mean'])
    def std(self):return self.raw.dtype.type(self.doc['driver_std'])
    def __sub__(self, value):return self.raw-value


class FullSheetNoise:
    """Replace storage extent only; original normalization arithmetic is unedited."""
    def __init__(self,cfg,box):self.cfg=cfg;self.box=box;self.calls=[]
    def value_noise(self,shape,scale,*keys,octaves):
        doc=next(load_json(bound(ref)) for ref in self.cfg['noises'].values() if load_json(bound(ref))['spec']['keys']==list(keys))
        spec=doc['spec'];assert doc['passed'] and list(shape)==doc['native_shape'] and octaves==spec['octaves']
        assert scale==max(2.,spec['scale_km']/doc['mean_step_km'])
        provider=self
        class Field:
            def __getitem__(self,sl):
                box=provider.box;b=doc['native_bbox'];assert sl==(slice(*box[:2]),slice(*box[2:]))
                assert b[0]<=box[0]<box[1]<=b[1] and b[2]<=box[2]<box[3]<=b[3]
                with np.load(bound(doc['payload']),allow_pickle=False) as z:
                    raw=z['raw_noise'][box[0]-b[0]:box[1]-b[0],box[2]-b[2]:box[3]-b[2]].copy()
                provider.calls.append(spec['id'])
                return GlobalMoments(raw,doc)
        return Field()


def apply(cfg,box=None):
    f,box,source=load_source(cfg,box);before={k:digest(v) for k,v in f.items()}
    env,code,original=setup(cfg,f,box);noise=FullSheetNoise(cfg,box);env['NZ']=noise
    exec(compile(code,'<unedited original D47 saddle block>','exec'),env)
    assert noise.calls==['start12','start6','start3','rim6']
    assert all(digest(f[k])==v for k,v in before.items())
    return env,f,box,dict(original_block_sha256=hashlib.sha256(original.encode()).hexdigest(),source_arrays_unchanged=True,noise_calls=noise.calls,arithmetic_statements_modified=False)
