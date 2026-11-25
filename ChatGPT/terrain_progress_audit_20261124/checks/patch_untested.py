import io
def patch(p, pairs):
    s = io.open(p, encoding='utf-8', newline='').read()
    for a, b in pairs:
        assert s.count(a) == 1, (p, a, s.count(a))
        s = s.replace(a, b)
    io.open(p, 'w', encoding='utf-8', newline='').write(s)
patch('registry_lib.py', [
    ("        hits, untested = [], 0\n", "        hits, untested = [], []\n"),
    ("                untested += 1\n", "                untested.append(o['obligation_id'])\n"),
    ("                    untested_without_locator=untested, passed=not blocking, hits=out)",
     "                    untested_without_locator=len(untested), untested_ids=untested, passed=not blocking, hits=out)"),
])
patch('obligations_gate.py', [
    ("        used |= {h['obligation_id'] for h in res['hits'] if h['flag'] == 'ACCEPTED'}\n",
     "        used |= {h['obligation_id'] for h in res['hits'] if h['flag'] == 'ACCEPTED'}\n"
     "        if res['untested_ids']:\n"
     "            w = '%d current rows on this sheet have no locator and were not tested: %s' % (len(res['untested_ids']), ', '.join(res['untested_ids']))\n"
     "            if w not in rec['warnings']:\n"
     "                rec['warnings'].append(w)\n"),
])
print('ok')
