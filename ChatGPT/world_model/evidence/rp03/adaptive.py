"""Bounded transactional substeps around the existing coupled update.

Trial states are detached. Rejected trials cannot add rain, remove rock or
advance the caller's clock. This is an experimental controller, not a newly
qualified regional solver. Stop rather than expand its trial/step bounds.
"""
from copy import deepcopy

import numpy as np
from scipy.optimize import brentq

from world_model.terrain_history import FlowTopologyChange, _route


def advance(model, duration, *, max_trials=128, max_steps=16, **forcing):
    if not np.isfinite(duration) or duration <= 0. or model.flow_partition != 'mfd':
        raise ValueError('Positive duration and coupled finite-water model required')
    model.check()
    current, elapsed, calls, steps = model, 0., 0, []
    tolerance = 1.e-9  # Existing active-edge roundoff tolerance, in metres.

    def trial(dt):
        nonlocal calls
        if calls >= max_trials:
            raise RuntimeError('Bounded adaptive trial ceiling reached; stop before regional build')
        calls += 1
        candidate = deepcopy(current)
        try:
            candidate.evolve(dt, **forcing)
        except FlowTopologyChange as error:
            return None, error.minimum_margin_m+tolerance
        return candidate, candidate._last_interval_edge_margin_m+tolerance

    while elapsed < duration:
        if len(steps) >= max_steps:
            raise RuntimeError('Bounded adaptive substep ceiling reached; stop before regional build')
        remaining = duration-elapsed
        candidate, high_residual = trial(remaining)
        accepted_dt = remaining
        if candidate is None:
            r, f, _, _, _, _ = _route(current.surface_m, current.outlets,
                current.spacing_m, current._field(forcing.get('runoff_m_per_year', 1.)))
            nodes, branches = np.nonzero((r >= 0) & (f > 0.))
            flat = current.surface_m.ravel()
            start_margin = float(np.min(flat[nodes]-flat[r[nodes,branches]], initial=np.inf))
            best_dt, best_model = 0., None

            def residual(dt):
                nonlocal best_dt, best_model
                if dt == 0.:
                    return start_margin+tolerance
                tested, value = trial(dt)
                if tested is not None and dt > best_dt:
                    best_dt, best_model = dt, tested
                return value

            # Safeguarded scalar root finding locates an edge transition; it
            # does not change coefficients or accept a failed physical state.
            brentq(residual, 0., remaining, xtol=max(duration*1.e-14, 1.e-15),
                   rtol=4.*np.finfo(float).eps, maxiter=48)
            if best_model is None or best_dt <= duration*1.e-12:
                raise RuntimeError('Adaptive progress is too small; stop before regional build')
            candidate, accepted_dt = best_model, best_dt
        current = candidate
        elapsed += accepted_dt
        steps.append(float(accepted_dt))
    return current, dict(accepted_substeps=steps, trial_calls=calls,
                         accepted_duration=sum(steps), caller_unchanged_until_return=True)
