"""Versioned coastal producer with a 50 m maximum grid spacing in either hemisphere."""
from pathlib import Path

import numpy as np
import cearoi_metric_v1 as planet
from .lp_reviewed_coast import ReviewedCoasts
from .safe_io import file_identity


class CoastalGround(ReviewedCoasts):
    """Use the least contracted parallel for the east-west pitch inside each owned strip."""

    def __init__(self, root):
        super().__init__(root)
        self.code['lp_coastal_ground.py'] = file_identity(Path(__file__))['sha256']

    def geometry(self, tile):
        y,x = tile['frontage_yx']
        centre_lat,_ = self.transform.latlon(y,x+.5)
        rows = np.arange(tile['rows'][0],tile['rows'][1]+1)
        latitudes = centre_lat - rows*(.05/planet.KM_PER_DEG)
        reference = int(rows[np.argmin(abs(latitudes))])
        # The historical field expresses the row at which EW spacing is 50 m.
        # All other rows then have the same or smaller spacing.
        return super().geometry(dict(tile,grid_south_row=reference))
