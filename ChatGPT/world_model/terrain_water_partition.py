"""Opt-in interval MFD volume accounting for the existing finite-basin solver.

Dry fractions are frozen on the current bed for this split update. Reservoir
storage/merges remain in terrain_basins; this module records the supplied and
spilled packets on those SAME dry fractions. It does not infer interval flow
by rerouting against the final water surface, or evolve the bed.
"""
import numpy as np
from numba import njit


@njit(cache=True)
def _push(receivers, fractions, downstream_order, supply):
    flux = supply.copy()
    for n in downstream_order[::-1]:
        for d in range(receivers.shape[1]):
            target = receivers[n, d]
            if target >= 0:
                flux[target] += flux[n]*fractions[n, d]
    return flux


class WaterPartition:
    def __init__(self, z, outlets, added, retained, spacing, labels, count, spill_ports):
        # Import at the interface: NativeLandscape imports fill_spill lazily.
        # Reuse its exact dry MFD weights rather than implementing another set.
        from .terrain_history import _route
        self.shape = z.shape
        self.z = z.ravel()
        self.labels = labels.ravel()
        self.count = count
        self.outlets = outlets.ravel()
        graph = _route(z, outlets, spacing, np.zeros(z.shape))
        self.receivers, self.fractions, _, self.order, _, _ = graph
        self.terminals = np.all(self.receivers < 0, axis=1)
        # A changed bed may put OLD stored water in an open catchment. It is
        # released storage, not new rainfall, but still needs an actual dry
        # route to a represented terminal/port. Closed-basin stock stays stock.
        released = np.where(self.labels == 0, retained.ravel(), 0.)
        self.dry_flux_m3 = _push(self.receivers, self.fractions, self.order, added.ravel()+released)
        self.input_by_basin = np.bincount(self.labels,
            weights=np.where(self.terminals, self.dry_flux_m3, 0.)
                    +np.where(self.labels != 0, retained.ravel(), 0.),
            minlength=count+1)
        self.port_export_m3 = np.where(outlets.ravel(), self.dry_flux_m3, 0.)
        self.spill_ports = []
        seen = set()
        for inside, outside, share in (() if spill_ports is None else spill_ports):
            inside, outside, share = int(inside), int(outside), float(share)
            if (not 0 <= inside < z.size or not 0 <= outside < z.size
                    or not np.isfinite(share) or share < 0.):
                raise ValueError('Finite nonnegative shares and native spill cells required')
            iy, ix = divmod(inside, z.shape[1])
            oy, ox = divmod(outside, z.shape[1])
            if max(abs(iy-oy), abs(ix-ox)) != 1 or (inside, outside) in seen:
                raise ValueError('Unique neighboring spill-cell pairs required')
            seen.add((inside, outside))
            self.spill_ports.append((inside, outside, share))

    def spill(self, group, sill, inside, outside, excess, root):
        ports = [(a, b, share) for a, b, share in self.spill_ports
                 if root(int(self.labels[a])) == group]
        if not ports:
            ports = [(inside, outside, 1.)]
        if abs(sum(p[2] for p in ports)-1.) > 1.e-12:
            raise ValueError('Shares for an active reservoir must sum to one')
        seed = np.zeros(self.z.size)
        for a, b, share in ports:
            if (root(int(self.labels[b])) == group
                    or max(self.z[a], self.z[b]) != sill):
                raise ValueError('Configured spill must cross the active lowest saddle')
            seed[b] += share
        unit = _push(self.receivers, self.fractions, self.order, seed)
        delivery = np.bincount(self.labels,
            weights=np.where(self.terminals, unit, 0.), minlength=self.count+1)
        if abs(delivery.sum()-1.) > 2.e-12:
            raise AssertionError('Spill packet lost water on dry MFD graph')
        # A dry MFD branch can return to the spilling reservoir. Eliminate that
        # algebraic feedback by its geometric sum; record both gross departure
        # and return, never discard the returned fraction or count it as export.
        roots = np.array([root(i) for i in range(self.count+1)])
        returned = float(delivery[roots == group].sum())
        if returned >= 1.-1.e-12:
            raise ValueError('Spill has no represented net external receiver')
        amount = excess/(1.-returned)
        self.dry_flux_m3 += amount*unit
        self.port_export_m3 += np.where(self.outlets, amount*unit, 0.)
        deliveries = np.bincount(roots, weights=delivery*amount, minlength=self.count+1)
        return [(i, float(v)) for i, v in enumerate(deliveries) if v > 0.]

    def finish(self, stored, actual_labels, roots, spills, exported):
        roots = np.asarray(roots)
        expected = np.bincount(roots, weights=self.input_by_basin, minlength=self.count+1)
        # Record local control-volume balances after merges, not just a global
        # total. Internal transfers disappear only after both sides are counted.
        for item in spills:
            first, second, amount = item['from_basin'], item['to_basin'], item['volume_m3']
            expected[roots[first]] -= amount
            expected[roots[second]] += amount
        measured = np.bincount(actual_labels.ravel(), weights=stored.ravel(),
                               minlength=self.count+1)
        residual = measured-expected
        residual[0] = exported-expected[0]
        tolerance = max(1.e-7, float(self.input_by_basin.sum())*2.e-11)
        if np.max(np.abs(residual), initial=0.) > tolerance:
            raise AssertionError(('Local reservoir water balance', residual.tolist()))
        if abs(self.port_export_m3.sum()-exported) > tolerance:
            raise AssertionError('Represented endpoint flux disagrees with exported volume')
        return dict(dry_receivers=self.receivers, dry_fractions=self.fractions,
                    dry_downstream_order=self.order,
                    dry_throughflow_m3=self.dry_flux_m3.reshape(self.shape),
                    port_export_m3=self.port_export_m3.reshape(self.shape),
                    initial_basin_supply_m3=self.input_by_basin,
                    final_basin_root=roots, basin_residual_m3=residual,
                    routing_basis='interval raw-bed MFD plus explicit reservoir exchanges')
