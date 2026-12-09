"""Administrative place queries, using exactly lookup_place's parser, registry and checker."""
from pathlib import Path
from world_model.harness.replay_release import PRIMARY, MODEL, read, digest
from world_model.obligations.registry_lib import Registry, parse_place
from world_model.safe_io import write_new_json

out = Path(__file__).resolve().parent
registry = Registry(str(PRIMARY))
ledger = read(MODEL / 'obligations/records/out/LEDGER.json')
places = [r['instance'] for r in ledger['instances']]
places += [f'L{i}' for i in range(1,8)] + [f'P{i}' for i in range(1,15)]
rows = {}
for place in places:
    spec, match = parse_place(registry, place)
    query = registry.check(spec)
    rows[place] = dict(match=match, hits={h['obligation_id']:h['flag'] for h in query['hits']},
                       blocking=query['blocking'], unlocated=query['untested_ids'],
                       unresolved_corridors=query['unresolved_route_corridors'])
write_new_json(out/'LOOKUPS.json',dict(registry_sha256=digest(MODEL/'obligations/REGISTRY.json'),places=rows))
print(len(rows),'place checks')
