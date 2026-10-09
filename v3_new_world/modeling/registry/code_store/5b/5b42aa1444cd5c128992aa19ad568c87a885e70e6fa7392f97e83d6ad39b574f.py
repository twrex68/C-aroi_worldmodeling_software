"""agent_D: run the scratch copy of l3_mountain_lem_v24 (made by the patcher into v24/) with the project's RF.
The driver finds rf1 from its own path (parents[3]); a scratch copy would look in the wrong place, so this runner points
the module's RF / ANCH at the project's (read only) and calls main(). The tile workers import the module by name (the
spawn start passes sys.path) and never read RF."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOD = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling")
sys.path.insert(0, str(MOD / "scripts"))
sys.path.insert(0, str(HERE / "v24"))

import l3_mountain_lem_v24 as D  # noqa: E402

D.PROJECT = MOD.parents[1]
D.RF = MOD / "intermediates" / "rf1"
D.ANCH = D.RF / "dem_anchors_20260924_v1" / "anchors.json"

if __name__ == "__main__":
    sys.argv[0] = str(HERE / "v24" / "l3_mountain_lem_v24.py")
    D.main()
