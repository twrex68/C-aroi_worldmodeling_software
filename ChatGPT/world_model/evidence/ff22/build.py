"""Add the two surveyed edge heights to the terminal face of each saved fixture."""
import numpy as np
import cearoi_world_stitch_lib_v1 as tiles

from diagnose import D, E, output, save, sources


def edge_correction(t, knots, heights, endpoints, endpoint_z):
    # Original interpolation is exact between its five controls. Only the
    # portions extrapolated flat from the two outside controls can change.
    return (np.interp(t, np.r_[endpoints[0], knots, endpoints[1]],
                      np.r_[endpoint_z[0], heights, endpoint_z[1]])
            - np.interp(t, knots, heights))


def construct(fields, meta, chart, sonar, indices, use_edges):
    if not use_edges:
        return fields, meta
    pitch = meta['pitch_m']
    end = 5 * pitch
    t_face = fields['shelf_face_across_m']
    face_valid = fields['shelf_face_valid']
    assert face_valid[0] and face_valid[-1]
    knots = np.arange(5) * pitch
    edges = t_face[[0, -1]]
    heights = sonar[indices(end, knots)]
    edge_z = sonar[indices(end, edges)]
    assert np.isfinite(np.r_[heights, edge_z]).all()
    dy, dx = chart['axis_rc_per_m']
    x0, y0 = chart['survey_origin_xy']
    west, north = meta['shelf_join']['bin_west_north']
    r, c = np.indices(sonar.shape)
    x = west + c + 0.5 - x0
    y = north - r - 0.5 - y0
    along = x * dx - y * dy
    across = x * dy + y * dx
    valid = fields['shelf_bed_valid']
    active = valid & (along > 4 * pitch) & ((across < 0) | (across > knots[-1]))
    image = fields['shelf_bed_m'].copy()
    image[active] += (along[active] - 4 * pitch) / pitch * edge_correction(
        across[active], knots, heights, edges, edge_z)
    face = fields['shelf_face_bed_m'].copy()
    face[face_valid] += edge_correction(t_face[face_valid], knots, heights, edges, edge_z)
    counts = fields['shelf_native_count'].ravel()
    sums = np.bincount(fields['shelf_native_index'][valid], weights=image[valid], minlength=25)
    means = np.divide(sums, counts, out=np.full(25, np.nan), where=counts > 0)
    fields = dict(fields, shelf_bed_m=image, shelf_face_bed_m=face,
                  shelf_native_bed_m=means.reshape(5, 5),
                  shelf_supported_mean_m=np.array([image[valid].mean()]))
    join = dict(meta['shelf_join'], lateral_rule=(
        'Original five strip centers and shelf center, plus the two surveyed face ends. '
        'Edge departures increase linearly over the final native pitch.'))
    meta = dict(meta, shelf_join=join, far_face_edge_controls=dict(
        across_m=edges.tolist(), bed_m=edge_z.tolist(), source='H14187',
        taper_start_m=4*pitch, face_station_m=end))
    return fields, meta


def run(out):
    records, chart, sonar, _, indices = sources()
    folder = E / 'cj22/build_r1/out'
    manifest = []
    for rec in records:
        fields, meta = tiles.read_tile(folder / rec['file'])
        assert tiles.verify_committed(folder, rec, sorted(fields)) == (True, 'ok')
        unchanged, old_meta = construct(fields, meta, chart, sonar, indices, False)
        assert old_meta == meta
        for key in fields:
            assert unchanged[key].tobytes() == fields[key].tobytes()
        corrected, info = construct(fields, meta, chart, sonar, indices, True)
        info['far_face_edge_controls']['input_tile_sha256'] = rec['file_sha256']
        manifest.append(tiles.write_tile(out, rec['tile_id'], corrected, info, sorted(corrected)))
    save(out/'JOINS.json', dict(records=manifest, null_fields_byte_exact=True))


if __name__ == '__main__':
    run(output())
