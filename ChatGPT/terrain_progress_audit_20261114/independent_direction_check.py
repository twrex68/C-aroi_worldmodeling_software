"""Audit 2026-11-14: read-only independent check of the retained attempt-20 payload.
Steepest-descent D8 direction histogram for the initial and final height stages, all interior cells,
equal-weight neighbours with diagonal distance sqrt(2) (cell anisotropy ignored: a diagnostic, not a referee measure).
Writes nothing but the JSON named on the command line."""
import json, sys, time, numpy as np
t0 = time.time()
blob = 'ChatGPT/world_model/evidence/il14/candidate_r1/out/journal/blobs/bb1ff25121be01db0dc0f8e15cb7421dea383658278bcb5da8201093458816e3.bin'
out = {}
with np.load(blob, allow_pickle=False) as s:
    out['fields'] = {k: [str(s[k].dtype), list(s[k].shape)] for k in s.files}
    cand = [k for k in s.files if s[k].ndim == 2 and s[k].dtype.kind == 'f']
    out['float_2d_fields'] = cand
    offs = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
    for k in cand:
        z = s[k].astype(np.float64)
        if not np.isfinite(z).all(): out[k] = 'non-finite present; skipped'; continue
        c = z[1:-1,1:-1]; best = np.zeros(c.shape); arg = np.full(c.shape, -1, np.int8)
        for i,(dy,dx) in enumerate(offs):
            n = z[1+dy:z.shape[0]-1+dy, 1+dx:z.shape[1]-1+dx]
            g = (c-n)/(2**0.5 if dy and dx else 1.0)
            m = g > best; best[m] = g[m]; arg[m] = i
        tot = arg.size
        h = {str(offs[i]): round(float((arg==i).sum())/tot, 6) for i in range(8)}
        h['no_descent'] = round(float((arg==-1).sum())/tot, 6)
        out[k] = dict(min=float(z.min()), max=float(z.max()), mean=float(z.mean()), steepest_direction_fraction=h)
out['seconds'] = round(time.time()-t0, 2)
json.dump(out, open(sys.argv[1], 'w'), indent=1); print(json.dumps(out, indent=1))
