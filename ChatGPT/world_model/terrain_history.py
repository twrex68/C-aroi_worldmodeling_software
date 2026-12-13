"""Persistent native-raster rock, cover and transport state.

The fluvial rock/surface update is an implicit n=1 stream-power solve on
current downhill receivers. Transport, exposure and receiver topology are
split updates and remain episode-size dependent. A long stable incision step
is not a claim of exact long-history integration. No terrain is filled to its
spill height, and no network, Earth elevation seed or final texture is stored.

Units: metres, years and solid cubic metres. The caller supplies the complete
physical domain and chooses episode subdivisions around changes in forcing.
"""
from dataclasses import asdict, dataclass
import json
from pathlib import Path

import numpy as np
from numba import njit


MOVES = np.array(((-1, 0), (1, 0), (0, -1), (0, 1),
                  (-1, -1), (-1, 1), (1, -1), (1, 1)), dtype=np.int64)


@njit(cache=True)
def _route(z, outlets, pitch, runoff):
    h, w = z.shape
    receivers = np.full((z.size, 8), -1, np.int32)
    fractions = np.zeros((z.size, 8))
    distances = np.zeros(8)
    for d in range(8):
        distances[d] = pitch * np.hypot(MOVES[d, 0], MOVES[d, 1])
    for y in range(h):
        for x in range(w):
            n = y*w+x
            if outlets[y, x]:
                continue
            total = 0.
            for d in range(8):
                r, c = y+MOVES[d, 0], x+MOVES[d, 1]
                if 0 <= r < h and 0 <= c < w:
                    slope = (z[y, x]-z[r, c])/distances[d]
                    if slope > 0.:
                        receivers[n, d] = r*w+c
                        fractions[n, d] = slope**1.1
                        total += fractions[n, d]
            if total > 0.:
                fractions[n] /= total
    order = np.argsort(z.ravel())
    area = np.full(z.size, pitch*pitch)
    q = runoff.ravel()*pitch*pitch
    for k in range(len(order)-1, -1, -1):
        n = order[k]
        for d in range(8):
            r = receivers[n, d]
            if r >= 0:
                area[r] += area[n]*fractions[n, d]
                q[r] += q[n]*fractions[n, d]
    return receivers, fractions, distances, order, area, q


@njit(cache=True)
def _unit_resistance(coordinate, strength, spacing, thickness, cap_strength, cap_contact):
    """Return the exposed unit and the next material contact below it."""
    probe = np.nextafter(coordinate, -np.inf)
    if probe >= cap_contact:
        return strength*cap_strength, cap_contact
    if spacing > 0. and thickness > 0.:
        base = np.floor(probe/spacing)*spacing
        if probe-base < thickness:
            return strength*cap_strength, base
        return strength, base+thickness
    return strength, -np.inf


@njit(cache=True)
def _incise(z, bedrock, cover, displacement, datum, strength, cap_contact,
            layer_spacing, cap_thickness, cap_strength, solid, fixed, wet,
            receivers, fractions, distances, order, area, q, coefficient,
            duration, threshold_area, receiver_stage_m=None):
    old = z.ravel()
    result = old.copy()
    fixed_flat = fixed.ravel()
    wet_flat = wet.ravel()
    k = coefficient.ravel()
    b, h = bedrock.ravel(), cover.ravel()
    offset = (displacement+datum).ravel()
    material_strength, cap = strength.ravel(), cap_contact.ravel()
    for n in order:
        if fixed_flat[n] or wet_flat[n]:
            continue
        activation = area[n]/max(area[n]+threshold_area, 1.e-30)
        rate = k[n]*np.sqrt(q[n])*activation**2
        weighted, gradient = 0., 0.
        receiver_floor = -np.inf
        for d in range(8):
            r = receivers[n, d]
            if r >= 0:
                weight = fractions[n, d]/distances[d]
                receiving = result[r]
                if receiver_stage_m is not None:
                    stage = receiver_stage_m.ravel()[r]
                    if np.isfinite(stage):
                        receiving = max(receiving, stage)
                        receiver_floor = max(receiver_floor, stage)
                weighted += weight*receiving
                gradient += weight
        if rate <= 0. or gradient <= 0.:
            continue
        equilibrium = weighted/gradient
        current, remaining = old[n], duration
        # The cover is its own finite material interval. A soft-cover K must
        # never be applied to rock after that interval has been exhausted.
        if h[n] > 0.:
            c = rate*gradient*3./solid
            proposed = equilibrium+(current-equilibrium)/(1.+c*remaining)
            if proposed >= b[n] or b[n] <= equilibrium:
                result[n] = max(b[n], proposed)
                if receiver_stage_m is not None:
                    result[n] = max(result[n], min(old[n], receiver_floor))
                continue
            elapsed = (current-b[n])/(c*(b[n]-equilibrium))
            remaining = max(0., remaining-elapsed)
            current = b[n]
        # Locate each crossing analytically for this receiver-implicit solve.
        # Iterations count actual contacts crossed, not tiny global timesteps.
        crossed = 0
        while remaining > 0. and current > equilibrium:
            resistance, next_contact = _unit_resistance(np.nextafter(current, -np.inf)-offset[n],
                material_strength[n], layer_spacing, cap_thickness, cap_strength, cap[n])
            c = rate*gradient/resistance
            proposed = equilibrium+(current-equilibrium)/(1.+c*remaining)
            contact_z = offset[n]+next_contact
            if proposed >= contact_z or contact_z <= equilibrium:
                current = proposed
                break
            elapsed = (current-contact_z)/(c*(contact_z-equilibrium))
            remaining = max(0., remaining-elapsed)
            current = contact_z
            crossed += 1
            if crossed > 4096:
                raise ValueError('Incision crossed more than 4096 actual material contacts')
        result[n] = min(old[n], current)
        if receiver_stage_m is not None:
            # Actual wet receiving heads bound incision. Dry receiver heights
            # are not rock floors; the adaptive caller handles branch changes.
            result[n] = max(result[n], min(old[n], receiver_floor))
    return result.reshape(z.shape)


@njit(cache=True)
def _carry(z, fixed, outlets, wet, receivers, fractions, order, q, supplied, settling,
           cell_area, solid_fraction):
    """Route finite supplied sediment; deposit only material actually present."""
    flux = supplied.ravel().copy()
    deposit = np.zeros(z.size)
    pending = np.zeros(z.size)
    exported = 0.
    f, out, water = fixed.ravel(), outlets.ravel(), wet.ravel()
    heights = z.ravel()
    for k in range(len(order)-1, -1, -1):
        n = order[k]
        amount = flux[n]
        if out[n]:
            exported += amount
            continue
        if water[n]:
            pending[n] += amount
            continue
        has_receiver = False
        fall = np.inf
        for d in range(8):
            r = receivers[n, d]
            if r >= 0:
                has_receiver = True
                fall = min(fall, heights[n]-heights[r])
        if not has_receiver:
            # A raw terminal is not an infinite one-cell depositional column.
            # Hold material for the finite-water basin accommodation solve.
            pending[n] += amount
            continue
        if not f[n]:
            share = -np.expm1(-settling*cell_area/max(q[n], 1.e-30))
            # An explicit transport update may not bury its own represented
            # receivers. Excess material continues through the live network.
            capacity = max(0., .3*fall*solid_fraction*cell_area)
            stored = min(amount*share, capacity)
            deposit[n] = stored
            amount -= stored
        for d in range(8):
            r = receivers[n, d]
            if r >= 0:
                flux[r] += amount*fractions[n, d]
    return deposit.reshape(z.shape), pending.reshape(z.shape), exported


@njit(cache=True)
def _soil_flux(z, cover, fixed, outlets, pitch, diffusivity, duration, solid):
    """Simultaneous conservative flux, limited by donor mobile stock."""
    h, w = z.shape
    # Four undirected faces, including diagonal faces with reduced width.
    moves = np.array(((1, 0), (0, 1), (1, 1), (1, -1)))
    sources = np.empty(z.size*4, np.int32)
    targets = np.empty(z.size*4, np.int32)
    raw = np.empty(z.size*4)
    demand = np.zeros(z.size)
    count = 0
    for y in range(h):
        for x in range(w):
            for d in range(4):
                r, c = y+moves[d, 0], x+moves[d, 1]
                if not (0 <= r < h and 0 <= c < w):
                    continue
                if fixed[y, x] and fixed[r, c]:
                    continue
                a, b = y*w+x, r*w+c
                if z[y, x] < z[r, c]:
                    a, b = b, a
                ay, ax, by, bx = a//w, a%w, b//w, b%w
                if fixed[ay, ax] or (fixed[by, bx] and not outlets[by, bx]):
                    continue
                length = pitch*np.hypot(moves[d, 0], moves[d, 1])
                slope = (z[ay, ax]-z[by, bx])/length
                availability = -np.expm1(-cover[ay, ax]/.5)
                value = diffusivity*slope*pitch*duration*availability*solid
                if d >= 2:
                    value *= .5
                sources[count], targets[count], raw[count] = a, b, value
                demand[a] += value
                count += 1
    delta = np.zeros(z.size)
    exported = 0.
    area = pitch*pitch
    for i in range(count):
        a, b = sources[i], targets[i]
        available = .25*cover.ravel()[a]*solid*area
        value = raw[i]*min(1., available/max(demand[a], 1.e-30))
        delta[a] -= value
        if outlets.ravel()[b]:
            exported += value
        else:
            delta[b] += value
    return delta.reshape(z.shape)/(area*solid), exported


@dataclass
class SolidLedger:
    uplift_m3: float = 0.
    export_m3: float = 0.
    weathered_m3: float = 0.
    incised_m3: float = 0.
    failed_m3: float = 0.
    bank_m3: float = 0.
    episodes: int = 0
    receiver_changes: int = 0


@dataclass
class WaterLedger:
    supplied_m3: float = 0.
    export_m3: float = 0.


class FlowTopologyChange(ValueError):
    """A trial interval crossed a dry receiving edge; subdivide or reject it."""

    def __init__(self, minimum_margin_m):
        self.minimum_margin_m = float(minimum_margin_m)
        super().__init__('Coupled incision reversed an active interval edge')


class NativeLandscape:
    """One complete raster landscape. Call ``evolve`` once per episode step."""
    SCHEMA = 'native-landscape-history-v1'

    def __init__(self, bedrock_m, cover_m=0., *, spacing_m=50., datum_m=0.,
                 displacement_m=0., fixed=None, outlets=None, strength=1.,
                 layer_spacing_m=0., cap_thickness_m=0., cap_strength=1.,
                 cap_contact_m=None, porosity=.3, flow_partition='single', spill_ports=None):
        bed = np.asarray(bedrock_m, dtype=float)
        if bed.ndim != 2 or min(bed.shape) < 3 or not np.isfinite(bed).all():
            raise ValueError('Finite two-dimensional native rock grid required')
        self.shape = bed.shape
        self.bedrock_m = bed.copy()
        self.cover_m = self._field(cover_m)
        self.datum_m = self._field(datum_m)
        self.displacement_m = self._field(displacement_m)
        self.strength = self._field(strength)
        self.fixed = np.zeros(self.shape, bool) if fixed is None else np.asarray(fixed, bool).copy()
        self.outlets = np.zeros(self.shape, bool) if outlets is None else np.asarray(outlets, bool).copy()
        if (self.fixed.shape != self.shape or self.outlets.shape != self.shape
                or np.any(self.outlets & ~self.fixed) or np.any(self.cover_m < 0.)
                or np.any(self.strength <= 0.) or not np.isfinite(spacing_m)
                or spacing_m <= 0. or not 0. <= porosity < 1.
                or not np.isfinite([layer_spacing_m, cap_thickness_m, cap_strength]).all()
                or layer_spacing_m < 0. or cap_thickness_m < 0. or cap_strength < 1.
                or (layer_spacing_m > 0. and cap_thickness_m > layer_spacing_m)
                or flow_partition not in ('single', 'mfd')
                or (spill_ports is not None and flow_partition != 'mfd')):
            raise ValueError('Invalid metrics, material stocks or control roles')
        self.spacing_m, self.porosity = float(spacing_m), float(porosity)
        self.layer_spacing_m, self.cap_thickness_m = float(layer_spacing_m), float(cap_thickness_m)
        self.cap_strength = float(cap_strength)
        self.flow_partition = flow_partition
        self.spill_ports = None if spill_ports is None else tuple(tuple(p) for p in spill_ports)
        self._interval_graph = None
        self._interval_runoff = None
        self.cap_contact_m = None if cap_contact_m is None else self._field(cap_contact_m)
        self.pending_solid_m3 = np.zeros(self.shape)
        self.water_storage_m3 = np.zeros(self.shape)
        self.water_stage_m = np.full(self.shape, np.nan)
        self.hydraulic_receiver = np.arange(bed.size, dtype=np.int32)
        self.water_ledger = WaterLedger()
        self._water = None
        self.bank_credit = {}
        self.time_years = 0.
        self.ledger = SolidLedger()
        self.forcing = {}
        self.last_receivers = None
        self.initial_solid_m3 = self.solid_volume_m3()
        self.fixed_surface_m = self.surface_m[self.fixed].copy()
        self.drainage_area_m2 = np.zeros(self.shape)
        self.discharge_m3_per_year = np.zeros(self.shape)
        self._water_surface_m = self.surface_m.copy() if flow_partition == 'mfd' else None

    def _field(self, value):
        out = np.broadcast_to(np.asarray(value, float), self.shape).copy()
        if not np.isfinite(out).all():
            raise ValueError('Finite native material/forcing field required')
        return out

    @property
    def surface_m(self):
        return self.bedrock_m+self.cover_m

    @property
    def material_coordinate_m(self):
        return self.bedrock_m-self.displacement_m-self.datum_m

    @property
    def solid_fraction(self):
        return 1.-self.porosity

    def resistance(self):
        q = self.material_coordinate_m
        cap = np.zeros(self.shape)
        if self.layer_spacing_m > 0. and self.cap_thickness_m > 0.:
            within = np.mod(q, self.layer_spacing_m)
            # Beds remain attached to the moving rock coordinate, not world Z.
            cap = ((within > 0.) & (within <= self.cap_thickness_m)).astype(float)
        if self.cap_contact_m is not None:
            cap = np.maximum(cap, q > self.cap_contact_m)
        return self.strength*(1.+(self.cap_strength-1.)*cap)

    def solid_volume_m3(self):
        return float(np.sum(self.bedrock_m+self.solid_fraction*self.cover_m)*self.spacing_m**2
                     +np.sum(self.pending_solid_m3))

    def check(self):
        if (self.flow_partition == 'mfd'
                and not np.array_equal(self.surface_m, self._water_surface_m)):
            raise ValueError('Stale water geometry: refresh_water after external surface changes')
        if (not np.isfinite(self.bedrock_m).all() or not np.isfinite(self.cover_m).all()
                or self.cover_m.min() < -1.e-10 or self.pending_solid_m3.min() < -1.e-7):
            raise FloatingPointError('Invalid native material stock')
        np.testing.assert_array_equal(self.surface_m[self.fixed], self.fixed_surface_m)
        residual = self.solid_volume_m3()-self.initial_solid_m3-self.ledger.uplift_m3+self.ledger.export_m3
        scale = max(1., abs(self.initial_solid_m3), self.ledger.export_m3, abs(self.ledger.uplift_m3))
        if abs(residual) > scale*2.e-10:
            raise AssertionError(('Solid-volume balance', residual, scale))
        water_residual = (self.water_storage_m3.sum()-self.water_ledger.supplied_m3
                          +self.water_ledger.export_m3)
        if abs(water_residual) > max(1.e-5, self.water_ledger.supplied_m3*2.e-10):
            raise AssertionError(('Water-volume balance', water_residual))
        return float(residual)

    def _advance_water(self, added_m3):
        """Retain actual water without changing bed or inventing an outlet."""
        added = self._field(added_m3)
        if self.flow_partition == 'mfd' and not self.outlets.any():
            raise ValueError('Coupled finite-water intervals require represented external ports')
        if not self.outlets.any():
            # A closed manufactured witness has no certified external saddle.
            # Retain its water volume without claiming a resolved stage.
            self.water_storage_m3 += added
            self.water_ledger.supplied_m3 += float(added.sum())
            self.water_stage_m.fill(np.nan)
            self._water = None
            return
        from .terrain_basins import fill_spill
        water = fill_spill(self.surface_m, self.outlets, added,
                          spacing_m=self.spacing_m, storage_m3=self.water_storage_m3,
                          flow_partition=self.flow_partition, spill_ports=self.spill_ports)
        self.water_ledger.supplied_m3 += float(added.sum())
        self.water_storage_m3 = water.storage_m3.copy()
        self.water_stage_m = water.stage_m.copy()
        self.hydraulic_receiver = water.receiver.copy()
        self.water_ledger.export_m3 += float(water.exported_m3)
        self._water = water
        if self.flow_partition == 'mfd':
            self._water_surface_m = self.surface_m.copy()

    def refresh_water(self):
        """Refresh finite storage after an external wall/body change, no new rain.

        The external operation must already account for its material movement.
        Last-interval discharge is not a new flow solve on the refreshed bed.
        """
        if self._interval_graph is not None:
            raise ValueError('Cannot refresh an unfinished coupled interval')
        self._advance_water(0.)
        return self.check()

    def route(self, runoff_m_per_year=1.):
        runoff = self._field(runoff_m_per_year)
        if np.any(runoff < 0.):
            raise ValueError('Runoff cannot be negative')
        if self.flow_partition == 'mfd':
            if self._interval_graph is None or not np.array_equal(runoff, self._interval_runoff):
                raise ValueError('Coupled discharge requires the active finite-water interval')
            graph = self._interval_graph
        else:
            graph = _route(self.surface_m, self.outlets, self.spacing_m, runoff)
        receivers, _, _, _, area, q = graph
        self.drainage_area_m2 = area.reshape(self.shape)
        self.discharge_m3_per_year = q.reshape(self.shape)
        if self.last_receivers is not None:
            self.ledger.receiver_changes += int(np.count_nonzero(np.any(receivers != self.last_receivers, axis=1)))
        self.last_receivers = receivers.copy()
        return graph

    def evolve(self, duration_years, *, uplift_m_per_year=0., erodibility=5.e-5,
               diffusivity=0., weathering_m_per_year=0., weathering_depth_m=.5,
               settling_velocity_m_per_year=.1, runoff_m_per_year=1.,
               threshold_cells=16., critical_slope=None, failure_rate_per_year=0.):
        """Advance the inherited state once; do not reset its body or drainage.

        ``erodibility`` is n=1, m=.5 stream-power K. Material resistance and
        cover alter its local value. Critical-slope failure is a reduced
        source-and-transport mechanism, not a geotechnical stability solve.
        All resolved material remains in cover, pending transport, or export.
        """
        scalars = [duration_years, diffusivity, weathering_m_per_year,
                   weathering_depth_m, settling_velocity_m_per_year, threshold_cells,
                   failure_rate_per_year]
        if (not np.isfinite(scalars).all() or duration_years <= 0. or diffusivity < 0.
                or weathering_m_per_year < 0. or weathering_depth_m <= 0.
                or settling_velocity_m_per_year < 0. or threshold_cells < 0.
                or failure_rate_per_year < 0. or (critical_slope is not None
                and (not np.isfinite(critical_slope) or critical_slope <= 0.))):
            raise ValueError('Finite physical episode parameters required')
        uplift, k, runoff = map(self._field, (uplift_m_per_year, erodibility, runoff_m_per_year))
        if np.any(k < 0.) or np.any(runoff < 0.):
            raise ValueError('Nonnegative erodibility and runoff required')
        coupled = self.flow_partition == 'mfd'
        if coupled and (self._interval_graph is not None or not self.outlets.any()):
            raise ValueError('Coupled update requires ports and no unfinished interval')
        if coupled and critical_slope is not None and failure_rate_per_year > 0.:
            raise ValueError('Legacy neighbor-collapse is not released for coupled intervals')
        dt, area, solid = duration_years, self.spacing_m**2, self.solid_fraction
        active = ~self.fixed
        change = uplift*dt*active
        self.bedrock_m += change
        self.displacement_m += change
        self.ledger.uplift_m3 += float(change.sum()*area)
        # Integrate exponential soil shielding exactly over this episode.
        weather = solid*weathering_depth_m*np.log1p(
            weathering_m_per_year*dt/(solid*weathering_depth_m)
            *np.exp(-self.cover_m/weathering_depth_m))*active
        self.bedrock_m -= weather
        self.cover_m += weather/solid
        self.ledger.weathered_m3 += float(weather.sum()*area)
        if diffusivity:
            cover_change, exported = _soil_flux(self.surface_m, self.cover_m, self.fixed,
                self.outlets, self.spacing_m, diffusivity, dt, solid)
            self.cover_m += cover_change
            self.ledger.export_m3 += float(exported)
        self._advance_water(runoff*dt*area)
        z = self.surface_m
        if coupled:
            dry = _route(z, self.outlets, self.spacing_m, runoff)
            exchange = self._water.exchange
            np.testing.assert_array_equal(dry[0], exchange['dry_receivers'])
            np.testing.assert_array_equal(dry[1], exchange['dry_fractions'])
            self._interval_graph = (exchange['dry_receivers'], exchange['dry_fractions'],
                dry[2], exchange['dry_downstream_order'], dry[4],
                exchange['dry_throughflow_m3'].ravel()/dt)
            self._interval_runoff = runoff.copy()
        graph = self.route(runoff)
        receivers, fractions, distances, order, drainage_area, q = graph
        cap = np.full(self.shape, np.inf) if self.cap_contact_m is None else self.cap_contact_m
        incision_args = (z, self.bedrock_m, self.cover_m, self.displacement_m,
            self.datum_m, self.strength, cap, self.layer_spacing_m, self.cap_thickness_m,
            self.cap_strength, solid, self.fixed, np.isfinite(self.water_stage_m),
            receivers, fractions, distances, order, drainage_area, q, k,
            dt, threshold_cells*area)
        incised = (_incise(*incision_args, self.water_stage_m) if coupled
                   else _incise(*incision_args))
        lowering = np.maximum(0., z-incised)
        soil = np.minimum(self.cover_m, lowering)
        rock = lowering-soil
        self.cover_m -= soil
        self.bedrock_m -= rock
        supply = (rock+solid*soil)*area+self.pending_solid_m3
        self.pending_solid_m3.fill(0.)
        self.ledger.incised_m3 += float(np.sum((rock+solid*soil)*area))
        if critical_slope is not None and failure_rate_per_year > 0.:
            # Material released by a steep face joins transport, rather than
            # being dumped as an obligatory channel-blocking cover column.
            current = self.surface_m
            min_neighbor = current.copy()
            for dy, dx in MOVES:
                a = np.s_[max(0, -dy):min(self.shape[0], self.shape[0]-dy),
                          max(0, -dx):min(self.shape[1], self.shape[1]-dx)]
                b = np.s_[max(0, dy):min(self.shape[0], self.shape[0]+dy),
                          max(0, dx):min(self.shape[1], self.shape[1]+dx)]
                min_neighbor[a] = np.minimum(min_neighbor[a], current[b]+critical_slope*self.spacing_m*np.hypot(dy, dx))
            collapse = np.maximum(0., current-min_neighbor)*(-np.expm1(
                -failure_rate_per_year*dt/self.resistance()))*active
            loose = np.minimum(self.cover_m, collapse)
            hard = collapse-loose
            self.cover_m -= loose
            self.bedrock_m -= hard
            released = (hard+loose*solid)*area
            supply += released
            self.ledger.failed_m3 += float(released.sum())
        # The opt-in split step keeps the actual interval flux and wet mask
        # through incision/transport. Refresh storage once material work ends.
        # The historical default still reroutes exactly as before.
        if not coupled:
            self._advance_water(0.)
        else:
            r, f = graph[:2]
            nodes, branches = np.nonzero((r >= 0) & (f > 0.))
            current = self.surface_m.ravel()
            self._last_interval_edge_margin_m = float(np.min(
                current[nodes]-current[r[nodes, branches]], initial=np.inf))
            if self._last_interval_edge_margin_m < -1.e-9:
                raise FlowTopologyChange(self._last_interval_edge_margin_m)
        receivers, fractions, _, order, _, q = self.route(runoff)
        deposit, pending, exported = _carry(self.surface_m, self.fixed, self.outlets,
            np.isfinite(self.water_stage_m),
            receivers, fractions, order, q, supply, settling_velocity_m_per_year, area, solid)
        self.cover_m += deposit/(solid*area)
        self.pending_solid_m3 += pending
        self.ledger.export_m3 += float(exported)
        if self._water is not None and np.any(self.pending_solid_m3):
            from .terrain_basins import settle_sediment
            depth = self.water_storage_m3[np.isfinite(self.water_stage_m)]/area
            mean_depth = max(.01, float(depth.mean())) if depth.size else .01
            settling_fraction = -np.expm1(-settling_velocity_m_per_year*dt/mean_depth)
            lake_deposit, retained = settle_sediment(self._water, self.surface_m,
                self.pending_solid_m3, porosity=self.porosity,
                settling_fraction=settling_fraction)
            # A mapped height control cannot acquire an automatic deposit.
            retained[self.fixed] += lake_deposit[self.fixed]
            lake_deposit[self.fixed] = 0.
            self.cover_m += lake_deposit/(solid*area)
            self.pending_solid_m3 = retained
        # Deposits displace water. Re-solve its finite storage and account for
        # any additional overflow; do not silently remove the displaced volume.
        self._advance_water(0.)
        self.time_years += float(dt)
        self.ledger.episodes += 1
        self.forcing = dict(uplift_m_per_year=uplift, erodibility=k, runoff_m_per_year=runoff,
            diffusivity=diffusivity, weathering_m_per_year=weathering_m_per_year,
            weathering_depth_m=weathering_depth_m, settling_velocity_m_per_year=settling_velocity_m_per_year,
            threshold_cells=threshold_cells, critical_slope=critical_slope,
            failure_rate_per_year=failure_rate_per_year)
        self._interval_graph = None
        self._interval_runoff = None
        return self.check()

    def save(self, path):
        if self.flow_partition == 'mfd':
            if self._interval_graph is not None:
                raise ValueError('Cannot save an unfinished coupled interval')
            self.check()
        arrays = {name: getattr(self, name) for name in ('bedrock_m', 'cover_m', 'datum_m',
            'displacement_m', 'strength', 'fixed', 'outlets', 'pending_solid_m3',
            'fixed_surface_m', 'drainage_area_m2', 'discharge_m3_per_year',
            'water_storage_m3', 'water_stage_m', 'hydraulic_receiver')}
        if self.cap_contact_m is not None:
            arrays['cap_contact_m'] = self.cap_contact_m
        if self.last_receivers is not None:
            arrays['last_receivers'] = self.last_receivers
        scalar_forcing = {}
        for name, value in self.forcing.items():
            if isinstance(value, np.ndarray):
                arrays['forcing_'+name] = value
            else:
                scalar_forcing[name] = value
        meta = dict(schema=self.SCHEMA, spacing_m=self.spacing_m, porosity=self.porosity,
            layer_spacing_m=self.layer_spacing_m, cap_thickness_m=self.cap_thickness_m,
            cap_strength=self.cap_strength, time_years=self.time_years, ledger=asdict(self.ledger),
            water_ledger=asdict(self.water_ledger),
            bank_credit=[[int(a), int(b), float(v)] for (a, b), v in sorted(self.bank_credit.items())],
            initial_solid_m3=self.initial_solid_m3, scalar_forcing=scalar_forcing)
        if self.flow_partition != 'single':
            meta.update(flow_partition=self.flow_partition, spill_ports=self.spill_ports)
        np.savez_compressed(Path(path), metadata=json.dumps(meta, allow_nan=False), **arrays)

    @classmethod
    def load(cls, path):
        with np.load(path, allow_pickle=False) as data:
            meta = json.loads(str(data['metadata']))
            if meta['schema'] != cls.SCHEMA:
                raise ValueError('Unknown native landscape restart schema')
            kwargs = {name: meta[name] for name in ('spacing_m', 'porosity', 'layer_spacing_m',
                                                   'cap_thickness_m', 'cap_strength')}
            kwargs.update({name: data[name] for name in ('datum_m', 'displacement_m', 'strength', 'fixed', 'outlets')})
            if 'cap_contact_m' in data:
                kwargs['cap_contact_m'] = data['cap_contact_m']
            if 'flow_partition' in meta:
                kwargs.update(flow_partition=meta['flow_partition'], spill_ports=meta.get('spill_ports'))
            model = cls(data['bedrock_m'], data['cover_m'], **kwargs)
            for name in ('pending_solid_m3', 'fixed_surface_m', 'drainage_area_m2', 'discharge_m3_per_year'):
                setattr(model, name, data[name].copy())
            for name in ('water_storage_m3', 'water_stage_m', 'hydraulic_receiver'):
                if name in data:
                    setattr(model, name, data[name].copy())
            model.water_ledger = WaterLedger(**meta.get('water_ledger', {}))
            model.bank_credit = {(int(a), int(b)): float(v) for a, b, v in meta.get('bank_credit', [])}
            model.last_receivers = data['last_receivers'].copy() if 'last_receivers' in data else None
            model.forcing = meta['scalar_forcing']
            model.forcing.update({name[8:]: data[name].copy() for name in data.files if name.startswith('forcing_')})
            model.initial_solid_m3 = meta['initial_solid_m3']
            model.ledger = SolidLedger(**meta['ledger'])
            model.time_years = meta['time_years']
        model.check()
        return model
