"""Original range equations and sampling of already-normalized native noise."""
import ast
import numpy as np
from scipy import ndimage
import carrand_source_noise_v1 as noise_base
import build_carrand_families_v1 as families


def range_api(path):
    tree = ast.parse(path.read_text(encoding='utf-8'))
    api = families.source_api(path); api['ndimage'] = ndimage
    names = {'smoothstep', 'comp_norm_filled', 'asym_peak', 'aniso_noise'}
    funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    exec(compile(ast.Module(funcs, []), str(path)+'[range-helpers]', 'exec'), api)
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
    loop = next(n for n in main.body if isinstance(n, ast.For) and isinstance(n.target, ast.Name) and n.target.id == 'rid')
    first = next(i for i, n in enumerate(loop.body) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'rr' for t in n.targets))
    last = next(i for i, n in enumerate(loop.body) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name) and t.value.id == 'u' for t in n.targets))
    api['shape_equations'] = compile(ast.Module(loop.body[first:last], []), str(path)+'[range-shape]', 'exec')
    return api


def sample_normalized(stats, boxes):
    """Use the saved whole-sheet moments, regenerating exact octave coefficients.

    One coefficient lattice at a time keeps random-access sampling bounded.
    This does not infer global moments from cropped fields.
    """
    shape = stats['native_shape']; scale = stats['scale_px']; keys = tuple(stats['seed_keys'])
    octaves = stats['octaves']; values = [np.zeros((b[1]-b[0], b[3]-b[2]), np.float64) for b in boxes]
    for k in range(octaves):
        coeff, step, pad = noise_base.coefficients(shape, scale, keys, k)
        for b, v in zip(boxes, values):
            v += .5**k*ndimage.affine_transform(coeff, np.diag(step),
                offset=[(b[0]+.5)*step[0]-.5+pad, (b[2]+.5)*step[1]-.5+pad],
                output_shape=v.shape, order=3, mode='nearest', prefilter=False)
        del coeff
    total = sum(.5**k for k in range(octaves))
    out = []
    for v in values:
        f = ((v/total-stats['first_mean'])/stats['first_std']).astype(np.float32)
        out.append(np.clip((f-np.float32(stats['stagec_mean']))/np.float32(stats['stagec_std']), -2., 2.))
    return out
