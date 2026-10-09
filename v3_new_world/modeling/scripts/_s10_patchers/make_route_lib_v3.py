"""make_route_lib_v3.py -- build cearoi_route_v3.py = cearoi_route_v2.py + LEVEL-POOL LAKE STORAGE ROUTING (R81 lever D).
v2's accumulate_phases is kept unchanged (the null path); v3 ADDS lake_level_pool(), accumulate_phases_storage() and
earth_anchor_level_pool()."""
from pathlib import Path

D = Path(__file__).resolve().parents[1]
dst = D / "cearoi_route_v3.py"
assert not dst.exists()
s = (D / "cearoi_route_v2.py").read_text(encoding="utf-8")
first = s.index('"""') + 3
s = s[:first] + """cearoi_route_v3 -- v2 + LEVEL-POOL LAKE STORAGE ROUTING (R81 pass-2 lever D, author: "Lake storage routing in L8").
v2 passes a spilling lake's per-phase net (inflow - open-water evaporation) straight through, carrying only deficits:
outflow is as flashy as inflow and a single evaporation-dominated phase drops it to zero (the Carrand, lever C:
0 to 349,000 m3/s). v3 adds, at every SPILLING reservoir exit, the standard level-pool reservoir:
    dS/dt = I(t) - E(t) - Q(S),   S = A h  (h = level above the outlet sill; A = lake area at spill level)
    Q = C_WEIR * w * h^1.5 for h > 0, else 0          (broad-crested weir, C_WEIR = 1.7 m^0.5/s, SI)
    w = W_COEF * Qbar^0.5                             (downstream hydraulic geometry, Leopold & Maddock; W_COEF = 5, declared)
solved to its PERIODIC steady state over the 16 phases (backward Euler, NSUB sub-steps per phase, Newton per step --
unconditionally stable for small, fast lakes), spun up from the mean level until the year repeats. The annual outflow
equals the annual net exactly at the periodic state (the residual is rescaled away and reported). Annual decisions
(spill / endorheic / deficit) are untouched: storage only redistributes a spilling lake's outflow in time.
Earth anchor: earth_anchor_level_pool() (Ladoga -> Neva). v2's accumulate_phases is unchanged.

""" + s[first:]
s += '''

# ============================================================== v3: LEVEL-POOL LAKE STORAGE (lever D)
C_WEIR = 1.7          # broad-crested weir coefficient, m^0.5/s (SI)
W_COEF = 5.0          # outlet width w = W_COEF * Qbar^0.5 (m, with Qbar in m3/s) -- declared
NSUB = 24             # backward-Euler sub-steps per phase
MAX_YEARS = 400
TOL = 1e-7


@njit(cache=True)
def lake_level_pool(net_ph, area_m2, sec_phase, w_coef, c_weir, nsub, max_years, tol):
    """Periodic level-pool routing of one spilling lake. net_ph: m3 per phase (inflow - evaporation), 16 values.
    Returns (out_ph m3 per phase, years to converge, closure residual before rescale, h_mean m, h_range m)."""
    P = net_ph.size
    N = 0.0
    for k in range(P):
        N += net_ph[k]
    out = np.zeros(P)
    if N <= 0.0 or area_m2 <= 0.0:
        return out, 0, 0.0, 0.0, 0.0
    qbar = N / (sec_phase * P)
    w = w_coef * np.sqrt(qbar)
    kq = c_weir * w
    h0 = (qbar / kq) ** (2.0 / 3.0)
    S = area_m2 * h0
    dt = sec_phase / nsub
    prev = np.full(P, -1.0)
    yrs = 0
    hmin, hmax, hsum = 1e30, -1e30, 0.0
    for y in range(max_years):
        yrs = y + 1
        hmin, hmax, hsum = 1e30, -1e30, 0.0
        for k in range(P):
            inflow = net_ph[k] / sec_phase
            ok = 0.0
            for j in range(nsub):
                # backward Euler: S1 = S + dt*(inflow - q(S1)); Newton on g(S1) = S1 - S - dt*inflow + dt*q(S1)
                S1 = S + dt * inflow
                for it in range(60):
                    h = S1 / area_m2
                    if h > 0.0:
                        q = kq * h ** 1.5
                        dq = 1.5 * kq * np.sqrt(h) / area_m2
                    else:
                        q = 0.0
                        dq = 0.0
                    g = S1 - S - dt * inflow + dt * q
                    d = 1.0 + dt * dq
                    step = g / d
                    S1 -= step
                    if abs(step) <= 1e-12 * (abs(S1) + area_m2):
                        break
                S = S1
                h = S / area_m2
                ok += (kq * h ** 1.5 if h > 0.0 else 0.0) * dt
                hsum += h
                if h < hmin:
                    hmin = h
                if h > hmax:
                    hmax = h
            out[k] = ok
        conv = True
        for k in range(P):
            if abs(out[k] - prev[k]) > tol * N:
                conv = False
            prev[k] = out[k]
        if conv:
            break
    tot = 0.0
    for k in range(P):
        tot += out[k]
    resid = (tot - N) / N
    if tot > 0.0:
        for k in range(P):
            out[k] *= N / tot
    return out, yrs, resid, hsum / (P * nsub), hmax - hmin


@njit(cache=True)
def accumulate_phases_storage(order, rcv, local_ph, res_of_exit, res_loss_ph, res_spill, res_area_m2, sec_phase,
                              w_coef, c_weir, nsub, max_years, tol):
    """As v2 accumulate_phases, but a SPILLING reservoir's outflow is level-pool routed (lake_level_pool) instead of
    passed through with deficit carry. Returns acc and per-reservoir diagnostics (years, residual, h_mean, h_range)."""
    N = rcv.size
    P = local_ph.shape[1]
    nr = res_spill.size
    acc = np.zeros((N, P), np.float32)
    diag = np.zeros((nr, 4))
    for t in range(order.size):
        i = order[t]
        v = np.empty(P)
        for k in range(P):
            v[k] = acc[i, k] + local_ph[i, k]
        r = res_of_exit[i]
        if r >= 0:
            if not res_spill[r]:
                for k in range(P):
                    acc[i, k] = v[k]
                continue
            net = np.empty(P)
            for k in range(P):
                net[k] = v[k] - res_loss_ph[r, k]
            out, yrs, resid, hm, hr = lake_level_pool(net, res_area_m2[r], sec_phase, w_coef, c_weir, nsub, max_years, tol)
            diag[r, 0] = yrs; diag[r, 1] = resid; diag[r, 2] = hm; diag[r, 3] = hr
            for k in range(P):
                v[k] = out[k]
        for k in range(P):
            acc[i, k] = v[k]
        if rcv[i] >= 0:
            for k in range(P):
                acc[rcv[i], k] += v[k]
    return acc, diag


def earth_anchor_level_pool(w_coefs=(2.5, 5.0, 10.0)):
    """Ladoga -> Neva (unregulated): A = 17,700 km2, Qbar = 2,500 m3/s; inflow a stylised snowmelt regime on Earth's
    year (peak mid-May, +-100% of the mean -- declared, order of magnitude). Observed Neva: famously even, monthly
    range roughly +-15-20%, peak July-August. Returns per w_coef: outflow half-range / mean and peak month."""
    import math
    P, sec_year = 12, 365.25 * 86400.0
    sec_phase = sec_year / P
    months = np.arange(P) + 0.5
    inflow = 2500.0 * (1.0 + 1.0 * np.cos(2 * math.pi * (months - 4.5) / 12.0))       # m3/s, peak mid-May
    net = inflow * sec_phase
    res = {}
    for wc in w_coefs:
        out, yrs, resid, hm, hr = lake_level_pool(net.astype(np.float64), 17700e6, sec_phase, wc, C_WEIR, NSUB, MAX_YEARS, TOL)
        q = out / sec_phase
        res[wc] = dict(half_range_frac=float((q.max() - q.min()) / 2 / q.mean()), peak_month=int(np.argmax(q)) + 1,
                       inflow_peak_month=5, years=int(yrs), mean_level_m=float(hm), level_range_m=float(hr))
    return res
'''
dst.write_text(s, encoding="utf-8")
print("wrote", dst.name)
