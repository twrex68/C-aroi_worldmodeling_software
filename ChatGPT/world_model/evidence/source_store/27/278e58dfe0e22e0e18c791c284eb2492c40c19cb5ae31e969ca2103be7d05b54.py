"""Measure full-sheet stamp/group closure and existing noise provider coverage."""
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def identity(p):
    return dict(path=p.relative_to(ROOT).as_posix(), **file_identity(p))


def contains(a, b):
    return a[0] <= b[0] < b[1] <= a[1] and a[2] <= b[2] < b[3] <= a[3]


def worker(report, profile):
    cfg = load_json(profile)
    for value in cfg['inputs'].values(): bound(value)
    proof = load_json(bound(cfg['inputs']['contexts_verified']))
    groups = load_json(bound(cfg['inputs']['global_groups']))
    assert proof['passed'] and groups['passed']
    whole = {r['group']: r for r in groups['groups']}
    binding = load_json(bound(cfg['inputs']['source_binding']))
    partition=binding['inputs']['partition'];partition_path=ROOT/partition['path']
    actual=file_identity(partition_path);assert actual['sha256']==partition['sha256']
    if 'bytes' in partition:assert actual['bytes']==partition['bytes']
    canonical=dict(partition,bytes=actual['bytes'])
    with np.load(bound(canonical), allow_pickle=False) as f:
        cls = f['cls']
    assert cls.shape == (7572, 8192)
    hill, count = ndi.label(cls == 6, np.ones((3,3), bool))
    objects = ndi.find_objects(hill)
    noises = load_json(bound(cfg['inputs']['noise_inventory']))['providers']
    rows = []
    for row in proof['regions']:
        p = load_json(bound(row['control']))
        b = p['native_bbox']; cb = p['core_bbox']
        with np.load(bound(row['payload']), allow_pickle=False) as f:
            a = {k: f[k] for k in ('cls','post_saddle_domain','upl_type','upl_group','family','candidate_growth_own')}
        assert np.array_equal(a['cls'], cls[b[0]:b[1], b[2]:b[3]])
        core = np.zeros(a['cls'].shape, bool)
        core[cb[0]-b[0]:cb[1]-b[0],cb[2]-b[2]:cb[3]-b[2]] = True
        needed = ndi.binary_dilation(core, np.ones((3,3),bool), iterations=20)
        um = a['post_saddle_domain'] & (a['upl_type'] > 0)
        closure = []
        proposed = list(b)
        for g in np.unique(a['upl_group'][needed & um & (a['upl_type']==3)]):
            gb = whole[int(g)]['bbox']
            closure.append(dict(group=int(g), global_bbox=gb, all_members_in_context=contains(b,gb)))
            proposed = [min(proposed[0],gb[0]),max(proposed[1],gb[1]),min(proposed[2],gb[2]),max(proposed[3],gb[3])]
        selected = np.unique(hill[b[0]:b[1],b[2]:b[3]][core & a['post_saddle_domain'] & (a['cls']==6)])
        selected = selected[selected > 0]
        hills = []
        for label in selected:
            y,x = objects[int(label)-1]
            hb = [y.start,y.stop,x.start,x.stop]
            padded = [max(0,y.start-4),min(7572,y.stop+4),max(0,x.start-4),min(8192,x.stop+4)]
            hills.append(dict(global_label=int(label),global_bbox=hb,contact_halo_bbox=padded,inside_context=contains(b,padded)))
            proposed = [min(proposed[0],padded[0]),max(proposed[1],padded[1]),min(proposed[2],padded[2]),max(proposed[3],padded[3])]
        names = set()
        if (um & (a['upl_type']==1)).any(): names.update(('fjord25','fjord8','fjord60'))
        if (um & (a['upl_type']==2)).any(): names.update(('upland12','upland4'))
        for code in (3,5,18):
            if (core & a['post_saddle_domain'] & (a['family']==code) & (a['upl_type']==0)).any():
                names.update(('family12','family6','family3'))
                if code==3: names.update(('familyk16','familyk8','familyk4'))
        providers = {}
        for name in sorted(names):
            candidates = [r for r in noises if r['id']==name and contains(r['native_bbox'],proposed)]
            candidates.sort(key=lambda r:((r['native_bbox'][1]-r['native_bbox'][0])*(r['native_bbox'][3]-r['native_bbox'][2]),r['control']['path']))
            providers[name] = candidates[0] if candidates else None
        rows.append(dict(initial_region=row['initial_region'], context_control=row['control'], payload=row['payload'], geometry=row['geometry'],
            native_bbox=b, core_bbox=cb, proposed_context_bbox=proposed, context_extension_required=proposed!=b,
            hill_components=hills, island_group_closure=closure, required_noise_names=sorted(names), noise_providers=providers,
            original_spatial_checks=p['preparation_context_checks'], missing_water_cells=p['missing_water_donor_cells'],
            original_owned_cells=int(a['candidate_growth_own'].sum()), context_upland_cells=int(um.sum())))
    dest = report.parent/'CARRAND_GROWTH_DRIVER_REQUIREMENTS_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],regions=rows,global_hill_components=count,
        context_extensions=[r['initial_region'] for r in rows if r['context_extension_required']],
        missing_noise_providers=[dict(initial_region=r['initial_region'],noise=n) for r in rows for n,p in r['noise_providers'].items() if p is None],
        unresolved_water_regions=[r['initial_region'] for r in rows if r['missing_water_cells']],
        full_driver_prepared=False,scope='Measured full native hill components and relevant post-pass island groups; identifies exact required source extension and saved raw-noise provider coverage. Inventory pass is not preparation approval.'))
    write_new_json(report,dict(passed=True,control=identity(dest)))
