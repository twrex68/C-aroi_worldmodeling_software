"""Redistribute relief across minor valley floors and shoulders."""
import numpy as np
from scipy.ndimage import gaussian_filter
from .channel_network import forest
from .valley_sides import _fit, _fair


def _profile(z, area, pitch):
    def smooth(field, length):
        return gaussian_filter(field, length / pitch)

    minor = (area >= .16) & (area < 1.)
    if not minor.any():
        return np.zeros_like(z)
    # Integrate the channel lines at two widths. Saturation prevents
    # overlapping toes from accumulating at bends or confluences.
    def corridor(width):
        density = smooth(minor.astype(float), width) * np.sqrt(2*np.pi)*width/pitch
        return np.tanh(density)

    core = corridor(78.)
    apron = corridor(220.)
    # Subtract the local background so each floor borrows from its
    # shoulders. Keep the broader valley gradient and avoid a wall stamp.
    dip = core - smooth(core, 175.)
    flank = smooth(z, 75.)
    regional = smooth(z, 300.)
    envelope = smooth(np.abs(flank - regional), 200.)
    strength = 7. / (1. + envelope/7.)
    # Reinforce existing changes of slope at flank scale. Exclude isolated
    # pixel detail and offset the part that would lift whole divides.
    change = flank - smooth(flank, 126.)
    change -= smooth(change, 190.)
    adjustment = .68*apron*change - strength*dip
    adjustment -= .17*apron*(flank-regional)
    adjustment += .72*(smooth(z, 46.)-z)*np.minimum(1., 2.*apron)
    return np.ascontiguousarray(np.clip(adjustment, -6., 6.))


def restore(z, inside, seeds, editable, pitch):
    """Preserve all steepest descent links and mapped beds on a bound grid."""
    if (z.ndim != 2 or z.dtype != np.float64 or not np.isfinite(z).all()
            or not np.isfinite(pitch) or pitch <= 0
            or any(a.shape != z.shape or a.dtype != bool for a in (inside, seeds, editable))
            or not inside.all() or not seeds[[0,-1]].all() or not seeds[:,[0,-1]].all()):
        raise ValueError('Expected finite heights, positive pitch and bound panel')
    rec, counts, _ = forest(z, inside, seeds)
    area = counts.reshape(z.shape)*(pitch**2/1.e6)
    locked = seeds | ~editable | (area >= 1.)
    if not np.any((area >= .16) & (area < 1.) & ~locked):
        return z.copy(), dict(visits=0, changed=0, range_m=[0., 0.])
    delta = _profile(z, area, pitch)
    delta[locked] = 0.
    visits = _fit(z.ravel(), delta.ravel(), (~locked).ravel().astype(float),
                  rec, np.flatnonzero(~seeds.ravel()), z.shape[1])
    first = z + delta
    # Correct projection chatter on the feasible surface. Remove the broad
    # boost from the original fairing pass so it cannot inflate ridge relief.
    activity = np.clip(gaussian_filter((area >= .16).astype(float), 250./pitch)/.045, 0., 1.)
    fine = gaussian_filter(first, 40./pitch)
    boost = .12*(gaussian_filter(fine, 105./pitch)-gaussian_filter(fine, 280./pitch))
    correction = np.ascontiguousarray(_fair(first, area, pitch) - activity*boost + .36*(fine-first))
    correction[locked] = 0.
    # Use the original slack once. Repeatedly shrinking tiny falls can round to zero.
    correction += delta
    visits += _fit(z.ravel(), correction.ravel(), (~locked).ravel().astype(float),
                   rec, np.flatnonzero(~seeds.ravel()), z.shape[1])
    result = z + correction
    delta = result - z
    graph, totals, _ = forest(result, inside, seeds)
    if not np.array_equal(rec, graph) or not np.array_equal(counts, totals):
        raise ValueError('Changed drainage graph')
    if not np.array_equal(result[locked], z[locked]):
        raise ValueError('Changed a fixed height')
    return result, dict(visits=visits, changed=int((result != z).sum()),
                        range_m=[float(delta.min()), float(delta.max())])
