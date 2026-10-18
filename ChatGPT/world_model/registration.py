"""Explicit continuous legacy map chains and fitted south-polar geometry.

No asset discovery, raster resampling or world constants. Pixel coordinates are
source centers; an outer corner is evaluated at (row-.5, column-.5).
"""
from dataclasses import dataclass
import math

from .contracts import ContractError, GridSpec, exact_keys, number, positive_int
from .geometry import AffineRegistration, GeographicGrid, _latlon


def _shape(value, where):
    if not isinstance(value, tuple) or len(value) != 2:
        raise ContractError(f"{where}: immutable two-dimensional shape required")
    for n in value:
        positive_int(n, where)


@dataclass(frozen=True)
class NativeRegistrationChain:
    source_shape: tuple[int, int]
    reduced_shape: tuple[int, int]
    reflect: bool
    rotation_deg: float
    crop_yxyx: tuple[int, int, int, int]
    scaled_shape: tuple[int, int]
    offset_yx: tuple[int, int]
    world_shape: tuple[int, int]
    nominal_scale: float

    def __post_init__(self):
        for key in ("source_shape", "reduced_shape", "scaled_shape", "world_shape"):
            _shape(getattr(self, key), key)
        if type(self.reflect) is not bool:
            raise ContractError("chain.reflect: boolean required")
        number(self.rotation_deg, "chain.rotation_deg")
        number(self.nominal_scale, "chain.nominal_scale", positive=True)
        if not isinstance(self.offset_yx, tuple) or len(self.offset_yx) != 2 or any(type(v) is not int for v in self.offset_yx):
            raise ContractError("chain.offset_yx: two integer offsets required")
        if not isinstance(self.crop_yxyx, tuple) or len(self.crop_yxyx) != 4 or any(type(v) is not int for v in self.crop_yxyx):
            raise ContractError("chain.crop: four integer bounds required")
        y0, y1, x0, x1 = self.crop_yxyx
        h, w = self.rotated_shape
        if not (0 <= y0 < y1 <= h and 0 <= x0 < x1 <= w):
            raise ContractError("chain.crop: empty or outside rotated frame")
        if self.scaled_shape[1] > self.world_shape[1]:
            raise ContractError("chain: scaled sheet wider than world longitude frame")

    @property
    def rotation(self):
        angle = math.radians(self.rotation_deg % 360)
        # Exact quadrants match the diagnostic's intended geometry, avoiding
        # tiny trigonometric residuals in frame sizes and boundary inversions.
        c, s = math.cos(angle), math.sin(angle)
        return (round(c), round(s)) if self.rotation_deg % 90 == 0 else (c, s)

    @property
    def rotated_shape(self):
        c, s = self.rotation
        h, w = self.reduced_shape
        return int(abs(c) * h + abs(s) * w + .5), int(abs(s) * h + abs(c) * w + .5)

    def coefficients(self):
        """GDAL-order affine coefficients in world pixels, X=column/Y=row."""
        c, s = self.rotation
        h, w = self.reduced_shape
        rh, rw = self.rotated_shape
        off_y = (h - 1) / 2 - (c * (rh - 1) + s * (rw - 1)) / 2
        off_x = (w - 1) / 2 - (-s * (rh - 1) + c * (rw - 1)) / 2
        ay, ax = h / self.source_shape[0], w / self.source_shape[1]
        by, bx = ay / 2 - .5, ax / 2 - .5
        if self.reflect:
            ax, bx = -ax, w - 1 - bx
        y0, y1, x0, x1 = self.crop_yxyx
        sy, sx = self.scaled_shape[0] / (y1 - y0), self.scaled_shape[1] / (x1 - x0)
        # Transpose the inverse sampling rotation to map source -> rotated.
        base_y = c * (by - off_y) - s * (bx - off_x)
        base_x = s * (by - off_y) + c * (bx - off_x)
        return ((base_x - x0 + .5) * sx - .5 + self.offset_yx[1], c * ax * sx, s * ay * sx,
                (base_y - y0 + .5) * sy - .5 + self.offset_yx[0], -s * ax * sy, c * ay * sy)

    def world_pixels(self, grid: GridSpec):
        if not isinstance(grid, GridSpec) or grid.shape != self.source_shape or grid.cell_reference != "center":
            raise ContractError("chain: matching center-referenced source grid required")
        return AffineRegistration(grid.grid_id, grid.world_id, grid.registration_asset_id,
                                  "world_pixels", grid.shape, "center", self.coefficients())

    def geographic(self, grid: GridSpec, *, north_deg, south_deg, west_deg, east_deg, radius_m):
        north, south = number(north_deg, "north_deg"), number(south_deg, "south_deg")
        west, east = number(west_deg, "west_deg"), number(east_deg, "east_deg")
        if not (-90 <= south < north <= 90 and 0 < east - west <= 360):
            raise ContractError("chain: explicit latitude/longitude frame bounds required")
        if grid.coordinate_system != "geographic_degrees":
            raise ContractError("chain: geographic_degrees grid adapter required")
        t = self.world_pixels(grid).transform
        dx, dy = (east - west) / self.world_shape[1], (north - south) / self.world_shape[0]
        transform = (west + (t[0] + .5) * dx, t[1] * dx, t[2] * dx,
                     north - (t[3] + .5) * dy, -t[4] * dy, -t[5] * dy)
        registration = AffineRegistration(grid.grid_id, grid.world_id, grid.registration_asset_id,
                                           "geographic_degrees", grid.shape, "center", transform)
        registration.validate_grid(grid)
        return GeographicGrid(registration, radius_m)

    @classmethod
    def from_dict(cls, doc):
        exact_keys(doc, set(cls.__dataclass_fields__), "legacy_chain")
        arrays = {"source_shape", "reduced_shape", "crop_yxyx", "scaled_shape", "offset_yx", "world_shape"}
        if any(not isinstance(doc[k], list) for k in arrays):
            raise ContractError("legacy_chain: JSON arrays required")
        return cls(**{k: tuple(v) if k in arrays else v for k, v in doc.items()})


@dataclass(frozen=True)
class FittedSouthPolarGrid:
    grid: GridSpec
    radius_m: float
    center_xy: tuple[float, float]
    px_per_deg_colat: float
    lon_rotation_deg: float
    lon_flipped: bool
    max_colat_deg: float

    def __post_init__(self):
        if not isinstance(self.grid, GridSpec) or self.grid.cell_reference != "center" or self.grid.coordinate_system != "fitted_south_polar":
            raise ContractError("polar fit: explicit fitted_south_polar center grid required")
        number(self.radius_m, "polar.radius_m", positive=True)
        number(self.px_per_deg_colat, "polar.px_per_deg_colat", positive=True)
        number(self.lon_rotation_deg, "polar.lon_rotation_deg")
        if not isinstance(self.center_xy, tuple) or len(self.center_xy) != 2:
            raise ContractError("polar.center_xy: immutable pair required")
        for v in self.center_xy:
            number(v, "polar.center_xy")
        if type(self.lon_flipped) is not bool or not 0 < number(self.max_colat_deg, "polar.max_colat_deg") < 180 - 1e-6:
            raise ContractError("polar: boolean reflection and supported colatitude required")
        # Affine handles indexing, bounds and half-pixel convention only.
        self.pixel_frame

    @property
    def pixel_frame(self):
        g = self.grid
        return AffineRegistration(g.grid_id, g.world_id, g.registration_asset_id, g.coordinate_system,
                                  g.shape, "center", (0, 1, 0, 0, 0, 1))

    @property
    def radial_m_per_px(self):
        return number(self.radius_m * math.pi / (180 * self.px_per_deg_colat), "polar.radial_scale", positive=True)

    def _local(self, row, col, reference, bounded):
        x, y = self.pixel_frame.xy(row, col, reference=reference, bounded=bounded)
        dx, dy = x - self.center_xy[0], y - self.center_xy[1]
        rho = math.hypot(dx, dy)
        colat = number(rho / self.px_per_deg_colat, "polar.colat")
        if colat > self.max_colat_deg:
            raise ContractError("polar: outside declared supported colatitude")
        return dx, dy, rho, math.radians(colat)

    def latlon(self, row, col, *, reference="center", bounded=True):
        dx, dy, rho, c = self._local(row, col, reference, bounded)
        if rho == 0:
            return -90.0, 0.0  # longitude is indeterminate at the pole; choose zero explicitly
        raw = math.degrees(math.atan2(dy, dx)) - self.lon_rotation_deg
        return _latlon(math.degrees(c) - 90, -raw if self.lon_flipped else raw)

    def row_col(self, lat, lon, *, reference="center", bounded=True):
        lat, lon = _latlon(lat, lon)
        if lat + 90 > self.max_colat_deg:
            raise ContractError("polar.inverse: outside declared supported colatitude")
        angle = math.radians((-lon if self.lon_flipped else lon) + self.lon_rotation_deg)
        rho = (lat + 90) * self.px_per_deg_colat
        x, y = self.center_xy[0] + rho * math.cos(angle), self.center_xy[1] + rho * math.sin(angle)
        return self.pixel_frame.row_col(x, y, reference=reference, bounded=bounded)

    def local_metric(self, row, col, *, reference="center", bounded=True):
        """Infinitesimal axis lengths/area, NOT finite-cell area or edge distance."""
        dx, dy, rho, c = self._local(row, col, reference, bounded)
        scale = self.radial_m_per_px
        sinc = 1.0 if c == 0 else math.sin(c) / c
        if rho == 0:
            row_m = col_m = scale  # correct the inherited zero-length singularity
        else:
            row_m = scale * math.hypot(dy / rho, sinc * dx / rho)
            col_m = scale * math.hypot(dx / rho, sinc * dy / rho)
        return {"row_step_m": number(row_m, "row_step_m", positive=True),
                "column_step_m": number(col_m, "column_step_m", positive=True),
                "local_area_m2": number(scale * scale * sinc, "local_area_m2", positive=True)}
