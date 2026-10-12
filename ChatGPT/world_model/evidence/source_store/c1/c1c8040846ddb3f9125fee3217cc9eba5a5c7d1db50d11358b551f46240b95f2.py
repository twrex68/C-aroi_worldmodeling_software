"""One fresh bounded runtime probe after the recorded range-prefix startup fault.

Stage records and faulthandler output survive native failure. No model data is
changed. A pass permits bounded continuation, never certifies host stability.
"""
import ast
import faulthandler
import json
from pathlib import Path
import sys
from carrand_bounded_job_v1 import ROOT, PKG, file_identity, load_json, write_new_json, run

PROFILE = PKG / 'profiles/carrand_runtime_probe_v2.json'


def worker(report):
    with (report.parent / 'stages.jsonl').open('x', encoding='utf-8') as log, (report.parent / 'fault.log').open('x') as faults:
        faulthandler.enable(file=faults, all_threads=True)
        def stage(name, **details):
            log.write(json.dumps(dict(stage=name, **details)) + '\n')
            log.flush()
        stage('python_started', version=sys.version)
        cfg = load_json(PROFILE)
        for ref in cfg['inputs'].values():
            assert file_identity(ROOT / ref['path'])['sha256'] == ref['sha256'], ref['path']
        stage('input_hashes_verified')
        import numpy as np
        stage('numpy_imported', version=np.__version__)
        import scipy
        from scipy import ndimage
        stage('scipy_imported', version=scipy.__version__)
        import numba
        import llvmlite
        stage('jit_imported', numba=numba.__version__, llvmlite=llvmlite.__version__)
        @numba.njit(cache=False)
        def squares(n):
            total = 0
            for i in range(n):
                total += i * i
            return total
        actual = int(squares(1000))
        expected = 999 * 1000 * 1999 // 6
        checks = dict(jit_integer_kernel=actual == expected)
        assert checks['jit_integer_kernel']
        stage('jit_kernel_passed', result=actual)
        candidate = ROOT / cfg['inputs']['candidate']['path']
        tree = ast.parse(candidate.read_text(encoding='utf-8'))
        main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
        profile = next(n for n in main.body if isinstance(n, ast.FunctionDef) and n.name == '_v7_profile')
        h, w = 17, 21
        z = np.full((h, w), 100., dtype=np.float64)
        trunk = np.zeros((h, w), bool); trunk[:, 10] = True
        domain = np.ones((h, w), bool); domain[8, 12] = False
        floor = np.where(trunk, 10., np.nan); radius = np.where(trunk, 5., 0.)
        ns = dict(np=np, ndimage=ndimage, H=h, W=w, zD=z, sculpt=domain,
                  gyy_l=np.ones_like(z), gxx_l=np.ones_like(z), FF=.3)
        exec(compile(ast.Module(body=[profile], type_ignores=[]), str(candidate), 'exec'), ns)
        result = ns['_v7_profile'](trunk, floor, radius, domain)
        expected_profile = z.copy()
        for x in range(w):
            d = abs(x - 10)
            if d < 5:
                expected_profile[:, x] = 10. + 90. * max(0., min(1., (d / 5. - .3) / .7))
        expected_profile[~domain] = z[~domain]
        checks['actual_profile_matches_independent_formula'] = bool(np.array_equal(result, expected_profile))
        checks['held_domain_exact'] = bool(np.array_equal(result[~domain], z[~domain]))
        checks['finite_only_lowering'] = bool(np.isfinite(result).all() and (result <= z).all())
        assert all(checks.values()), checks
        stage('actual_glacial_profile_passed', checks=checks)
        write_new_json(report, dict(passed=all(checks.values()), checks=checks,
            inputs=cfg['inputs'], runtime=dict(python=sys.version, numpy=np.__version__, scipy=scipy.__version__,
            numba=numba.__version__, llvmlite=llvmlite.__version__),
            scope='One pinned-runtime import/JIT probe and actual glacial profile on 357 diagnostic cells. No model array changed, failed generation retried, runtime repaired, root cause established or full-stage terrain proven.'))
        stage('complete')
        faulthandler.disable()


if __name__ == '__main__':
    raise SystemExit(run(__file__, PROFILE, worker))
