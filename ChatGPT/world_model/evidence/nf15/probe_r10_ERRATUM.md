# probe_r10 erratum, 15 November 2026

`probe_r10/out/REPORT.json` field `receiving_depth_m` (and `raise_limit_m`, `anchor_above_receiving_level_m`) is wrong for the three `room_scaled` cases whose depth search did not converge in 12 steps (seeds 20261112, 20261113, 20261114). The worker reported the next iterate, not the depth of the last construct. The depth actually used is the first number of the last `iterations` entry, 29.631 m in all three (the search limit, 0.5 m inside the 30.131 m band). Heights, gates, metrics and plate are unaffected: the gates used the correct array.

Found by the independent verifier (`verify_r3`, retained failure). `centred.py` is corrected for later jobs; `verify3.py` reads the depth from `iterations`. The other five cases converged and their reported depth is correct.
