"""Partition a single-outlet native river strip by its first receiving trunk station."""
import numpy as np
from scipy import ndimage

from .contracts import ContractError


def need(condition, reason):
    if not condition:
        raise ContractError(reason)


def read_trunk_tile(owners, surface, tile):
    """Return a read window with source heights, an exclusive write mask and the finite halo."""
    a, b, c, d = tile['local_read_bbox']
    window = np.s_[a:c,b:d]
    own = owners[window] == tile['tile_id']
    if not own.any():
        raise ContractError('Trunk tile has no owned terrain')
    # Dilation in the cropped bbox gives the same stencil as the full grid, because
    # its bounds already include the requested halo around every owned cell.
    near = ndimage.maximum_filter(own, size=2*tile['halo_cells']+1, mode='constant', cval=False)
    read = near & (owners[window] >= 0)
    return own, read, np.where(read, surface[window], np.nan)


def plan_trunk_tiles(surface, receivers, route, chainage, span_km, halo_cells):
    """The trunk is source-to-mouth. Tile zero contains the mouth, with IDs increasing upstream."""
    need(type(span_km) in (int, float) and np.isfinite(span_km) and span_km > 0,
         'Trunk tile span must be finite and positive')
    need(type(halo_cells) is int and 1 <= halo_cells <= max(surface.shape),
         'Trunk tile needs a positive native halo within the domain size')
    finite = np.isfinite(surface)
    h, w = surface.shape
    need(receivers.shape == surface.shape and np.issubdtype(receivers.dtype,np.integer),
         'Receiver grid must index the terrain')
    need(route.ndim == 2 and route.shape[1] == 2 and np.issubdtype(route.dtype,np.integer)
         and len(route) >= 2 and chainage.shape == (len(route),)
         and np.all(np.isfinite(chainage)) and chainage[0] == 0 and np.all(np.diff(chainage)>0),
         'Expected an ordered trunk with measured increasing chainage')
    need(np.all(route>=0) and np.all(route<[h,w]), 'Trunk outside terrain')
    trunk = np.ravel_multi_index(route.T, (h,w))
    down = receivers.ravel()
    flat = surface.ravel()
    need(np.all(finite.ravel()[trunk]) and np.all(down[trunk[:-1]]==trunk[1:])
         and down[trunk[-1]]==trunk[-1] and np.all(np.diff(flat[trunk])<0),
         'Saved trunk must follow the raw receivers to its unique wet terminal')
    nodes = np.flatnonzero(finite)
    donors = nodes[nodes!=trunk[-1]]
    parent = down[donors]
    need(np.all((parent>=0)&(parent<surface.size)), 'Receiver index outside terrain')
    need(np.all(np.abs(donors//w-parent//w)<=1) and np.all(np.abs(donors%w-parent%w)<=1)
         and np.all(flat[parent]<flat[donors]), 'Every nonterminal needs an adjacent lower receiver')
    # Strictly lower receivers occur earlier in elevation order. Tag each land
    # cell with the first station it drains into, preserving sided tributaries.
    stations = np.full(surface.size, -1, np.int32)
    stations[trunk] = np.arange(len(trunk))
    for cell in nodes[np.argsort(flat[nodes],kind='stable')]:
        if stations[cell] < 0:
            stations[cell] = stations[down[cell]]
    need(np.all(stations[nodes]>=0), 'Terrain drains outside the requested trunk')
    metres_upstream = chainage[-1]-chainage
    bins = np.floor(metres_upstream/1000./span_km)
    _, by_station = np.unique(bins,return_inverse=True)
    owners = np.full(surface.size, -1, np.int32)
    owners[nodes] = by_station[stations[nodes]]
    crossings = donors[owners[donors]!=owners[parent]]
    need(np.array_equal(np.sort(crossings),np.sort(trunk[:-1][np.diff(by_station)!=0]))
         and np.all(owners[down[crossings]]==owners[crossings]-1),
         'An exit bypasses the next downstream trunk station')
    owners = owners.reshape(surface.shape)
    tiles = []
    for tile_id, limits in enumerate(ndimage.find_objects(owners+1)):
        y, x = limits
        extent = [max(0,y.start-halo_cells), max(0,x.start-halo_cells),
                  min(h,y.stop+halo_cells), min(w,x.stop+halo_cells)]
        ix = np.flatnonzero(by_station==tile_id)
        last = int(ix[-1])
        exit_index = min(last+1,len(trunk)-1)
        # Count line intervals a future <=50 m longitudinal refinement would
        # require, including the shared edge to the next tile exactly once.
        intervals = int(np.ceil(np.diff(chainage[int(ix[0]):exit_index+1])/50.).sum())
        tiles.append(dict(tile_id=tile_id,downstream_tile=tile_id-1 if tile_id else None,
                          local_read_bbox=extent, halo_cells=halo_cells,
                          first_station=int(ix[0]),last_station=last,exit_station=exit_index,
                          exit_height_m=float(flat[trunk[exit_index]]),
                          projected_50m_trunk_intervals=intervals))
    return owners, stations.reshape(surface.shape), tiles
