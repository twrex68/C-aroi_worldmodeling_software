import json, sys
d = json.load(open(sys.argv[1], encoding='utf-8'))
print({k: (v if not isinstance(v, (list, dict)) else '%s[%d]' % (type(v).__name__, len(v))) for k, v in d.items()})
for k in ('failures', 'errors', 'skipped', 'discovery_errors', 'load_errors'):
    for it in d.get(k, [])[:12]:
        s = it if isinstance(it, str) else ' :: '.join(str(x) for x in it)
        print(k, '|', s[:120].replace('\n', ' '), '...', s[-420:].replace('\n', ' '))
