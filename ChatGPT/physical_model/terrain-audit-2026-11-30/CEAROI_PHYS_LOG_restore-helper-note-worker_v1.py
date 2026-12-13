"""Restore the parent-owned committed note without writing the Git index."""
import hashlib
import json
import subprocess
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def main(a):
    assert declared.record()['declaration']['no_world_region']
    rel='ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_LOG_physical-helper-evidence_v1.md'
    root=Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/.claude/worktrees/obligations-registry')
    result=subprocess.run(['git','-C',str(root),'show','HEAD:'+rel],capture_output=True,check=True,timeout=30)
    target=root/rel
    if target.exists():raise FileExistsError(target)
    target.write_bytes(result.stdout)
    row=dict(path=str(target.resolve()),sha256=hashlib.sha256(result.stdout).hexdigest(),bytes=len(result.stdout),
        method='git show HEAD bytes; no index mutation',exact_restore=True)
    (a.out/'CEAROI_PHYS_LOG_helper-note-restore_v1.json').write_text(json.dumps(row,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(row),flush=True)


if __name__=='__main__':dispatch(main)
