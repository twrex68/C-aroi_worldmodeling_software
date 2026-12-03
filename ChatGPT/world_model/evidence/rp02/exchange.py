"""Prerequisite: conservative interval discharge on an actual water surface.

Experimental readback adapter, not a production router. Equal-head cells form
one control volume. Storage is debited once per control volume; only its excess
can feed lower receivers. Singleton dry cells retain slope**1.1 MFD. A mismatch
with the storage solver raises rather than inventing or clipping discharge.

This tests whether existing fill_spill states can safely be coupled to MFD.
It does not resolve the storage solver's different catchment assignments.
"""
from dataclasses import dataclass

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


class ExchangeMismatch(ValueError):
    """The supplied storage state and represented interval flux disagree."""


@dataclass
class Exchange:
    labels: np.ndarray
    incoming_m3: np.ndarray
    outgoing_m3: np.ndarray
    storage_change_m3: np.ndarray
    exported_m3: float
    port_export_m3: dict
    edge_donor: np.ndarray
    edge_receiver: np.ndarray
    edge_volume_m3: np.ndarray


def interval_exchange(z, outlets, added, previous_storage, water, *, port_shares=None):
    """Use actual storage and head; reject unexplained local water transfers.

    Explicit endpoint shares apply to an equal-head control volume containing
    external ports. Without them endpoints share export equally. This fixture
    default is not an authored LP outlet allocation.
    """
    z = np.asarray(z, float)
    outlets = np.asarray(outlets, bool)
    added = np.broadcast_to(np.asarray(added, float), z.shape)
    previous = np.asarray(previous_storage, float)
    storage = np.asarray(water.storage_m3, float)
    if (z.ndim != 2 or outlets.shape != z.shape or previous.shape != z.shape
            or storage.shape != z.shape or not outlets.any()
            or not np.isfinite(z).all() or not np.isfinite(added).all()
            or not np.isfinite(previous).all() or not np.isfinite(storage).all()
            or min(added.min(), previous.min(), storage.min()) < 0.):
        raise ValueError('Finite bed, nonnegative interval volumes and ports required')
    head = np.maximum(z, np.where(np.isfinite(water.stage_m), water.stage_m, z))
    expected = (head-z)*water.spacing_m**2
    if not np.allclose(storage, expected, rtol=2.e-10, atol=1.e-6):
        raise ExchangeMismatch('Storage geometry is stale or inconsistent with current bed')
    ids = np.arange(z.size).reshape(z.shape)
    aa, bb, lengths = [], [], []
    h, w = z.shape
    for dy, dx in ((1, 0), (0, 1), (1, 1), (1, -1)):
        first = np.s_[max(0, -dy):min(h, h-dy), max(0, -dx):min(w, w-dx)]
        second = np.s_[max(0, dy):min(h, h+dy), max(0, dx):min(w, w+dx)]
        a, b = ids[first].ravel(), ids[second].ravel()
        aa.append(a)
        bb.append(b)
        lengths.append(np.full(a.size, water.spacing_m*np.hypot(dy, dx)))
    aa, bb, lengths = np.concatenate(aa), np.concatenate(bb), np.concatenate(lengths)
    equal = head.ravel()[aa] == head.ravel()[bb]
    matrix = coo_matrix((np.ones(equal.sum()), (aa[equal], bb[equal])),
                        shape=(z.size, z.size)).tocsr()
    count, labels = connected_components(matrix, directed=False)
    keep = ~equal
    a, b, distance = aa[keep], bb[keep], lengths[keep]
    reverse = head.ravel()[a] < head.ravel()[b]
    donor = np.where(reverse, b, a)
    receiver = np.where(reverse, a, b)
    keep = ~outlets.ravel()[donor]
    donor, receiver, distance = donor[keep], receiver[keep], distance[keep]
    dg, rg = labels[donor], labels[receiver]
    weights = ((head.ravel()[donor]-head.ravel()[receiver])/distance)**1.1
    totals = np.bincount(dg, weights=weights, minlength=count)
    fractions = weights/np.maximum(totals[dg], 1.e-300)
    heights = np.full(count, -np.inf)
    np.maximum.at(heights, labels, head.ravel())
    supplied = np.bincount(labels, weights=added.ravel(), minlength=count)
    change = np.bincount(labels, weights=(storage-previous).ravel(), minlength=count)
    incoming, outgoing = supplied.copy(), np.zeros(count)
    flows = np.zeros(len(donor))
    ports = np.flatnonzero(outlets.ravel())
    port_labels = labels[ports]
    port_export = {int(p): 0. for p in ports}
    shares = {} if port_shares is None else dict(port_shares)
    if set(shares)-set(port_export) or any(not np.isfinite(v) or v < 0. for v in shares.values()):
        raise ValueError('Endpoint shares must reference represented ports and be nonnegative')
    # Sort edges once; no full-grid scan per control volume.
    edge_order = np.argsort(dg, kind='stable')
    cuts = np.searchsorted(dg[edge_order], np.arange(count+1))
    tolerance = max(1.e-7, float((added+previous).sum())*2.e-11)
    for group in np.argsort(heights)[::-1]:
        amount = incoming[group]-change[group]
        if amount < -tolerance:
            raise ExchangeMismatch(
                f'Control volume {group}: incoming={incoming[group]:.12g} m3, '
                f'storage increase={change[group]:.12g} m3; deficit={-amount:.12g} m3')
        amount = max(0., amount)  # Roundoff only; substantive deficits raise above.
        endpoints = ports[port_labels == group]
        if endpoints.size:
            selected = np.array([shares.get(int(p), 1./len(endpoints)) for p in endpoints])
            if not np.isclose(selected.sum(), 1., rtol=0., atol=1.e-12):
                raise ValueError('Shares of each represented port group must sum to one')
            for p, share in zip(endpoints, selected):
                port_export[int(p)] += float(amount*share)
            outgoing[group] = amount
            continue
        edges = edge_order[cuts[group]:cuts[group+1]]
        if not len(edges):
            if amount > tolerance:
                raise ExchangeMismatch(f'Unstored terminal flux {amount:.12g} m3 in group {group}')
            continue
        outgoing[group] = amount
        flows[edges] = amount*fractions[edges]
        np.add.at(incoming, rg[edges], flows[edges])
    exported = sum(port_export.values())
    if abs(exported-float(water.exported_m3)) > tolerance:
        raise ExchangeMismatch(f'Water-solver export {water.exported_m3} differs from MFD export {exported}')
    if abs(float(change.sum())+exported-float(added.sum())) > tolerance:
        raise ExchangeMismatch('Interval water balance failed')
    return Exchange(labels.reshape(z.shape), incoming, outgoing, change, exported,
                    port_export, donor, receiver, flows)
