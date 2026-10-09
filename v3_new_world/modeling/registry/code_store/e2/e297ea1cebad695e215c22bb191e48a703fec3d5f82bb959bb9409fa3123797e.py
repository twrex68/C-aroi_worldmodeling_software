"""cearoi_route_v2.py -- v1 + ONE-WAY LAKE GATES. v1 (pilot p1) sealed ported lake rings in BOTH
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
