"""Bind three structural briefs to actual author rulings and source-use limits."""
import json
import os
from pathlib import Path
import subprocess
import sys
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    base=Path('F:/LP-terrain/ChatGPT/world_model/evidence/qr91')
    lookup=a.root/'ChatGPT/world_model/obligations/lookup_place.py'
    registry=a.root/'ChatGPT/world_model/obligations/REGISTRY.json'
    for place,label in [('LP-1','LP1'),('LP-R03','R03'),('19/63','H1963')]:
        command=[sys.executable,'-B',str(lookup),os.environ['CEAROI_ROOT'],place]
        result=subprocess.run(command,capture_output=True,check=True)
        (a.out/(label+'-RULINGS.txt')).write_bytes(result.stdout)
    specifications=[
        dict(id='canyon_mesa',world_binding_candidate='LP-1',
            author_role='High plateau country with canyons and mesas; a rough front range fading from mountain to fjordland.',
            controls=['R100-2-LP-1','R101-1-LP-1','R103-2','OBL-R151-base-rise','OBL-D126-LP-TERRAIN-DETAIL-STANDARD'],
            preserve=['Riftlands enclosure, never breached','Original cores and ridges with their uplifted local bed and prescribed relationships',
                      'Specific fjord, rift, high-plain, raised-seabed, lake-country and reviewed-plain overlaps',
                      'No imposed compass tilt for LP-1'],
            structural_construction=['Broad plateau remnants and irregular connecting cap surfaces, retaining several scales of continuity rather than one smooth radial hill.',
                'Persistent ledges, scarps and weaker slopes as separate geometric roles. Choose engineering stratigraphy only where the author has left geology open; do not copy Earth contacts.',
                'A connected main canyon and unequal tributary hierarchy with continuous grades, organic bends, junctions and headward transitions. Canyon benches connect physically to surviving cap remnants.',
                'Separate external scarps from inner canyon walls, talus/toe slopes and receiving ground. Join to the actual adjoining world terrain, not a fixed numerical collar.'],
            reject=['Periodic or equal radial gullies','Plateau cut into uniform sharp ridges everywhere','A thin clipped outer rim with an otherwise blank cap','Smooth rounded cone with added branching texture'],
            reference_scope='Wollemi named cap/external-margin/lower foothill relation for development; Grand Mesa or Flat Tops for independent broad relation. Existing permissions are kilometre-scale qualitative organization only. Internal canyon walls and fine scarp/crest/toe metrics need separate local support.'),
        dict(id='sharp_alpine',world_binding_candidate='LP-R03',
            author_role='Alpine, front facing east, with the LP-7 canyonlands transition where actually mapped.',
            controls=['R89-1c','R101-1-LP-7','OBL-R151-base-rise','OBL-D126-LP-TERRAIN-DETAIL-STANDARD'],
            preserve=['Actual mapped range footprint, tier heights, cores, saddles and authored passes',
                      'East-facing front, without interpreting unrelated numerical height edges as a front',
                      'Raised seabed, high plains and four-lake country on their exact overlapping footprints'],
            structural_construction=['An explicit primary ridge and subordinate ridge/saddle graph with unequal branch lengths, preserved summit neighborhoods and variable crest forms.',
                'Through-valley and headwater graph separated from local slope gullies. Longitudinal stages and cross-profile width evolve continuously through junctions.',
                'Sharp rock headwalls and aretes where supported, with lower shoulders, talus and inherited valley floors. A glacier-like trough is a continuous feature, not an area-threshold texture mask.',
                'Uplift the full core and ridge relationships with local raised beds before erosion; do not retain only one exact summit pixel.'],
            reject=['All slopes decomposed into closely spaced parallel rills','Identical rounded summits','Knife edges on every minor ridge','Disconnected trough fragments with nearest-stage jumps'],
            reference_scope='Upper Engadine development and Kitzbuhel comparison are distinct landscapes in one orogen, not independent orogens. Their existing 1/4 km relative and broad organization uses survive. Retained 2 m witness tiles provide zero eligible natural-bedrock cells under the intended mask; do not use them for fine crests. The separately prepared 10 m-source local window remains proposed, not fine-use admission.'),
        dict(id='hill_plain',world_binding_candidate='Reviewed portion of block 19/63 and its actual mapped receiving plain',
            author_role='Hill country on the specific 1,235 reviewed native dry cells, not the whole block. Remaining LP-2 stays raised ridge and mountain-front upper hill country.',
            controls=['OBL-D111-HILLS-19-63','R100-2-LP-2','R101-1-LP-2','R103-3','OBL-R19-1','OBL-R19-2','OBL-D126-LP-TERRAIN-DETAIL-STANDARD'],
            preserve=['D-111 exact partial footprint, 13.4 percent of the review block',
                      'Mapped LP-2 overlaps and other specifically ruled neighbors',
                      'R19 hill variation about the local mean, not a new absolute-height assignment',
                      'The appropriate mapped plain subtype and its drainage; no global conversion to the level-plain texture'],
            structural_construction=['An unequal hierarchy of hill crests, saddles and broad convergent hollows. Rounded ordinary hill crests are appropriate here, but a repeated rounded-crest texture is not.',
                'Grade relief amplitude and hillslope length into the actual adjoining plain while retaining tributary corridors and local depositional floors.',
                'Keep valley bottoms, footslopes and ordinary interfluves separate. Avoid one Gaussian feathering collar that erases either landform.',
                'Apply registered rolling or level-plain ranges only to the actual assigned plain ground, with all mapped features excluded from that measurement.'],
            reject=['Every hill a mini alpine ridge','Regular ribbing of the receiving plain','Treating all 19/63 as D-111 hills','One mean/slope fitted at the expense of drainage and visible form'],
            reference_scope='Use the qualified A1 or registered level-plain reference for the actual receiving subtype; Canterbury supports the separately mapped broad front and depositional-neighbor relation, not every ordinary hill shape. Select a small suitable natural hill-to-plain contact for fine comparison rather than collecting a complete new universal bank.')]
    # Resolve every listed identifier rather than silently keeping shorthand.
    rows=load_json(registry)['obligations']
    for spec in specifications:
        found=[]
        for label in spec['controls']:
            matches=[r for r in rows if label in (r['obligation_id'],r['source_id'])]
            if not matches:
                # Several historical ruling IDs are source labels or grouped
                # clauses. Preserve exact registry rows selected by the text.
                if spec['id']=='hill_plain' and 'D111' in label:
                    matches=[r for r in rows if r['author_verbatim']=='19/63 hill country']
                elif 'R19' in label:
                    matches=[r for r in rows if r['source_id'] in ('R19-1','R19-2')]
            if not matches:raise ValueError('Missing brief ruling: '+label)
            found.extend(matches)
        spec['bound_rulings']=list({r['obligation_id']:r for r in found}.values())
        spec.update(native_spacing_m=50.,first_fixture_sizes_km=[12.8,25.6],
            real_world_height_binding_complete=False,fine_reference_use_qualified=False,
            morphological_candidate_ready=False,production_allowed=False,
            mandatory_review='Three contrasting families together with accepted F3 and appropriate independent examples. Plan view, oblique, profiles, locator, scale, coordinates, declared vertical exaggeration and a concrete question. Do not ask approval for failed engineering probes.')
    document=dict(status='THREE_STRUCTURAL_LANDFORM_BRIEFS_BOUND_TO_CURRENT_RULINGS',
        registry=file_identity(registry),registry_rows=len(rows),specifications=specifications,
        old_path_carry_over=dict(authority='Author adoption of fp90 plan; all specific rulings retained, no carry-over dropped.',
            retained=['Signed coast/range/lake/pass/geography from 1 October','Authored heights, stages, sills and summit neighborhoods',
                      'Raised cores and ridges relative to raised local beds','Rift closures and divergent-lake outlets',
                      'Mandatory drawn mega rivers with organic fine courses','Opposing loaded 80 by 30 ft cargo passage and >1 km minimum Saral-Carrand connector',
                      'Fjord bank revisions, dry F4 glacial valley, north shelf fade and southeastern deep continuation',
                      'F3 standard and exact approved control sample','All individually accepted block/plain assignments',
                      'Existing reference-use limits and registered measurement ranges','Native 50 m land and existing storage/resource limits'],
            rejected=['LV87 candidate heights and its unqualified generic propagation','Both new analytical construction probes as candidate terrain'],
            not_author_constraints=['Incidental numerical tile-edge heights','Coarse placeholder receivers','Analytical specimen outlet stages and heights']),
        current_diagnosis=dict(path=str(base/'diagnose_r1/out/DIAGNOSIS.json'),**file_identity(base/'diagnose_r1/out/DIAGNOSIS.json')),
        terrain_decisions_needed=[])
    (base/'BRIEFS.json').write_text(json.dumps(document,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('Three briefs bound to current rulings, with source limits and complete carry-over list.')


if __name__=='__main__':dispatch(main)
