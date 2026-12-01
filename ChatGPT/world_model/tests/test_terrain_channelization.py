"""Physical convergence, rather than grid direction, identifies a channel."""
import unittest
import numpy as np
from world_model.terrain_channelization import fraction


class ChannelizationTests(unittest.TestCase):
    def test_sheet_faces_do_not_receive_full_channel_incision(self):
        y, x = (np.indices((81, 81), dtype=float)-40.)*50.
        area = np.full(x.shape, 2500.)
        for angle in (0., .31, 1.12):
            plane = .4*(x*np.cos(angle)+y*np.sin(angle))
            coefficient = fraction(plane, area)
            self.assertLess(coefficient[15:-15, 15:-15].max(), .01002)

    def test_convergent_draw_and_divergent_spur_differ(self):
        y, x = (np.indices((81, 81), dtype=float)-40.)*50.
        area = np.full(x.shape, 5000.)
        valley = .15*y+.0005*x*x
        ridge = .15*y-.0005*x*x
        channel = fraction(valley, area)
        spread = fraction(ridge, area)
        self.assertGreater(channel[40, 40], .9)
        self.assertLess(spread[40, 40], .011)

    def test_a_large_trunk_remains_active_on_a_low_curvature_bed(self):
        y, x = np.indices((31, 31), dtype=float)*50.
        active = fraction(.01*y, np.full(x.shape, 20000000.))
        self.assertGreater(active[15, 15], .9)


if __name__ == '__main__':
    unittest.main()
