"""Resolved structural bodies for native landscape-history development.

These are manufactured geological scenarios, not LP place bindings or Earth
height seeds. Analytic deformed blocks give the rock body; heterogeneous rock
properties influence subsequent mechanics. No river network, valley stencil,
height-noise detail pass or dry depression fill is supplied.

Coordinates and every geological scale are in metres. The construction never
normalizes by the supplied crop, so overlapping calls sample the same body.
Effective episode durations below are development forcing, not claimed ages.
"""
import numpy as np


FAMILIES = ('canyon_mesa', 'sharp_alpine', 'hill_plain')


def _ease(value):
    t = np.clip(value, 0., 1.)
    return t*t*(3.-2.*t)


def _property_field(x, y, seed):
    """Continuous lattice heterogeneity, used exclusively for rock properties."""
    i, j = np.floor(x), np.floor(y)
    u, v = _ease(x-i), _ease(y-j)

    def value(a, b):
        h = np.sin(a*127.1+b*311.7+seed*53.13)*43758.5453123
        return 2.*(h-np.floor(h))-1.

    return ((1.-v)*((1.-u)*value(i, j)+u*value(i+1., j))+
            v*((1.-u)*value(i, j+1.)+u*value(i+1., j+1.)))


def _material(x, y, seed, faults):
    # Shared rock organization reaches from whole belts to resolved joints.
    # Like F3's complete body, a weakness affects every exposed part of the
    # rock, not a separate wall or ridge texture. It never adds to elevation.
    a, b = .82*x+.572*y, -.572*x+.82*y
    bend = 700.*_property_field(x/6500., y/6300., seed+11)
    belt = _property_field((a+bend)/4700., b/3900., seed+23)
    joints = _property_field((a+.4*bend)/1900., (b+bend)/720., seed+37)
    beds = _property_field((.39*x-.921*y)/1250., (.921*x+.39*y)/330., seed+51)
    fine = _property_field((a+bend)/550., b/180., seed+67)
    erodibility = np.exp(.70*belt+.56*joints+.29*beds+.13*fine)
    for normal, offset, width, amplitude in faults:
        distance = normal[0]*x+normal[1]*y-offset
        erodibility *= 1.+amplitude*np.exp(-.5*(distance/width)**2)
    return np.clip(erodibility, .16, 6.)


def _tectonic_elements(x, y, seed):
    """Finite linked fold culminations and fault zones, not a channel graph."""
    rng = np.random.default_rng(seed)
    folds = np.zeros_like(x)
    front_fold = np.zeros_like(x)
    faults = []
    fault_offset = np.zeros_like(x)
    # Segments overlap into coherent rock belts. Their finite strikes, dip-side
    # widths and unequal culminations avoid a periodically repeated ridge set.
    for belt, (axis, amplitude, transverse) in enumerate(
            ((13200., 690., 1950.), (20700., 1140., 2900.),
             (27900., 840., 2650.))):
        for segment in range(6):
            cy = -5500.+segment*8200.+rng.uniform(-1700., 1700.)
            cx = axis+rng.uniform(-2200., 2200.)
            angle = rng.uniform(-.46, .43)
            across = (x-cx)*np.cos(angle)+(y-cy)*np.sin(angle)
            along = -(x-cx)*np.sin(angle)+(y-cy)*np.cos(angle)
            width = transverse*rng.uniform(.75, 1.30)
            width = np.where(across < 0., width*.60, width*1.18)
            strike = rng.uniform(5900., 9500.)
            body = amplitude*rng.uniform(.65, 1.28)*np.exp(
                -(across/width)**2-(along/strike)**4)
            folds += body
            if belt == 0:
                front_fold += body
    # Fault traces continue outside the review crop. Their weak zones modify
    # future erosion; small throws move rock and its material coordinates.
    for k in range(8):
        angle = rng.uniform(-.72, .82)
        normal = (float(np.cos(angle)), float(np.sin(angle)))
        offset = float(rng.uniform(6000., 33000.))
        width = float(rng.uniform(160., 390.))
        throw = float(rng.uniform(-30., 30.))
        distance = normal[0]*x+normal[1]*y-offset
        fault_offset += .5*throw*(1.+np.tanh(distance/(3.*width)))
        faults.append((normal, offset, width, float(rng.uniform(.35, 1.15))))
    return folds, front_fold, fault_offset, faults


def construct(family, x, y, seed=17):
    """Return native body/material/forcing arrays for a development landscape.

    Recommended full domain is x/y 0..32000 m plus physical context; callers
    supply actual cell-centre coordinates. No spacing is inferred or changed.
    Material-coordinate elevation is ``B-displacement-strata_datum``. The
    returned cap contact uses that same coordinate and therefore survives pure
    uplift. The same deformation moves the body and all its contacts.
    """
    if family not in FAMILIES:
        raise ValueError('Unknown terrain family: '+str(family))
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    if x.ndim != 2 or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError('Finite two-dimensional physical coordinates required')
    folds, frontal, fault, faults = _tectonic_elements(x, y, int(seed))
    material = _material(x, y, int(seed)+101, faults)
    datum = 30.+.006*x+.0012*y
    cap = np.full(x.shape, 1.e6)

    if family == 'canyon_mesa':
        # Depositional beds raised as a block, with a faulted, embayed margin.
        # The cap is a real surviving material interval rather than a flat
        # surface pasted into the bottoms of generated valleys.
        margin = (11800.+1100.*np.sin(y/7400.+.4)+
                  630.*np.sin(y/3100.-1.1))
        across = x-margin
        uplifted = _ease((across+2200.)/5100.)
        flexure = 80.*np.exp(-((x-22500.)/10500.)**2)*np.cos(y/14300.-.3)
        deformation = uplifted*(920.+fault+flexure)
        cap = np.where(uplifted > .42, 28., 1.e6)
        soil = .45+1.8*(1.-uplifted)
        uplift = .00040*uplifted
        params = dict(erodibility=3.0e-5, diffusivity=.018,
                      weathering=.000030, critical_slope=1.25,
                      settling_velocity=.03, layer_spacing_m=155.,
                      cap_strength=5.5)
    elif family == 'sharp_alpine':
        # Multiple deforming domains, with separate culminations and asymmetric
        # forelimbs. Valleys are subsequently found by current-terrain runoff.
        regional = 300.*_ease((x-7000.)/18500.)
        deformation = folds+regional+fault*_ease((x-6500.)/8500.)
        uplifted = np.clip((folds+.4*regional)/2600., 0., 1.)
        soil = .22+1.4*np.exp(-deformation/240.)
        uplift = .00110*uplifted
        params = dict(erodibility=2.3e-5, diffusivity=.007,
                      weathering=.000016, critical_slope=1.20,
                      settling_velocity=.015, layer_spacing_m=0.,
                      cap_strength=1.)
    else:
        # Older, lower deformed rock amid receiving ground. Different strike
        # structure and substrate prevent a scaled copy of the sharp family.
        old_x, old_y = .92*x+.16*y-1800., -.16*x+.92*y+9000.
        old, _, old_fault, old_faults = _tectonic_elements(
            old_x, old_y, int(seed)+409)
        deformation = .115*old+.035*frontal+.12*old_fault
        uplifted = np.clip(deformation/320., 0., 1.)
        material = _material(old_x, old_y, int(seed)+503, old_faults)
        soil = 1.1+2.8*np.exp(-np.maximum(0., deformation)/85.)
        uplift = .000055*uplifted
        params = dict(erodibility=4.8e-5, diffusivity=.22,
                      weathering=.00015, critical_slope=.68,
                      settling_velocity=.08, layer_spacing_m=0.,
                      cap_strength=1.)

    # A retained original material surface at +100 m. Its deformed contacts
    # inherit the complete body. Exhumation later changes which bed is exposed.
    bedrock = datum+100.+deformation
    return dict(bedrock=bedrock, soil=np.broadcast_to(soil, x.shape).copy(),
                displacement=deformation, strata_datum=datum,
                material_erodibility=material, strength=1./material,
                uplift_rate=uplift,
                cap_contact=cap, parameters=params,
                metadata=dict(schema='manufactured-structural-body-v1',
                              family=family, seed=int(seed), units='m',
                              coordinate_frame='fixed local physical metres',
                              height_noise=False, river_template=False,
                              crop_independent=True,
                              limitations=[
                                  'Reduced analytic deformation, not a crustal stress solution',
                                  'Property heterogeneity represents unresolved lithology and joints',
                                  'No glacial episode or LP author controls implied']))
