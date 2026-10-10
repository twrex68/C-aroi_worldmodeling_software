"""Scalar affine registration and spherical geometry with explicit origins.

No implicit Earth radius, registration files, map sizes or projection selection.
Spherical AEQD is implemented in an orthonormal 3-D basis; no external source
code is embedded. See GEOMETRY_AND_FIELDS.md for equations and primary sources.
"""
from dataclasses import dataclass
import math

from .contracts import ContractError, GridSpec, WorldSpec, exact_keys, identifier, nonempty, number


def _reference(value):
    if not isinstance(value, str) or value not in {"center", "corner"}:
        raise ContractError("coordinate reference: center or corner required")


def _latlon(lat, lon):
    lat, lon = number(lat, "latitude_deg"), number(lon, "longitude_deg")
    if not -90 <= lat <= 90:
        raise ContractError("latitude_deg: outside [-90, 90]")
    # Precision of enormous input longitudes is inadequate for local maps.
    if abs(lon) > 360000:
        raise ContractError("longitude_deg: explicitly unwrap within 1000 turns")
    return lat, (lon + 180) % 360 - 180


def _unit(lat, lon):
    lat, lon = _latlon(lat, lon)
    p, l = math.radians(lat), math.radians(lon)
    return math.cos(p) * math.cos(l), math.cos(p) * math.sin(l), math.sin(p)


def _dot(a, b):
    return math.fsum(x * y for x, y in zip(a, b))


def great_circle_m(lat1, lon1, lat2, lon2, *, radius_m):
    """Shortest surface distance; atan2(cross,dot) is stable at 0 and pi."""
    radius = number(radius_m, "radius_m", positive=True)
    a, b = _unit(lat1, lon1), _unit(lat2, lon2)
    cross = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    return number(radius * math.atan2(math.hypot(*cross), _dot(a, b)), "distance_m")


@dataclass(frozen=True)
class AffineRegistration:
    grid_id: str
    world_id: str
    registration_asset_id: str
    coordinate_system: str
    shape: tuple[int, int]
    cell_reference: str
    transform: tuple[float, ...]

    def __post_init__(self):
        GridSpec(self.grid_id, self.world_id, self.shape, self.coordinate_system,
                 self.registration_asset_id, self.cell_reference)
        if not isinstance(self.transform, tuple) or len(self.transform) != 6:
            raise ContractError("affine.transform: immutable six coefficients required")
        for t in self.transform:
            number(t, "affine.coefficient")
        a, b, c, d = self.transform[1], self.transform[2], self.transform[4], self.transform[5]
        scale = max(abs(a), abs(b), abs(c), abs(d))
        if scale == 0 or abs((a / scale) * (d / scale) - (b / scale) * (c / scale)) <= 1e-12:
            raise ContractError("affine: singular or numerically unsupported Jacobian")
        for row, col in ((0, 0), (0, self.shape[1]), (self.shape[0], 0), self.shape):
            self.xy(row, col, reference="corner")

    def validate_grid(self, grid: GridSpec):
        if not isinstance(grid, GridSpec) or any(getattr(self, k) != getattr(grid, k) for k in (
                "grid_id", "world_id", "registration_asset_id", "coordinate_system", "shape", "cell_reference")):
            raise ContractError("affine: registration and grid metadata disagree")

    def _shift(self, reference):
        _reference(reference)
        return (0.5 if reference == "center" else 0.0) - (0.5 if self.cell_reference == "center" else 0.0)

    def _check(self, row, col, reference):
        for v, n in zip((row, col), self.shape):
            if not 0 <= v <= n - (1 if reference == "center" else 0):
                raise ContractError("affine: coordinate outside grid sample bounds")

    def xy(self, row, col, *, reference="center", bounded=True):
        shift = self._shift(reference)
        row, col = number(row, "row"), number(col, "column")
        if type(bounded) is not bool:
            raise ContractError("affine.bounded: boolean required")
        if bounded:
            self._check(row, col, reference)
        r, c = row + shift, col + shift
        t = self.transform
        return (number(t[0] + t[1] * c + t[2] * r, "affine.x"),
                number(t[3] + t[4] * c + t[5] * r, "affine.y"))

    def row_col(self, x, y, *, reference="center", bounded=True):
        shift = self._shift(reference)
        x, y = number(x, "x"), number(y, "y")
        if type(bounded) is not bool:
            raise ContractError("affine.bounded: boolean required")
        t = self.transform
        scale = max(abs(t[1]), abs(t[2]), abs(t[4]), abs(t[5]))
        a, b, c, d = t[1] / scale, t[2] / scale, t[4] / scale, t[5] / scale
        dx, dy = (x - t[0]) / scale, (y - t[3]) / scale
        det = a * d - b * c
        row = number((a * dy - c * dx) / det - shift, "inverse.row")
        col = number((d * dx - b * dy) / det - shift, "inverse.column")
        if bounded:
            # Inversion can put a mathematically exact boundary a few ulps outside.
            # Clamp only a declared 1e-9 pixel tolerance; forward inputs stay strict.
            values = []
            for value, size in zip((row, col), self.shape):
                high = size - (1 if reference == "center" else 0)
                if -1e-9 <= value < 0:
                    value = 0.0
                elif high < value <= high + 1e-9:
                    value = float(high)
                values.append(value)
            row, col = values
            self._check(row, col, reference)
        return row, col

    @classmethod
    def from_dict(cls, doc):
        exact_keys(doc, {"schema", "_meta"} | set(cls.__dataclass_fields__), "affine")
        if doc["schema"] != "affine-registration-v1":
            raise ContractError("affine.schema: unsupported schema")
        nonempty(doc["_meta"], "affine._meta")
        for key in ("shape", "transform"):
            if not isinstance(doc[key], list):
                raise ContractError(f"affine.{key}: JSON array required")
        return cls(**{k: tuple(v) if k in {"shape", "transform"} else v for k, v in doc.items()
                      if k not in {"schema", "_meta"}})


@dataclass(frozen=True)
class GeographicGrid:
    registration: AffineRegistration
    radius_m: float

    def __post_init__(self):
        number(self.radius_m, "radius_m", positive=True)
        if not isinstance(self.registration, AffineRegistration) or self.registration.coordinate_system != "geographic_degrees":
            raise ContractError("geographic grid: explicit degree registration required")
        h, w = self.registration.shape
        corners = [self.registration.xy(r, c, reference="corner") for r, c in ((0, 0), (0, w), (h, 0), (h, w))]
        for lon, lat in corners:
            _latlon(lat, lon)
        if max(p[0] for p in corners) - min(p[0] for p in corners) > 360:
            raise ContractError("geographic grid: overlapping longitude turns are unsupported")

    def validate_world(self, world: WorldSpec):
        if not isinstance(world, WorldSpec) or (self.registration.world_id, self.radius_m) != (world.world_id, world.planet.radius_m):
            raise ContractError("geographic grid: world/radius mismatch")

    def latlon(self, row, col, *, reference="center", bounded=True):
        lon, lat = self.registration.xy(row, col, reference=reference, bounded=bounded)
        return _latlon(lat, lon)

    def row_col(self, lat, lon, *, reference="center", bounded=True):
        lat, lon = _latlon(lat, lon)
        h, w = self.registration.shape
        anchor = self.registration.xy(h / 2, w / 2, reference="corner")[0]
        unwrapped = anchor + (lon - anchor + 180) % 360 - 180
        return self.registration.row_col(unwrapped, lat, reference=reference, bounded=bounded)

    def cell_area_m2(self, row: int, col: int):
        """Exact spherical area only for axis-aligned longitude/latitude cells."""
        if type(row) is not int or type(col) is not int:
            raise ContractError("cell area: integer cell required")
        t = self.registration.transform
        if t[2] != 0 or t[4] != 0:
            raise ContractError("cell area: rotated degree cells require a separate area integrator")
        lon1, lat1 = self.registration.xy(row, col, reference="corner")
        lon2, lat2 = self.registration.xy(row + 1, col + 1, reference="corner")
        _latlon(lat1, lon1)
        _latlon(lat2, lon2)
        try:
            return number(self.radius_m ** 2 * abs(math.radians(lon2 - lon1)) *
                          abs(math.sin(math.radians(lat2)) - math.sin(math.radians(lat1))), "cell_area_m2")
        except OverflowError as exc:
            raise ContractError("cell_area_m2: unrepresentable spherical area") from exc


@dataclass(frozen=True)
class SphericalAEQD:
    world_id: str
    radius_m: float
    central_lat_deg: float
    central_lon_deg: float
    max_angular_distance_deg: float

    def __post_init__(self):
        identifier(self.world_id, "aeqd.world_id")
        number(self.radius_m, "aeqd.radius_m", positive=True)
        _latlon(self.central_lat_deg, self.central_lon_deg)
        limit = number(self.max_angular_distance_deg, "aeqd.max_angle_deg", positive=True)
        if limit >= 180 - 1e-6:
            raise ContractError("aeqd: explicit supported angular radius must avoid the antipodal singularity")

    def validate_world(self, world: WorldSpec):
        if not isinstance(world, WorldSpec) or (self.world_id, self.radius_m) != (world.world_id, world.planet.radius_m):
            raise ContractError("aeqd: world/radius mismatch")

    def _basis(self):
        lat, lon = _latlon(self.central_lat_deg, self.central_lon_deg)
        p, l = math.radians(lat), math.radians(lon)
        center = _unit(lat, lon)
        east = (-math.sin(l), math.cos(l), 0.0)
        north = (-math.sin(p) * math.cos(l), -math.sin(p) * math.sin(l), math.cos(p))
        return center, east, north

    def forward(self, lat, lon):
        center, east, north = self._basis()
        u = _unit(lat, lon)
        e, n, c = _dot(u, east), _dot(u, north), _dot(u, center)
        sine = math.hypot(e, n)
        angle = math.atan2(sine, c)
        if angle > math.radians(self.max_angular_distance_deg):
            raise ContractError("aeqd.forward: outside declared supported radius")
        if angle < 1e-15:
            return 0.0, 0.0
        k = self.radius_m * angle / sine
        return number(k * e, "aeqd.easting_m"), number(k * n, "aeqd.northing_m")

    def inverse(self, x_m, y_m):
        x, y = number(x_m, "aeqd.easting_m"), number(y_m, "aeqd.northing_m")
        rho = math.hypot(x, y)
        angle = rho / self.radius_m
        if not math.isfinite(angle) or angle > math.radians(self.max_angular_distance_deg):
            raise ContractError("aeqd.inverse: outside declared supported radius")
        if rho == 0:
            return _latlon(self.central_lat_deg, self.central_lon_deg)
        center, east, north = self._basis()
        co, si = math.cos(angle), math.sin(angle)
        u = tuple(co * c + si * (x / rho * e + y / rho * n) for c, e, n in zip(center, east, north))
        return math.degrees(math.atan2(u[2], math.hypot(u[0], u[1]))), (math.degrees(math.atan2(u[1], u[0])) + 180) % 360 - 180

    def area_scale_at(self, x_m, y_m):
        """Local spherical/projected area ratio, not a finite-cell area integral."""
        self.inverse(x_m, y_m)  # enforce identical coordinate/domain boundary
        angle = math.hypot(x_m, y_m) / self.radius_m
        return 1.0 if angle == 0 else math.sin(angle) / angle

    @classmethod
    def from_dict(cls, doc):
        exact_keys(doc, {"schema", "_meta"} | set(cls.__dataclass_fields__), "aeqd")
        if doc["schema"] != "spherical-aeqd-v1":
            raise ContractError("aeqd.schema: unsupported schema")
        nonempty(doc["_meta"], "aeqd._meta")
        return cls(**{k: v for k, v in doc.items() if k not in {"schema", "_meta"}})
