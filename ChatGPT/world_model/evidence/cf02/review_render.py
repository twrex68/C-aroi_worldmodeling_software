"""Reuse original display; label required-check failure, without altering heights."""
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import rasterio
from world_model.evidence.ce02.render import main as original_render
from world_model.evidence.wa33.common import dispatch


def main(a):
    original_render(a)
    path = a.out/'FULL-COMPARISON.png'
    image = Image.open(path).convert('RGB')
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, image.width, 42), fill='white')
    font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 23)
    draw.text((20, 12), 'FAILED CONNECTION CHECK | before / coupled 50 m candidate | no terrain accepted', font=font, fill='#a00000')
    image.save(path)
    with np.load(a.out/'SURFACES.npz', allow_pickle=False) as data:
        expected = data['candidate'][::-1]
    with rasterio.open(a.out/'CANDIDATE-50m.tif', 'r+') as ds:
        ds.update_tags(status='FAILED required principal receiving-connection check; review only')
        np.testing.assert_array_equal(ds.read(1), expected)
    path = a.out/'DISPLAY.json'
    record = json.loads(path.read_bytes())
    record.update(required_connection_check_pass=False, additional_terrain_updates=0,
                  status='FAILED_CANDIDATE_REVIEW_ONLY')
    path.write_text(json.dumps(record, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
