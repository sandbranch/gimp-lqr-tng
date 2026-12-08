"""The masks of the photo examples, drawn as shapes on the 1280 px wide
photos: opaque white where painted, transparent elsewhere, as the plug-in
reads mask layers. Usage: masks.py DIR (with tree.jpg, boat.jpg,
lighthouse.jpg in it)."""
import os
import sys
from PIL import Image, ImageDraw

d = sys.argv[1]
WHITE = (255, 255, 255, 255)


def mask(name, shapes):
    size = Image.open(os.path.join(d, name.split('-')[0] + '.jpg')).size
    m = Image.new('RGBA', size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(m)
    for kind, xy in shapes:
        getattr(draw, kind)(xy, fill=WHITE)
    m.save(os.path.join(d, name + '.png'))


# the lone tree: its crown and trunk with the person under it, and the
# photographer's name in the corner
mask('tree-keep', [
    ('ellipse', (365, 30, 865, 460)),
    ('rectangle', (590, 380, 650, 518)),
    ('rectangle', (0, 682, 205, 720)),
])
# the boat, with its covers and ropes; the horizon stays straight
mask('boat-keep', [
    ('polygon', [(145, 275), (235, 280), (490, 335), (990, 300), (1000, 390),
                 (1105, 395), (1130, 575), (1065, 625), (1000, 668), (940, 665),
                 (420, 615), (325, 600), (250, 485), (145, 415)]),
])
mask('boat-straight', [('rectangle', (0, 92, 1280, 118))])
# the lighthouse: the post and its sign go, the lighthouse and the people
# on the pier stay, and the shore line stays straight
mask('lighthouse-remove', [
    ('rectangle', (594, 486, 616, 600)),
    ('rectangle', (598, 538, 644, 676)),
])
mask('lighthouse-keep', [
    ('rectangle', (975, 138, 1132, 612)),
    ('rectangle', (1005, 578, 1055, 638)),
])
mask('lighthouse-straight', [('rectangle', (0, 640, 500, 662))])
