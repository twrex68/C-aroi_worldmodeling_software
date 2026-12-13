"""Run the shared physical island, block count and artificial-floor checks on the revised island."""
from pathlib import Path
from world_model.evidence.iv35 import check
from world_model.evidence.wa33.common import dispatch
check.HERE=Path(__file__).resolve().parent
if __name__=='__main__':dispatch(check.main)
