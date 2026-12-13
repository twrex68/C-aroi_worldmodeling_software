"""Resolve immutable tile products by their physical predecessor regardless of batch order."""
def active_products(rows):
    groups={}
    for row in rows:
        group=groups.setdefault(tuple(row['tile']),{})
        key=row['terrain']
        if key in group and group[key]['identity']!=row['identity']:
            raise ValueError(('One path has two numerical identities',key))
        group[key]=row
    active={}
    for k,group in groups.items():
        referenced={r.get('prior_same_window') for r in group.values()}
        heads=set(group)-referenced
        if len(heads)!=1:raise ValueError(('Competing or cyclic products',k,sorted(heads)))
        head=heads.pop();active[k]=group[head]
        seen=set();item=head
        while item in group and item not in seen:
            seen.add(item);item=group[item].get('prior_same_window')
        if seen!=set(group):raise ValueError(('Disconnected product lineage',k))
    return active
