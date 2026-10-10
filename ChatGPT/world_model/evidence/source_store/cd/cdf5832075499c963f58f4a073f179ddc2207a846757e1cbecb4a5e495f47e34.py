"""Finite spherical raster footprints with outward-rounding error enclosures.

Affine degree cells integrate their coordinate-linear edges, not geodesic
corner joins. Fitted-polar squares integrate sinc(colatitude) over the pixel.
No point metric is substituted for a finite area. No file or array discovery.
"""
from dataclasses import dataclass, asdict
from fractions import Fraction
import math
import sys

from .contracts import ContractError, WorldSpec, number, positive_int
from .geometry import AffineRegistration, GeographicGrid
from .registration import FittedSouthPolarGrid


def _down(value):
    return number(math.nextafter(number(value, "area arithmetic"), -math.inf), "lower enclosure")


def _up(value):
    return number(math.nextafter(number(value, "area arithmetic"), math.inf), "upper enclosure")


@dataclass(frozen=True)
class _Interval:
    lo: float
    hi: float

    def __post_init__(self):
        number(self.lo, "interval lower")
        number(self.hi, "interval upper")
        if self.lo > self.hi:
            raise ContractError("area: reversed enclosure")

    @classmethod
    def exact(cls, value):
        value = number(value, "exact interval input")
        return cls(value, value)

    @classmethod
    def rational(cls, value):
        try:
            rounded = float(value)
        except (OverflowError, ValueError) as exc:
            raise ContractError("area: unrepresentable rational geometry") from exc
        number(rounded, "rational geometry")
        return cls(rounded, rounded) if Fraction(rounded) == value else cls(_down(rounded), _up(rounded))

    def __neg__(self):
        return _Interval(-self.hi, -self.lo)

    def __add__(self, other):
        if self.lo == self.hi == 0:
            return other
        if other.lo == other.hi == 0:
            return self
        return _Interval(_down(self.lo + other.lo), _up(self.hi + other.hi))

    def __sub__(self, other):
        return self + -other

    def __mul__(self, other):
        if self.lo == self.hi == 0 or other.lo == other.hi == 0:
            return _Interval.exact(0)
        products = [number(a*b, "area product") for a in (self.lo,self.hi) for b in (other.lo,other.hi)]
        low = _down(min(products))
        if self.lo >= 0 and other.lo >= 0:
            low = max(0., low)
        return _Interval(low, _up(max(products)))

    def __truediv__(self, other):
        if other.lo <= 0:
            raise ContractError("area: division needs strictly positive enclosure")
        if self.lo == self.hi == 0:
            return self
        values = [number(a/b,"area quotient") for a in (self.lo,self.hi) for b in (other.lo,other.hi)]
        low = _down(min(values))
        if self.lo >= 0:
            low = max(0.,low)
        return _Interval(low,_up(max(values)))

    def square(self):
        low = 0. if self.lo <= 0 <= self.hi else max(0.,_down(min(self.lo*self.lo,self.hi*self.hi)))
        return _Interval(low,_up(max(self.lo*self.lo,self.hi*self.hi)))


ZERO, ONE = _Interval.exact(0), _Interval.exact(1)
# Adjacent binary64 values bracket mathematical pi; independently tested
# against an 80-digit decimal constant. Basic operations expand one ulp.
PI = _Interval(_down(math.pi), _up(math.pi))


def _integer(n):
    return _Interval.rational(Fraction(n))


def _widen(value, remainder):
    return value + _Interval(-remainder.hi, remainder.hi)


@dataclass(frozen=True)
class AreaLimits:
    max_series_terms: int
    absolute_tolerance_m2: float
    relative_tolerance: float
    max_cells: int

    def __post_init__(self):
        positive_int(self.max_series_terms, "max_series_terms")
        positive_int(self.max_cells, "max_cells")
        if self.max_series_terms > 64 or self.max_cells > 16384:
            raise ContractError("area: hard series/cell work caps exceeded")
        absolute = number(self.absolute_tolerance_m2, "absolute_tolerance_m2")
        relative = number(self.relative_tolerance, "relative_tolerance")
        if absolute < 0 or not 0 <= relative < 1 or absolute == relative == 0:
            raise ContractError("area: positive absolute or relative tolerance required")


class AreaIntegrationError(ContractError):
    def __init__(self, message, diagnostic):
        super().__init__(message)
        self.diagnostic = diagnostic | {"passed":False}


def _cell(geometry, row, col, world, limits):
    if sys.float_info.radix != 2 or sys.float_info.mant_dig != 53:
        raise ContractError("area: binary64 arithmetic required for interval enclosures")
    if not isinstance(limits,AreaLimits) or not isinstance(world,WorldSpec):
        raise ContractError("area: explicit typed world/limits required")
    if isinstance(geometry,AffineRegistration):
        if geometry.coordinate_system != "geographic_degrees" or geometry.world_id != world.world_id:
            raise ContractError("area: degree cell frame/world mismatch")
        shape = geometry.shape
    elif isinstance(geometry,GeographicGrid):
        geometry.validate_world(world)
        shape = geometry.registration.shape
    elif isinstance(geometry,FittedSouthPolarGrid):
        if geometry.grid.world_id != world.world_id or geometry.radius_m != world.planet.radius_m:
            raise ContractError("area: polar world/radius mismatch")
        shape = geometry.grid.shape
    else:
        raise ContractError("area: supported spherical geographic or fitted-polar geometry required")
    if type(row) is not int or type(col) is not int or not 0 <= row < shape[0] or not 0 <= col < shape[1]:
        raise ContractError("area: in-range integer cell required")
    if max(row,col) >= 2**50:
        raise ContractError("area: pixel coordinate beyond exact half-pixel arithmetic support")


def _result(value, geometry, row, col, terms, method, world, limits):
    if value.lo <= 0:
        return None
    midpoint = number(value.lo/2 + value.hi/2,"cell area",positive=True)
    error = _up(max(midpoint-value.lo,value.hi-midpoint))
    # Use the lower area for a conservative relative bound; absolute tolerance
    # is exactly the supplied binary64 value. No accepted interval crosses zero.
    relative_bound = max(0.,_down(limits.relative_tolerance*value.lo)) if limits.relative_tolerance else 0.
    requested = max(limits.absolute_tolerance_m2,relative_bound)
    if error > requested:
        return None
    grid_id = geometry.grid_id if isinstance(geometry,AffineRegistration) else geometry.registration.grid_id if isinstance(geometry,GeographicGrid) else geometry.grid.grid_id
    return dict(schema="finite-spherical-cell-area-v1",grid_id=grid_id,world_id=world.world_id,radius_m=world.planet.radius_m,
                row=row,column=col,units="m2",
                area_m2=midpoint,lower_bound_m2=value.lo,upper_bound_m2=value.hi,
                absolute_error_bound_m2=error,requested_bound_m2=requested,
                series_terms=terms,method=method,passed=True,
                arithmetic_model="binary64 basic operations with outward nextafter; true-pi interval; analytic Taylor remainder")


class _SincSeries:
    def __init__(self, argument):
        self.square = argument.square()
        self.power = ONE
        self.total = ZERO

    def step(self, n):
        term = self.power / _integer(math.factorial(2*n+1))
        self.total = self.total + (term if n%2 == 0 else -term)
        self.power = self.power * self.square
        remainder = self.power / _integer(math.factorial(2*n+3))
        return _widen(self.total,remainder)


def _geographic(geometry,row,col,world,limits):
    frame = geometry if isinstance(geometry,AffineRegistration) else geometry.registration
    t = tuple(Fraction(v) for v in frame.transform)
    shift = Fraction(1,2) if frame.cell_reference == "corner" else Fraction(0)
    r,c = Fraction(row)+shift,Fraction(col)+shift
    phi = t[3]+t[4]*c+t[5]*r
    # Check mathematical affine corners before longitude normalization or
    # floating addition can hide a pole crossing. The footprint is unclipped.
    longitudes = []
    for dr in (-Fraction(1,2),Fraction(1,2)):
        for dc in (-Fraction(1,2),Fraction(1,2)):
            latitude = phi+t[4]*dc+t[5]*dr
            if not -90 <= latitude <= 90:
                raise ContractError("area: geographic cell crosses a pole; clipping required")
            longitude = t[0]+t[1]*(c+dc)+t[2]*(r+dr)
            if abs(longitude) > 360000:
                raise ContractError("area: longitude beyond explicit 1000-turn support")
            longitudes.append(longitude)
    if max(longitudes)-min(longitudes)>360:
        raise ContractError("area: overlapping longitude turns within a cell")
    determinant = abs(t[1]*t[5]-t[2]*t[4])
    base = _Interval.rational(Fraction(world.planet.radius_m)**2*determinant/Fraction(32400))*PI.square()
    theta = _Interval.rational((Fraction(90)-abs(phi))/180)*PI
    col_half = _Interval.rational(abs(t[4])/360)*PI
    row_half = _Interval.rational(abs(t[5])/360)*PI
    series = tuple(_SincSeries(a) for a in (theta,col_half,row_half))
    value = ZERO
    for n in range(limits.max_series_terms):
        cos_phi,sinc_col,sinc_row = (s.step(n) for s in series)
        value = base*theta*cos_phi*sinc_col*sinc_row
        result = _result(value,geometry,row,col,n+1,"affine-degree exact footprint integral",world,limits)
        if result:
            return result
    raise AreaIntegrationError("area: geographic enclosure did not meet tolerance",
                               dict(row=row,column=col,series_terms=limits.max_series_terms,lower_m2=value.lo,upper_m2=value.hi))


def _even_moment(center_powers, half_powers, n):
    total = ZERO
    for j in range(n+1):
        total = total + _integer(math.comb(2*n,2*j))*center_powers[n-j]*half_powers[j]/_integer(2*j+1)
    return total


def _polar(geometry,row,col,world,limits):
    x = _Interval.rational(Fraction(col)-Fraction(geometry.center_xy[0]))
    y = _Interval.rational(Fraction(row)-Fraction(geometry.center_xy[1]))
    ppd = _Interval.exact(geometry.px_per_deg_colat)
    # The farthest rectangle corner determines radial support; do not test
    # only its center or clip silently to the projection's declared boundary.
    x_extent = _Interval.exact(max(abs(x.lo),abs(x.hi)))+_Interval.exact(.5)
    y_extent = _Interval.exact(max(abs(y.lo),abs(y.hi)))+_Interval.exact(.5)
    deg_squared = (x_extent.square()+y_extent.square())/ppd.square()
    limit_squared = _Interval.exact(geometry.max_colat_deg).square()
    if deg_squared.hi > limit_squared.lo:
        raise ContractError("area: full polar cell outside declared radial support")
    alpha = PI/_integer(180)/ppd
    scale = _Interval.exact(geometry.radius_m)*alpha
    base = scale.square()
    x2,y2,h2 = (x*alpha).square(),(y*alpha).square(),(alpha/_integer(2)).square()
    qmax = (x_extent*alpha).square()+(y_extent*alpha).square()
    xp,yp,hp = [ONE],[ONE],[ONE]
    mx,my = [],[]
    qpower,total,value = ONE,ZERO,ZERO
    for n in range(limits.max_series_terms):
        mx.append(_even_moment(xp,hp,n))
        my.append(_even_moment(yp,hp,n))
        moment = ZERO
        for j in range(n+1):
            moment = moment+_integer(math.comb(n,j))*mx[j]*my[n-j]
        term = moment/_integer(math.factorial(2*n+1))
        total = total+(term if n%2 == 0 else -term)
        qpower = qpower*qmax
        remainder = qpower/_integer(math.factorial(2*n+3))
        value = base*_widen(total,remainder)
        result = _result(value,geometry,row,col,n+1,"fitted-polar integrated sinc moments",world,limits)
        if result:
            return result
        xp.append(xp[-1]*x2)
        yp.append(yp[-1]*y2)
        hp.append(hp[-1]*h2)
    raise AreaIntegrationError("area: polar enclosure did not meet tolerance",
                               dict(row=row,column=col,series_terms=limits.max_series_terms,lower_m2=value.lo,upper_m2=value.hi))


def finite_cell_area(geometry,row,col,*,world,limits):
    """Integrate the complete cell footprint on the explicit world's sphere."""
    _cell(geometry,row,col,world,limits)
    return _polar(geometry,row,col,world,limits) if isinstance(geometry,FittedSouthPolarGrid) else _geographic(geometry,row,col,world,limits)


def degree_cell_frame_from_world_pixels(frame, *, world_shape, north_deg, south_deg, west_deg, east_deg):
    """Explicit world-pixel -> degree frame; selected cells only.

    Does not certify a whole native canvas's sphere coverage. Pixel padding
    beyond the poles remains invalid and is refused by finite_cell_area.
    """
    if not isinstance(frame,AffineRegistration) or frame.coordinate_system != "world_pixels":
        raise ContractError("area adapter: explicit world-pixel affine required")
    if not isinstance(world_shape,tuple) or len(world_shape)!=2:
        raise ContractError("area adapter: immutable world shape required")
    for n in world_shape:
        positive_int(n,"world shape")
    north,south = number(north_deg,"north_deg"),number(south_deg,"south_deg")
    west,east = number(west_deg,"west_deg"),number(east_deg,"east_deg")
    if not -90 <= south < north <= 90 or not 0 < east-west <= 360:
        raise ContractError("area adapter: supported explicit world bounds required")
    t = frame.transform
    dx,dy = (east-west)/world_shape[1],(north-south)/world_shape[0]
    transform = (west+(t[0]+.5)*dx,t[1]*dx,t[2]*dx,
                 north-(t[3]+.5)*dy,-t[4]*dy,-t[5]*dy)
    return AffineRegistration(frame.grid_id,frame.world_id,frame.registration_asset_id,
                              "geographic_degrees",frame.shape,frame.cell_reference,transform)


def selected_cell_areas(geometry,cells,*,world,limits):
    """Bounded unique selection; refuse duplicates before summing any area."""
    if not isinstance(limits,AreaLimits) or not isinstance(cells,tuple) or not 1 <= len(cells) <= limits.max_cells:
        raise ContractError("area: immutable nonempty selection within explicit cell cap required")
    if any(not isinstance(p,tuple) or len(p)!=2 or any(type(v) is not int for v in p) for p in cells) or len(set(cells))!=len(cells):
        raise ContractError("area: unique integer cell pairs required")
    for row,col in cells:
        _cell(geometry,row,col,world,limits)
    rows = [finite_cell_area(geometry,row,col,world=world,limits=limits) for row,col in cells]
    # Sum binary endpoint values as exact rationals, then enclose once. This
    # avoids an O(count) accumulation of interval rounding at growing totals.
    low = _Interval.rational(sum((Fraction(row["lower_bound_m2"]) for row in rows),Fraction(0)))
    high = _Interval.rational(sum((Fraction(row["upper_bound_m2"]) for row in rows),Fraction(0)))
    total = _Interval(low.lo,high.hi)
    midpoint = number(total.lo/2+total.hi/2,"selected area",positive=True)
    error = _up(max(midpoint-total.lo,total.hi-midpoint))
    absolute = _Interval.rational(Fraction(limits.absolute_tolerance_m2)*len(rows)).lo
    relative = (_Interval.exact(limits.relative_tolerance)*_Interval.exact(total.lo)).lo
    requested = max(absolute,relative)
    if error > requested:
        raise AreaIntegrationError("area: aggregate enclosure did not meet count-scaled tolerance",
                                   dict(count=len(rows),error_bound_m2=error,requested_bound_m2=requested))
    return dict(schema="selected-spherical-cell-areas-v1",world_id=world.world_id,count=len(rows),cells=rows,
                total_area_m2=midpoint,lower_bound_m2=total.lo,upper_bound_m2=total.hi,
                absolute_error_bound_m2=error,requested_bound_m2=requested,limits=asdict(limits),passed=True,
                coverage_meaning="sum of unique complete cells; no land/lake mask fractions inferred")
