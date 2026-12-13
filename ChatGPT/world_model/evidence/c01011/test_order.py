"""Three donor junction followed by one downstream receiver."""
import numpy as np
from world_model.canyon_gullies import contributing_cells

def test_receiver_first_input():
    receivers = np.array([2, 2, 3, 3])
    receivers_first = np.array([3, 2, 1, 0])
    np.testing.assert_array_equal(contributing_cells(receivers, receivers_first), [1, 1, 3, 4])

if __name__ == "__main__":
    test_receiver_first_input()
