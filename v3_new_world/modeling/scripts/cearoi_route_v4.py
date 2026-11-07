"""cearoi_route_v3 -- v2 + LEVEL-POOL LAKE STORAGE ROUTING (R81 pass-2 lever D, author: "Lake storage routing in L8").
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

cearoi_route_v2.py -- v1 + ONE-WAY LAKE GATES. v1 (pilot p1) sealed ported lake rings in BOTH
directions, so a lake's own catchment could not drain INTO it: the land behind the ring became a
sealed bowl filled up to 4.8 km that swallowed ET-61's outflow. R12/R35-5 restrict only where
water LEAVES a lake (its ports). v2: priority_flood takes `gate` (ring pixels) and `inside`
(lake pixels); a gate pixel may be entered only from an inside or gate pixel, i.e. from the lake
side. Water can flow from the catchment through the ring INTO the lake; the sea-side flood can
reach the lake only through the ungated port zone.

cearoi_route_v1.py -- L8 flow routing kernels (R74-1, R74-3), numba.

  outlets(domain)                    domain pixels 8-adjacent to non-domain or the raster edge
  priority_flood(zc, domain, outl)   Barnes-style push-once priority flood from the outlets.
                                     Deterministic tie-break by push counter. Returns the filled
                                     level F, flood parent, and visit order (F non-decreasing).
  receivers(F, parent, domain, ...)  steepest descent on F to a STRICTLY lower neighbour, else
                                     the flood parent. Every step goes to an earlier-visited
                                     pixel, so the network is acyclic by construction.
  kahn_order(rcv, domain)            topological order (sources first) for any receiver field.
  accumulate(...)                    discharge accumulation, 17 channels (16 phases + annual),
                                     with reservoir handling at reservoir exit pixels.
  steepest_raw(z, mask, ...)         raw steepest descent inside a mask (endorheic interiors),
                                     pixels with no lower neighbour become terminals.

Indexing: full-raster flat index i = y*W + x; receivers are flat indices, -1 = leaves the
domain to the SEA (outlet), -2 = TERMINAL (endorheic sink).
"""
from __future__ import annotations

import math

import numpy as np
from numba import njit

DY = np.array([-1, -1, -1, 0, 0, 1, 1, 1], np.int64)
DX = np.array([-1, 0, 1, -1, 1, -1, 0, 1], np.int64)


@njit(cache=True)
def outlets(domain):
    H, W = domain.shape
    out = np.zeros((H, W), np.bool_)
    for y in range(H):
        for x in range(W):
            if not domain[y, x]:
                continue
            if y == 0 or x == 0 or y == H - 1 or x == W - 1:
                out[y, x] = True
                continue
            for k in range(8):
                if not domain[y + DY[k], x + DX[k]]:
                    out[y, x] = True
                    break
    return out


# ---- binary heap on (level, counter) -> value ---------------------------------------
@njit(cache=True)
def _less(ka, ca, kb, cb):
    return ka < kb or (ka == kb and ca < cb)


@njit(cache=True)
def _push(hk, hc, hv, n, k, c, v):
    i = n
    hk[i] = k; hc[i] = c; hv[i] = v
    while i > 0:
        p = (i - 1) >> 1
        if _less(hk[i], hc[i], hk[p], hc[p]):
            hk[i], hk[p] = hk[p], hk[i]
            hc[i], hc[p] = hc[p], hc[i]
            hv[i], hv[p] = hv[p], hv[i]
            i = p
        else:
            break
    return n + 1


@njit(cache=True)
def _pop(hk, hc, hv, n):
    k, c, v = hk[0], hc[0], hv[0]
    n -= 1
    hk[0] = hk[n]; hc[0] = hc[n]; hv[0] = hv[n]
    i = 0
    while True:
        l = 2 * i + 1
        r = l + 1
        m = i
        if l < n and _less(hk[l], hc[l], hk[m], hc[m]):
            m = l
        if r < n and _less(hk[r], hc[r], hk[m], hc[m]):
            m = r
        if m == i:
            break
        hk[i], hk[m] = hk[m], hk[i]
        hc[i], hc[m] = hc[m], hc[i]
        hv[i], hv[m] = hv[m], hv[i]
        i = m
    return k, v, n


@njit(cache=True)
def priority_flood(zc, domain, outl, gate, inside):
    H, W = zc.shape
    N = H * W
    F = np.full(N, np.inf)
    parent = np.full(N, -1, np.int64)
    seen = np.zeros(N, np.bool_)
    nd = 0
    for y in range(H):
        for x in range(W):
            if domain[y, x]:
                nd += 1
    hk = np.empty(nd, np.float64); hc = np.empty(nd, np.int64); hv = np.empty(nd, np.int64)
    order = np.empty(nd, np.int64)
    n = 0
    cnt = 0
    for y in range(H):
        for x in range(W):
            if outl[y, x]:
                i = y * W + x
                seen[i] = True
                F[i] = zc[y, x]
                n = _push(hk, hc, hv, n, F[i], cnt, i); cnt += 1
    no = 0
    while n > 0:
        lev, i, n = _pop(hk, hc, hv, n)
        order[no] = i; no += 1
        y = i // W; x = i - y * W
        for k in range(8):
            yy = y + DY[k]; xx = x + DX[k]
            if yy < 0 or xx < 0 or yy >= H or xx >= W:
                continue
            if not domain[yy, xx]:
                continue
            j = yy * W + xx
            if seen[j]:
                continue
            if gate[yy, xx] and not (inside[y, x] or gate[y, x]):
                continue                        # a ring is entered only from the lake side
            seen[j] = True
            F[j] = max(zc[yy, xx], lev)
            parent[j] = i
            n = _push(hk, hc, hv, n, F[j], cnt, j); cnt += 1
    return F, parent, order[:no], seen


@njit(cache=True)
def receivers(F, parent, domain, outl, dy_km, dx_km):
    H, W = domain.shape
    N = H * W
    rcv = np.full(N, -3, np.int64)            # -3 = not in domain
    dd = math.hypot(dy_km, dx_km)
    dist = np.array([dd, dy_km, dd, dx_km, dx_km, dd, dy_km, dd])
    for y in range(H):
        for x in range(W):
            if not domain[y, x]:
                continue
            i = y * W + x
            if not np.isfinite(F[i]):
                rcv[i] = -2                      # unreachable (sealed): terminal
                continue
            best = -1
            bs = 0.0
            for k in range(8):
                yy = y + DY[k]; xx = x + DX[k]
                if yy < 0 or xx < 0 or yy >= H or xx >= W or not domain[yy, xx]:
                    continue
                j = yy * W + xx
                if F[j] < F[i]:
                    s = (F[i] - F[j]) / dist[k]
                    if s > bs:
                        bs = s; best = j
            if best >= 0:
                rcv[i] = best
            elif parent[i] >= 0:
                rcv[i] = parent[i]
            else:
                rcv[i] = -1 if outl[y, x] else -2
    return rcv


@njit(cache=True)
def steepest_raw(z, mask, rcv, dy_km, dx_km):
    """Inside `mask` (endorheic interiors), replace receivers by raw steepest descent on z
    restricted to mask pixels; pixels with no strictly lower mask neighbour become TERMINAL."""
    H, W = mask.shape
    dd = math.hypot(dy_km, dx_km)
    dist = np.array([dd, dy_km, dd, dx_km, dx_km, dd, dy_km, dd])
    nterm = 0
    for y in range(H):
        for x in range(W):
            if not mask[y, x]:
                continue
            i = y * W + x
            best = -1
            bs = 0.0
            for k in range(8):
                yy = y + DY[k]; xx = x + DX[k]
                if yy < 0 or xx < 0 or yy >= H or xx >= W or not mask[yy, xx]:
                    continue
                s = (z[y, x] - z[yy, xx]) / dist[k]
                if s > bs:
                    bs = s; best = yy * W + xx
            if best >= 0:
                rcv[i] = best
            else:
                rcv[i] = -2
                nterm += 1
    return nterm


@njit(cache=True)
def kahn_order(rcv, domain_flat):
    N = rcv.size
    indeg = np.zeros(N, np.int32)
    nd = 0
    for i in range(N):
        if domain_flat[i]:
            nd += 1
            r = rcv[i]
            if r >= 0:
                indeg[r] += 1
    q = np.empty(nd, np.int64)
    h = 0
    t = 0
    for i in range(N):
        if domain_flat[i] and indeg[i] == 0:
            q[t] = i; t += 1
    while h < t:
        i = q[h]; h += 1
        r = rcv[i]
        if r >= 0:
            indeg[r] -= 1
            if indeg[r] == 0:
                q[t] = r; t += 1
    return q[:t], t == nd               # False -> a cycle exists (must never happen)


@njit(cache=True)
def accumulate_annual(order, rcv, local, res_of_exit, res_rule, res_loss):
    """Annual accumulation with reservoir decisions (R74-3).
    local: m3/yr per pixel. res_of_exit[i] = reservoir id if i is a reservoir exit pixel else -1.
    res_rule[r]: 0 = decide by balance, 1 = forced spill (ruled lake). res_loss[r] = open-water
    net evaporation volume (m3/yr) over the reservoir at spill level.
    Returns acc, inflow[r], spills[r] (bool), deficit[r] (forced lakes with negative balance)."""
    N = rcv.size
    acc = np.zeros(N)
    nr = res_rule.size
    inflow = np.zeros(nr); spills = np.zeros(nr, np.bool_); deficit = np.zeros(nr)
    for t in range(order.size):
        i = order[t]
        a = acc[i] + local[i]
        r = res_of_exit[i]
        if r >= 0:
            inflow[r] = a
            net = a - res_loss[r]
            if res_rule[r] == 1:
                spills[r] = True
                if net < 0:
                    deficit[r] = -net
                a = max(net, 0.0)
            elif net >= 0.0:
                spills[r] = True
                a = net
            else:
                spills[r] = False
                a = 0.0
        acc[i] = a
        if rcv[i] >= 0 and spills_ok(r, spills):
            acc[rcv[i]] += a
    return acc, inflow, spills, deficit


@njit(cache=True)
def spills_ok(r, spills):
    return r < 0 or spills[r]


@njit(cache=True)
def accumulate_phases(order, rcv, local_ph, res_of_exit, res_loss_ph, res_spill):
    """16-phase accumulation (m3 per phase). At a spilling reservoir exit the per-phase net
    (inflow - loss) is buffered periodically: deficits carry forward around the year (two
    passes) so outflow is never negative and the annual net is conserved. Non-spilling
    reservoirs stop the flow (their water is the terminal loss)."""
    N = rcv.size
    P = local_ph.shape[1]
    acc = np.zeros((N, P), np.float32)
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
            store = 0.0
            out = np.zeros(P)
            for pas in range(2):
                for k in range(P):
                    s = store + net[k]
                    if s > 0.0:
                        out[k] = s; store = 0.0
                    else:
                        out[k] = 0.0; store = s
            for k in range(P):
                v[k] = out[k]
        for k in range(P):
            acc[i, k] = v[k]
        if rcv[i] >= 0:
            for k in range(P):
                acc[rcv[i], k] += v[k]
    return acc


@njit(cache=True)
def destinations(order, rcv, outl_flat):
    """Terminal id for every pixel: the flat index of the pixel where its water leaves (sea
    outlet with rcv -1) or stops (terminal, rcv -2). Processes downstream-first."""
    N = rcv.size
    dest = np.full(N, -1, np.int64)
    for t in range(order.size - 1, -1, -1):
        i = order[t]
        r = rcv[i]
        if r < 0:
            dest[i] = i
        else:
            dest[i] = dest[r]
    return dest


@njit(cache=True)
def strahler(order, rcv, river):
    N = rcv.size
    so = np.zeros(N, np.uint8)
    mx = np.zeros(N, np.uint8)
    nmx = np.zeros(N, np.uint8)
    for t in range(order.size):
        i = order[t]
        if not river[i]:
            continue
        if mx[i] == 0:
            so[i] = 1
        else:
            so[i] = mx[i] + 1 if nmx[i] >= 2 else mx[i]
        r = rcv[i]
        if r >= 0 and river[r]:
            if so[i] > mx[r]:
                mx[r] = so[i]; nmx[r] = 1
            elif so[i] == mx[r]:
                nmx[r] += 1
    return so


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


def qualify_transient_level_pool(level_m, storage_m3, net_input_m3,
                                 duration_s, *, sill_m, outlet_width_m,
                                 coefficient_m05_per_s, initial_storage_m3,
                                 substeps, connected_pool_verified=False):
    """Experimental explicit-storage form of the existing level-pool equation.

    NOT a depression-hierarchy or actual-terrain routing admission. Caller
    must demonstrate one connected pool at the represented stages; a flooded
    multi-pit envelope is insufficient. All terrain subclasses retain their
    varied GIS/imagery, bank, authored-feature and final morphology gates.
    Geometry is a monotone stage-storage table; no default climate, sill,
    width, loss, initial state or perpetual-water assumption is supplied.
    """
    level=np.asarray(level_m,float);volume=np.asarray(storage_m3,float)
    inputs=np.asarray(net_input_m3,float);duration=np.asarray(duration_s,float)
    if connected_pool_verified is not True:raise ValueError('Connected stage-storage geometry unqualified')
    if level.ndim!=1 or len(level)<2 or volume.shape!=level.shape or inputs.ndim!=1 or duration.shape!=inputs.shape:raise ValueError('Storage registration')
    if not all(np.isfinite(x).all() for x in (level,volume,inputs,duration)):raise ValueError('Finite storage inputs required')
    if volume[0]!=0 or np.any(np.diff(volume)<=0) or np.any(np.diff(level)<=0) or np.any(duration<=0):raise ValueError('Strict stage-storage table and positive durations required')
    if not np.isfinite(sill_m) or not level[0]<=sill_m<=level[-1]:raise ValueError('Sill must lie within verified geometry')
    if not np.isfinite(initial_storage_m3) or not 0<=initial_storage_m3<=volume[-1]:raise ValueError('Explicit initial storage within geometry required')
    if not np.isfinite(outlet_width_m) or outlet_width_m<0 or not np.isfinite(coefficient_m05_per_s) or coefficient_m05_per_s<=0:raise ValueError('Explicit outlet parameters required')
    if type(substeps) is not int or substeps<1:raise ValueError('Positive integer substeps required')
    state=float(initial_storage_m3);outflow=[];history=[state];levels=[float(np.interp(state,volume,level))];unmet=[];errors=[]
    for incoming,seconds in zip(inputs,duration):
        phase_out=phase_unmet=0.;start=state;dt=seconds/substeps
        for _ in range(substeps):
            available=state+incoming/substeps
            if available<0:
                phase_unmet-=available;state=0.;continue
            def flux(v):
                h=float(np.interp(v,volume,level))-sill_m
                return coefficient_m05_per_s*outlet_width_m*max(0.,h)**1.5
            # No extrapolation beyond measured banks, including high inflow.
            if available>volume[-1]+dt*flux(volume[-1]):raise ValueError('Water exceeds verified bank/stage coverage')
            lo=0.;hi=min(available,float(volume[-1]))
            for _ in range(80):
                mid=.5*(lo+hi)
                if mid+dt*flux(mid)>available:hi=mid
                else:lo=mid
            state=.5*(lo+hi);phase_out+=dt*flux(state)
        error=start+incoming+phase_unmet-phase_out-state
        if abs(error)>1e-8*max(1.,abs(start)+abs(incoming)+phase_out):raise RuntimeError('Unrescaled water conservation failed')
        outflow.append(phase_out);unmet.append(phase_unmet);errors.append(error);history.append(state);levels.append(float(np.interp(state,volume,level)))
    return dict(outflow_m3=np.asarray(outflow),storage_m3=np.asarray(history),level_m=np.asarray(levels),unmet_loss_m3=np.asarray(unmet),mass_error_m3=np.asarray(errors)),dict(
        status='TRANSIENT_LEVEL_POOL_EQUATION_QUALIFICATION_NOT_TERRAIN',periodic_rescaling=False,initial_storage_m3=float(initial_storage_m3),
        maximum_mass_error_m3=float(max(abs(np.asarray(errors)),default=0.)),substeps=substeps,below_sill_storage_m3=float(np.interp(sill_m,level,volume)),
        limitations=['Connected multi-pit filling/merging requires a verified hierarchy; this isolated-pool kernel does not supply one.',
        'Net inputs require separate catchment/climate/loss validation; dry phases do not create negative water storage.',
        'Outlet law and widths require site/class qualification; no shallow pool or authored-feature change is approved.'])
