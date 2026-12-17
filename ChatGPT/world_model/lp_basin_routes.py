"""Resolve LP's authored basin chains to receiving waters for the block binding table.

The native label identifies the origin. Registry locators can also cover the receiver.
Endpoint coordinates are schematic October ledger witnesses. No path, internal divide
or choice of a particular Riftlands aquifer is inferred from them.
"""
from copy import deepcopy

from .contracts import ContractError


def _require(condition, message):
    if not condition:
        raise ContractError(message)


def _water_terminal(basin, leg):
    kind = leg.get('receiver_kind')
    where = f'{basin} terminal'
    _require(kind in ('bay', 'carrand', 'lake', 'sea', 'shore'), f'{where} has an unknown receiver kind')
    _require(leg.get('direction') in ('N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'), f'{where} needs a direction')
    point = leg.get('ledger_point_yx')
    _require(isinstance(point, list) and len(point) == 2 and all(type(n) is int for n in point)
             and 0 <= point[0] < 7572 and 0 <= point[1] < 8192, f'{where} has an invalid LP ledger point')
    if kind == 'lake':
        _require(type(leg.get('partition_lake_id')) is int and leg['partition_lake_id'] > 0,
                 f'{where} needs its registered lake ID')
    if kind == 'carrand':
        _require(leg.get('named_water_body') == 'carrand', f'{where} needs its Carrand identity')
    if kind == 'bay':
        _require(leg.get('bind_method') == 'ray_to_sea_as_bay_proxy', f'{where} is only a bay proxy')
    terminal = deepcopy(leg)
    terminal['kind'] = terminal.pop('receiver_kind')
    terminal['basin_chain'] = [basin]
    return terminal


def resolve_basin_routes(registry_rows):
    """Return the complete logical receiving graph keyed by LP basin ID.

    A closed basin terminates internally. An exempt Riftlands basin has no
    assigned surface terminal. A split basin can have multiple terminal records.
    Each resolved record retains the source obligation and immediate ledger legs.
    """
    by_basin = {}
    by_label = {}
    inventory = {}
    for row in registry_rows:
        if row['status'] != 'CURRENT' or 'lp' not in row['sheets']:
            continue
        oid = row['obligation_id']
        if oid in ('OBL-R127-1-Lishan', 'OBL-R127-1-Palantine'):
            inventory[oid.split('-')[-1][0]] = set(row['locator']['values'])
        if 'routing' not in row:
            continue
        route = row['routing']
        basin, label = route['basin'], route['label']
        _require(isinstance(basin, str) and len(basin) >= 2 and basin[0] in 'LP' and basin[1:].isdigit()
                 and oid.endswith('-' + basin), f'{oid} needs a matching LP basin identifier')
        _require(type(label) is int and label > 0, f'{basin} needs a positive native label')
        _require(basin not in by_basin and label not in by_label, f'Duplicate LP basin or native label: {basin}')
        status, legs = route['ledger_status'], route['legs']
        leg_counts = {'chain': 1, 'split_two_outlets': 2, 'endorheic': 0, 'unconstrained': 0, 'exempt_riftlands': 0}
        _require(isinstance(legs, list) and leg_counts.get(status) == len(legs), f'{basin} inconsistent status or legs')
        if status == 'unconstrained':
            _require((basin, label, route.get('historical_ledger_status')) == ('P2', 5693, 'endorheic'),
                     'Only the withdrawn P2 closure has an unconstrained disposition')
        if legs:
            _require(route.get('corridor_status') == 'unresolved', f'{basin} lacks the schematic corridor status')
        by_basin[basin] = dict(native_label=label, source_obligation=oid, status=status, legs=deepcopy(legs),
                              corridor_status=route.get('corridor_status'))
        for evidence in ('checked_native_candidate','confirmed_bay','rough_valley_trials'):
            if evidence in route:
                by_basin[basin][evidence] = deepcopy(route[evidence])
        by_label[label] = basin

    # The two aggregate geography rulings give independent native-label rosters.
    # They catch an omitted route even when no other basin drains into that basin.
    for prefix in ('L', 'P'):
        actual = {label for label, basin in by_label.items() if basin.startswith(prefix)}
        _require(actual and inventory.get(prefix) == actual, f'Incomplete {prefix} basin label inventory')

    def follow(basin, upstream):
        _require(basin not in upstream, 'Cycle in basin routing: ' + ' -> '.join((*upstream, basin)))
        node = by_basin[basin]
        if 'terminals' in node:
            return node['terminals']
        ends = []
        if node['status'] == 'endorheic':
            ends.append(dict(kind='closed', basin_chain=[basin]))
        for leg in node['legs']:
            _require(isinstance(leg, dict), f'{basin} needs a typed ledger leg')
            if 'receiver_basin' not in leg:
                ends.append(_water_terminal(basin, leg))
                continue
            target = leg['receiver_basin']
            _require(set(leg) == {'receiver_basin', 'receiver_label'} and isinstance(target, str) and target in by_basin
                     and type(leg['receiver_label']) is int and by_label.get(leg['receiver_label']) == target,
                     f'{basin} receiver name and native label must identify the same basin')
            _require(by_basin[target]['status'] != 'exempt_riftlands',
                     f'{basin} cannot claim a surface terminal through exempt basin {target}')
            _require(by_basin[target]['status'] != 'unconstrained',
                     f'{basin} cannot claim a terminal through unconstrained basin {target}')
            for terminal in follow(target, (*upstream, basin)):
                ends.append(dict(terminal, basin_chain=[basin, *terminal['basin_chain']]))
        if node['status'] == 'split_two_outlets':
            _require(len({(e['kind'], tuple(e.get('ledger_point_yx', ()))) for e in ends}) >= 2,
                     f'{basin} split must keep two distinct terminal outlets')
        node['terminals'] = ends
        return ends

    for basin in by_basin:
        follow(basin, ())
    return by_basin
