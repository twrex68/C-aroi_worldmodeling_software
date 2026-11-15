"""Correct the documented untracked-history assumption; retain the first run."""
from pathlib import Path
D=Path(__file__).resolve().parent
s=(D/'check_docs.py').read_text(encoding='utf-8')
old='consulting - claude/proposed_prompts/CEAROI_CODING_MASTER_PROMPT_2026-11-12.md'
new='ChatGPT/world_model/runbooks/nine_class_20261112/AUTHOR_MASTER_PROMPT_SOURCE.md'
assert s.count(old)==1;s=s.replace(old,new)
needle="links.append(dict(source=rel,target=target))"
replacement="""relative=resolved.relative_to(a.root).as_posix()
            tracked=subprocess.check_output(['git','ls-files','--',relative],cwd=a.root).decode('utf-8').strip()
            assert tracked or relative in names,(rel,target,'link would be missing from published checkout')
            links.append(dict(source=rel,target=target))"""
assert s.count(needle)==1;s=s.replace(needle,replacement)
with (D/'check_docs_v2.py').open('x',encoding='utf-8',newline='\n') as f:f.write(s)
