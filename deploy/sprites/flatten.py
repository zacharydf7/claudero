"""Flattens a monster's color texture into a few large areas of flat color, which deploy/sprites/render.py draws
instead of the original so the sprite looks hand-painted rather than shrunk from a detailed 3D model.

python deploy/sprites/flatten.py <monster>.json <model folder>

The .json's texture names the color texture in the model folder (Meshy saves it beside the FBX, under the FBX's name
with .png). Writes <texture>_flat.png beside it. The .json may give a saturation below 1 that mutes a texture whose
colors are brighter than official sprites' earthy and pastel ones.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter

COLORS = 24             # colors left in the texture
UNUSED = 24             # a pixel whose channels add up to no more than this is a gap between the texture's pieces


def padded(texture):
    """The texture with the black gaps between its pieces filled from the pieces' edges, so filtering doesn't darken
    the edges, which would show as dark seams on the model."""
    used = Image.new('L', texture.size)
    used.putdata([255 if sum(pixel) > UNUSED else 0 for pixel in texture.get_flattened_data()])
    if used.getbbox() is None:
        raise ValueError('The texture is all black: there is nothing to fill its gaps from.')
    filled = texture.convert('RGBA')
    filled.putalpha(used)
    while filled.getchannel('A').getextrema()[0] < 255:
        # Each pass spreads the colors one pixel outward: the premultiplied blur, divided back by the alpha it
        # spread, averages the used neighbors of each gap pixel.
        spread = filled.convert('RGBa').filter(ImageFilter.BoxBlur(1)).convert('RGBA')
        spread.putalpha(spread.getchannel('A').point(lambda alpha: 255 if alpha else 0))
        spread.alpha_composite(filled)
        filled = spread
    return filled.convert('RGB')


def flatten(texture):
    smooth = padded(texture.convert('RGB')).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.ModeFilter(5))
    return smooth.quantize(COLORS, method=Image.Quantize.MEDIANCUT, kmeans=3, dither=Image.Dither.NONE).convert('RGB')


def main(definition, model_folder):
    monster = json.loads(Path(definition).read_text(encoding='utf-8'))
    texture = Path(model_folder) / monster['texture']
    muted = ImageEnhance.Color(Image.open(texture)).enhance(monster.get('saturation', 1))
    flatten(muted).save(texture.with_name(texture.stem + '_flat.png'))


if __name__ == '__main__':
    main(*sys.argv[1:])
