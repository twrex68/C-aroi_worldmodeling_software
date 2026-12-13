"""Reattest the unchanged ordinary fjord checkpoint through the narrow source-rule bridge."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'fjord'))
from world_model.evidence.wa33.common import dispatch
import eligible
if __name__=='__main__':dispatch(eligible.run)
