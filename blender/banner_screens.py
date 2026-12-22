"""Fit the MIT-licensed Macchina Zero masthead to the two visible panel areas."""
import json
import re
from pathlib import Path
from xml.etree import ElementTree

from PIL import Image

HERE = Path(__file__).resolve().parent
ART = HERE / 'masthead'
scene = json.loads((HERE.parent / 'exports/noglass_scene.json').read_text())
assert scene['stacked']
width, height = scene['display_h'], scene['display_w']
visible_width, aperture = scene['aperture']
visible_height = (aperture - scene['optical_gap']) / 2
scale = 188 / visible_width
w, h = round(width * scale), round(height * scale)
visible = round(visible_height * scale)
nearest = Image.Resampling.NEAREST

# The upstream SVG encodes pixel runs as 1 px tall rectangles.
logo = Image.new('RGBA', (86, 9))
for path in ElementTree.parse(ART / 'logo.svg').getroot():
    runs = re.findall(r'M(\d+) (\d+)h(\d+)v1H\d+z', path.get('d'))
    assert len(runs) == path.get('d').count('M')
    for run in runs:
        x, y, length = map(int, run)
        logo.paste(path.get('fill'), (x, y, x + length, y + 1))

night = Image.open(ART / 'night.png')
sky = night.getpixel((0, 0))
top = Image.new('RGB', (w, h), sky)
# Keep stars outside the wordmark. Only the lower part of this phone is visible.
stars = night.crop((0, 0, w, 10))
top.paste(stars, (0, h - visible))
top.paste(stars.transpose(Image.Transpose.ROTATE_180), (0, h - 10))
for box, offset in [((0, 0, 54, 8), -27), ((58, 0, 85, 8), 4)]:
    word = logo.crop(box)
    word = word.resize((word.width * 3, word.height * 3), nearest)
    top.paste(word, ((w - word.width) // 2, h - visible // 2 + offset), word)

# On the lower phone the top edge is visible. Keep the skyline at native aspect.
bottom = Image.new('RGB', (w, h), sky)
left = 356 - w // 2
panorama = night.crop((left, 0, left + w, night.height))
y = visible - night.height - 2
bottom.paste(panorama, (0, y))
bottom.paste(panorama.crop((0, 51, w, 52)).resize((w, h-y-52), nearest), (0, y+52))

for suffix, panel in [('L', top), ('R', bottom)]:
    panel.resize((int(width * 16), int(height * 16)), nearest).save(
        HERE / f'noglass_screen_{suffix}.png')
