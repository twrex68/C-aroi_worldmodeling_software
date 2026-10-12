"""The original D47 fine-row return, including the engine's float32 boundary.

Keep the exact float64 journal for resumption. Its float32 view is only the
original terminal engine delivery used by D47 when returning to native cells.
No shoreline clamp or terrain fit is performed here.
"""
import ast
import hashlib
import numpy as np
from scipy import ndimage
from launch_carrand_scoped_worker_v4 import bound


def original_return(state64,driver_ref,native_shape):
    if state64.dtype!=np.float64 or state64.ndim!=2:
        raise ValueError('Exact two-dimensional float64 solver state required')
    path=bound(driver_ref);source=path.read_text(encoding='utf-8');tree=ast.parse(source)
    function=next(node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=='_tile_job')
    branch=next(node for node in function.body if isinstance(node,ast.If) and any(isinstance(n,ast.Name) and n.id=='iso_mode' for n in ast.walk(node.test)))
    growth=next(i for i,node in enumerate(branch.body) if isinstance(node,ast.Assign) and isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Name) and node.value.func.id=='_grow')
    statements=branch.body[growth+1:]
    if len(statements)!=6:raise ValueError('Original return block changed')
    Ht,Wt=map(int,native_shape);Hc,Wc=state64.shape
    if Wc!=Wt:raise ValueError('Only the proven rows-up path is admitted')
    # _grow/STATE.grow originally deliver float32, even though their internal
    # evolution/checkpoint remains float64. D47 promotes this delivery for filter.
    env=dict(np=np,ndimage=ndimage,Ht=Ht,Hc=Hc,fy=Hc/Ht,ztc=state64.astype(np.float32))
    exec(compile(ast.Module(body=statements,type_ignores=[]),str(path),'exec'),env)
    result=env['zt']
    if result.dtype!=np.float32 or result.shape!=(Ht,Wt) or not np.isfinite(result).all():
        raise ValueError('Invalid original native return')
    block='\n'.join(source.splitlines()[statements[0].lineno-1:statements[-1].end_lineno])
    return result,dict(driver=driver_ref,start_line=statements[0].lineno,end_line=statements[-1].end_lineno,
                       block_sha256=hashlib.sha256(block.encode()).hexdigest(),
                       precision_order=['checkpoint float64','engine delivery float32','Gaussian float64','linear return float64','native float32'])
