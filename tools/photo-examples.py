# Photo examples for the Liquid Rescale TNG page: runs plug-in-lqr-tng
# non-interactively on three CC0 photos from Wikimedia Commons, with the
# masks drawn as layers (opaque white where painted), and also scales
# each photo the ordinary way for comparison. Run inside GIMP by
# make-photo-examples.sh, which sets LQRT_EX_IN (photos and masks) and
# LQRT_EX_OUT.
import os
import gi
gi.require_version('Gimp', '3.0')
from gi.repository import Gimp, Gio

IN = os.environ['LQRT_EX_IN']
OUT = os.environ['LQRT_EX_OUT']
PDB = Gimp.get_pdb()
PROC = PDB.lookup_procedure('plug-in-lqr-tng')

# name, target width, after carving; the masks are the PNGs that exist
EXAMPLES = [
    ('tree', 860, 'crop'),
    ('boat', 880, 'crop'),
    ('lighthouse', 1210, 'restore'),
]


def load(path):
    return Gimp.file_load(Gimp.RunMode.NONINTERACTIVE, Gio.File.new_for_path(path))


def save(image, path):
    Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, image, Gio.File.new_for_path(path), None)


def add_mask(image, name):
    path = os.path.join(IN, name + '.png')
    if not os.path.exists(path):
        return None
    layer = Gimp.file_load_layer(Gimp.RunMode.NONINTERACTIVE, image, Gio.File.new_for_path(path))
    image.insert_layer(layer, None, 0)
    layer.set_visible(False)
    return layer


for name, width, after in EXAMPLES:
    image = load(os.path.join(IN, name + '.jpg'))
    photo = image.get_layers()[0]
    height = photo.get_height()

    # the ordinary way: Image > Scale Image to the same size (not for
    # carving back, where the size stays)
    if after != 'restore':
        plain = image.duplicate()
        plain.scale(width, height)
        save(plain, os.path.join(OUT, name + '-scaled.png'))
        plain.delete()

    keep = add_mask(image, name + '-keep')
    remove = add_mask(image, name + '-remove')
    straight = add_mask(image, name + '-straight')
    config = PROC.create_config()
    config.set_property('run-mode', Gimp.RunMode.NONINTERACTIVE)
    config.set_property('image', image)
    config.set_core_object_array('drawables', [photo])
    config.set_property('width', width)
    config.set_property('height', height)
    config.set_property('keep-layer', keep)
    config.set_property('remove-layer', remove)
    config.set_property('rigidity-layer', straight)
    config.set_property('after', after)
    config.set_property('output', 'new-image')
    config.set_property('carve-masks', False)
    values = PROC.run(config)
    status = values.index(0)
    if status != Gimp.PDBStatusType.SUCCESS:
        print('LQRT-EX FAIL', name, status.value_nick)
        continue
    result = values.index(2)
    save(result, os.path.join(OUT, name + '-carved.png'))
    print('LQRT-EX', name, result.get_width(), 'x', result.get_height())
    result.delete()
    image.delete()
