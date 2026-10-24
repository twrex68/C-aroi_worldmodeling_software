"""Add an approved sparse lake-bed input reader to the existing support line.

REUSE CHECK: l3_source_support_v1.py already provides selected-water datum
carry; the approved bed reader and exact payloads in ChatGPT/world_model are
the physical source. This patch adds a planet-general, read-only sparse input
interface without copying or regenerating those beds. See
ChatGPT/world_model/CODE_INTEGRATION_RECORD_2026-10-19.md.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "l3_source_support_v1.py"
TARGET = SCRIPTS / "l3_source_support_v2.py"
EXPECTED = "9f52b0f388f751ee58d6beb2a89d4790cf1800324e06a5aeda568f8382dc0609"

APPEND = r'''

def approved_lake_cells(approval_path, project_root, shape):
    """Read exact approved sparse bed cells; return no terrain modification.

    Feature IDs are in an independent physical namespace. Legacy partition
    lake IDs must never be used as replacements for these IDs.
    """
    root = Path(project_root).resolve()
    approval_path = Path(approval_path).resolve()
    if not approval_path.is_relative_to(root):
        raise ValueError("Approval path lies outside project root")
    record = json.loads(approval_path.read_text(encoding="utf-8"))
    rows = record.get("accepted_lakes")
    if record.get("approved") is not True or not isinstance(rows, list) or not rows:
        raise ValueError("Approved nonempty physical-lake list required")

    def checked(ref):
        path = (root / ref["path"]).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError("Physical-lake input outside project or missing")
        if _identity(path) != ref["sha256"]:
            raise ValueError(f"Physical-lake input hash mismatch: {path}")
        return path

    for key in ("review", "plate"):
        if key in record:
            checked(record[key])

    output = []
    codes = set()
    for row in rows:
        control = json.loads(checked(row["control"]).read_text(encoding="utf-8"))
        code = int(control["code"])
        if code <= 0 or code in codes:
            raise ValueError("Physical lake codes must be distinct positive integers")
        codes.add(code)
        surface = float(row["surface_m"])
        if not np.isfinite(surface) or float(control["surface_m"]) != surface:
            raise ValueError("Approved and control water levels differ")
        y0, x0 = map(int, control["origin_native_yx"])
        h, w = map(int, control["shape"])
        if h <= 0 or w <= 0 or y0 < 0 or x0 < 0 or y0 + h > shape[0] or x0 + w > shape[1]:
            raise ValueError("Physical lake lies outside native grid")
        with np.load(checked(row["payload"]), allow_pickle=False) as payload:
            yy = np.asarray(payload["cell_y"], np.int64)
            xx = np.asarray(payload["cell_x"], np.int64)
            depth = np.asarray(payload["depth_m"], np.float64)
        if yy.ndim != 1 or yy.shape != xx.shape or yy.shape != depth.shape or yy.size == 0:
            raise ValueError("Invalid sparse physical-lake payload shape")
        if np.any(yy < 0) or np.any(yy >= h) or np.any(xx < 0) or np.any(xx >= w):
            raise ValueError("Physical lake cell outside approved control")
        if not np.isfinite(depth).all() or np.any(depth <= 0):
            raise ValueError("Physical lake depth must be finite and positive")
        flat = (yy + y0) * shape[1] + xx + x0
        if np.unique(flat).size != flat.size:
            raise ValueError("Duplicate physical-lake cell")
        if not np.isclose(float(depth.max()), float(row["maximum_depth_m"]), rtol=0, atol=1e-8):
            raise ValueError("Physical lake maximum differs from approval")
        output.append(dict(code=code, flat_index=flat, native_width=int(shape[1]), depth_m=depth, surface_m=surface,
                           control_sha256=row["control"]["sha256"], payload_sha256=row["payload"]["sha256"]))
    all_flat = np.concatenate([row["flat_index"] for row in output])
    if np.unique(all_flat).size != all_flat.size:
        raise ValueError("Approved physical lakes overlap")
    return output


def align_approved_lakes(rows, height, cls, legacy_lake_id, origin_yx=(0, 0)):
    """Check final water against approved beds; return sparse physical fields.

    The legacy IDs establish water ownership only. They are not copied into
    the independent physical feature-ID namespace.
    """
    if height.shape != cls.shape or height.shape != legacy_lake_id.shape:
        raise ValueError("Physical-lake alignment grid mismatch")
    y0, x0 = map(int, origin_yx)
    h, w = height.shape
    if y0 < 0 or x0 < 0 or h <= 0 or w <= 0:
        raise ValueError("Invalid physical-lake window")
    local_flat, codes, surfaces, beds, depths = [], [], [], [], []
    for row in rows:
        native_flat = row["flat_index"]
        native_width = row.get("native_width")
        if native_width is None:
            raise ValueError("Native grid width missing from approved row")
        yy, xx = np.divmod(native_flat, native_width)
        ly, lx = yy - y0, xx - x0
        if np.any(ly < 0) or np.any(ly >= h) or np.any(lx < 0) or np.any(lx >= w):
            raise ValueError("Approved physical lake lies outside selected window")
        flat = ly * w + lx
        surface = float(row["surface_m"])
        depth = row["depth_m"]
        source_water = (cls[ly, lx] == 2) | (legacy_lake_id[ly, lx] > 0)
        if not np.all(source_water):
            raise ValueError("Approved physical lake crosses non-lake source cells")
        if not np.allclose(height[ly, lx], surface, rtol=0, atol=1e-3):
            raise ValueError("Final water surface differs from approved physical lake")
        local_flat.append(flat)
        codes.append(np.full(flat.shape, row["code"], np.int32))
        surfaces.append(np.full(flat.shape, surface, np.float64))
        depths.append(depth)
        beds.append(surface - depth)
    return dict(flat_index=np.concatenate(local_flat), feature_id=np.concatenate(codes),
                water_surface_m=np.concatenate(surfaces), bed_elevation_m=np.concatenate(beds),
                depth_m=np.concatenate(depths))


def physical_lake_inventory(physical, area_km2, legacy_lake_id):
    """Summarize independent physical IDs without claiming routed outlets."""
    if area_km2.shape != legacy_lake_id.shape:
        raise ValueError("Physical-lake area and legacy ID grids differ")
    flat = physical["flat_index"]
    ids = physical["feature_id"]
    if (flat.ndim != 1 or np.any(flat < 0) or np.any(flat >= area_km2.size)
            or np.unique(flat).size != flat.size):
        raise ValueError("Invalid physical-lake cell indices")
    a = area_km2.ravel()[flat]
    if not np.isfinite(a).all() or np.any(a <= 0):
        raise ValueError("Invalid physical-lake cell areas")
    rows = []
    for code in np.unique(ids):
        sel = ids == code
        surface = physical["water_surface_m"][sel]
        bed = physical["bed_elevation_m"][sel]
        depth = physical["depth_m"][sel]
        weights = a[sel]
        if (not np.isfinite(surface).all() or not np.isfinite(bed).all()
                or not np.isfinite(depth).all() or np.any(depth <= 0)
                or np.max(np.abs(surface - surface[0])) > 1e-8
                or not np.allclose(surface - bed, depth, rtol=0, atol=1e-8)):
            raise ValueError("Invalid physical-lake surface, bed or depth")
        rows.append(dict(feature_id=int(code), cells=int(sel.sum()),
            area_km2=float(weights.sum()), surface_m=float(surface[0]),
            bed_min_m=float(bed.min()), bed_mean_m=float(np.average(bed, weights=weights)),
            depth_mean_m=float(np.average(depth, weights=weights)),
            depth_max_m=float(depth.max()), storage_km3=float(np.sum(depth * weights) * 1e-3),
            legacy_lake_ids=[int(v) for v in np.unique(legacy_lake_id.ravel()[flat[sel]])],
            routed_outlet_qualified=False))
    return rows
'''


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: support v1 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = body.replace("Optional registered source-boundary carry; no inherited raster is edited.",
                        "Optional registered source-boundary carry and approved sparse physical-lake input.\n\n"
                        "REUSE CHECK: v1 is retained bit-for-bit before the added approved_lake_cells reader;\n"
                        "see CODE_INTEGRATION_RECORD_2026-10-19.md for source comparison and scope.", 1)
    body += APPEND
    if TARGET.exists() and sha256(TARGET.read_bytes()).hexdigest() not in {
            "7ef3103e25af6c83cfeb590c586a6f68e5c7262f4bae7d623f048c0089bbc476",
            "b6690422945e9b413474387144faea857a89967df1a4d50f588d0e93348a3788",
            "2cd39d1be13907186d8772b83cf68b7b5761336beecaa8b5767d4e6c1b37c5cc",
            "2c0491d634ba29c4f080acf1e6c473fdfec88496d696c6d642633b46dfbeb0f9"}:
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: support v2 exists with unrecognized content")
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print("support v2 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
