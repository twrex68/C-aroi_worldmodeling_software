"""Expose accepted surrounding-valley targets to fresh source stages.

These are source-shape controls, not a completed or hydraulically solved DEM.
Water, islands and the inner bank have priority; grade queries are restricted
to their certified common context before the mapped-relief reader is called.
"""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity
from carrand_saral_terrain_reader_v9 import SaralSystemTerrain as PriorTerrain
from saral_valley_grade_reader_v1 import ValleyGrade
from build_saral_valley_context_v1 import project


class SaralSystemTerrain(PriorTerrain):
    def __init__(self, manifest):
        super().__init__(manifest)
        inp = self.record['inputs']
        for key in ('valley_grade_approval', 'valley_grade'):
            ref = inp[key]
            if file_identity(ROOT/ref['path'])['sha256'] != ref['sha256']:
                raise ValueError('Changed valley control: '+key)
        approval = load_json(ROOT/inp['valley_grade_approval']['path'])
        if not approval['approved'] or approval['grade'] != inp['valley_grade']:
            raise ValueError('The grade must match the author-approved control')
        self.valley_grade = ValleyGrade(self, ROOT/inp['valley_grade']['path'])

    def sample_native(self, y, x):
        y, x = np.broadcast_arrays(np.asarray(y, float), np.asarray(x, float))
        shape = y.shape; y = y.ravel(); x = x.ravel()
        out = super().sample_native(y, x)
        target = np.full(len(y), np.nan); delta = np.zeros(len(y))
        g = self.valley_grade
        # Native-to-spherical conversion follows the same registered geometry
        # used by the accepted map; no crop-relative coordinate convention.
        points = self.saral.xyz(y, x)
        en = project(points, g.c, g.e, g.n, self.saral.radius)
        inside = ((en[:, 0] >= g.x[0]) & (en[:, 0] <= g.x[-1]) &
                  (en[:, 1] >= g.y[0]) & (en[:, 1] <= g.y[-1]) &
                  (out['kind'] == 0))
        # At exact native centres ownership is discrete. A spherical
        # round trip must not create fractional feature traces on plain cells.
        ii = np.flatnonzero(inside)
        integer = (y[ii] == np.rint(y[ii])) & (x[ii] == np.rint(x[ii]))
        b = self.bank_source_bbox
        code = self.bank_source_code[np.rint(y[ii]).astype(int)-b[0], np.rint(x[ii]).astype(int)-b[2]]
        inside[ii[integer & ((code & 7) != 2)]] = False
        selected = np.flatnonzero(inside)
        for start in range(0, len(selected), 1024):
            q = selected[start:start+1024]
            z = g.sample_xyz(points[q])
            use = z['additional_lowering_m'] > 0
            v = q[use]
            target[v] = z['graded_m'][use]
            delta[v] = z['additional_lowering_m'][use]
        applied = delta > 0
        bank = applied & out['bank_feature_fit_applied']
        out['bank_target_m'][bank] = target[bank]
        out.update(valley_grade_target_m=target,
                   valley_grade_lowering_m=delta,
                   valley_grade_applied=applied)
        return {k: v.reshape(shape) for k, v in out.items()}
