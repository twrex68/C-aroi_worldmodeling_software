import io, os, re, subprocess, urllib.parse
files = subprocess.check_output(['git', 'status', '--porcelain', '-uall'], text=True, encoding='utf-8').splitlines()
paths = [l[3:].strip().strip('"') for l in files]
bad = 0
for p in paths:
    if not os.path.isfile(p) or not p.lower().endswith(('.md', '.py', '.json', '.csv', '.ps1')):
        continue
    s = io.open(p, encoding='utf-8', errors='replace').read()
    if chr(0x2014) in s and 'REGISTRY' not in p and 'AGENTS_COMPARISON' not in p and 'RESULT' not in p:
        print('EM DASH', p, s.count(chr(0x2014))); bad += 1
    if p.endswith('.md'):
        for m in re.finditer(r'\]\(([^)#]+)(#[^)]*)?\)', s):
            t = m.group(1)
            if t.startswith(('http', 'mailto')):
                continue
            q = os.path.normpath(os.path.join(os.path.dirname(p), urllib.parse.unquote(t)))
            if not os.path.exists(q):
                print('BROKEN LINK', p, '->', t); bad += 1
print('files', len(paths), 'problems', bad)
