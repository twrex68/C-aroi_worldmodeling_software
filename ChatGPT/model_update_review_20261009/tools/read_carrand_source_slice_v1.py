"""Read numbered source lines without importing or executing terrain code."""
import argparse
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('path')
p.add_argument('start', type=int)
p.add_argument('end', type=int)
a = p.parse_args()
lines = Path(a.path).read_text(encoding='utf-8').splitlines()
assert 1 <= a.start <= a.end <= len(lines)
for i in range(a.start - 1, a.end):
    print(f'{i + 1}: {lines[i]}')
