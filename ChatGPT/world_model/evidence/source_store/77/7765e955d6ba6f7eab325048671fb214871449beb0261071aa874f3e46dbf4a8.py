"""Apply the independent monolithic topology oracle to refined support v3."""
import ast
from pathlib import Path
from carrand_bounded_job_v1 import PKG, run
import verify_carrand_global_growth_support_v1 as oracle

PROFILE = PKG/'profiles/carrand_global_growth_support_verified_v2.json'
oracle.PROFILE = PROFILE


if __name__ == '__main__':
    local = Path(__file__).parent; seen = set(); queue = [Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names = [node.module] if isinstance(node, ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node, ast.Import) else []
            for name in names:
                child = local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:
                    seen.add(child); queue.append(child)
    raise SystemExit(run(__file__, PROFILE, oracle.worker, extra_sources=tuple(sorted(seen))))
