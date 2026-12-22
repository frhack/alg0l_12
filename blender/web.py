"""Encode Cycles output for the static site without camera or file metadata."""
from pathlib import Path
from PIL import Image

for path in Path('renders').glob('*.png'):
    if not (path.stem.startswith('noglass_') or path.stem == 'hero'):
        continue
    image = Image.open(path)
    if path.stem == 'hero':
        image = image.crop(image.getbbox())
    else:
        image = image.convert('RGB')
    image.save(Path('website/renders') / path.with_suffix('.webp').name, quality=94, method=6)
