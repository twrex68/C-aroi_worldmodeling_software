"""One fixture-only shoulder control for the registered Minith section."""
import numpy as np
from handoff import D, E, PassageChart, inventoried, output, read, run, save


class ShoulderChart(PassageChart):
    def __init__(self):
        super().__init__()
        c = inventoried(E/'mp22','fixture_r1/out/FIXTURES.json')['contract']
        self.half_length = c['throat_section_km']*500
        self.half_width = c['passable_width_km']*500
        self.shoulder = float(np.mean(c['shoulders_depth_m']))
        self.sill_depth = -c['throat_floor_m']
        threshold = c['passable_depth_threshold_m']
        report = read(D/'build_r1/out/JOINS.json')['fixtures']['100']
        with np.load(D/'build_r1/out'/report['file']) as z:
            open_face = np.flatnonzero(z['face_open'])
            # Anchor the sill itself and keep the measured asymmetry of its banks.
            left = -50000 + open_face.min()*250
            right = -50000 + (open_face.max()+1)*250
        self.interval_center = (left+right)/2
        self.raw_half_width = (right-left)/2
        self.transition = float(np.mean(self.scale))
        # A cosine shoulder crosses 20 m exactly at the target-width edge.
        self.crossing = np.arccos(1-2*(threshold-self.shoulder)/(self.sill_depth-self.shoulder))/np.pi

    def sample(self, along, across):
        bed,coverage,wet = super().sample(along,across)
        inset = self.half_width - abs(across-self.interval_center)
        t = np.clip(self.crossing + inset/self.transition,0,1)
        cap = self.shoulder + (self.sill_depth-self.shoulder)*(1-np.cos(np.pi*t))/2
        weight = (1+np.cos(np.pi*np.clip(abs(along)/self.half_length,0,1)))/2
        beyond_bank = np.maximum(abs(across-self.interval_center)-self.raw_half_width,0)
        weight = weight*(1+np.cos(np.pi*np.minimum(beyond_bank/self.transition,1)))/2
        # Keep the inner bed, off-section depths and shallow rock controls exact.
        affected = wet & (t<1) & (-bed>cap) & (weight>0)
        corrected = np.where(affected, bed+weight*(-cap-bed), bed).astype(bed.dtype)
        return corrected,coverage,wet


def main(out):
    null = out/'null'
    null.mkdir()
    run(null)
    old = D/'build_r1/out'
    original=read(old/'JOINS.json')
    for rec in original['fixtures'].values():
        with np.load(old/rec['file']) as before, np.load(null/rec['file']) as after:
            assert set(before.files)==set(after.files)
            for key in before.files:
                a,b=before[key],after[key]
                assert a.dtype==b.dtype and a.shape==b.shape and a.tobytes()==b.tobytes()
    chart = ShoulderChart()
    run(out,chart)
    save(out/'SETTING.json',dict(null_exact=True,transition_m=chart.transition,
        section_center_across_m=chart.interval_center, width_m=2*chart.half_width,
        shoulder_depth_m=chart.shoulder,along_taper_half_length_m=chart.half_length))


if __name__=='__main__':
    main(output())
