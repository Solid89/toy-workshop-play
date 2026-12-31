"""Props that stand beside the track in five worlds: 4x3 sheets of clay toys cut from the toy shelves (toys/*.webp, 1280x960)
and laid out the way the world's `toys` list in app/worlds.js reads them (scenes/tNN.webp, 1024x768, cells of 256).
Run from source/: python3 tools/make_props.py"""
from PIL import Image
import json
SHELF = {s['id']: [i[0] for i in s['items']] for s in json.load(open('app/toys/shelves.json'))}
WORLDS = {
    2: ['candycane','gumballs','lollipop','jellybeans','wrappedcandy','chocolatebar','bonbons','peppermint','gummybear','cottoncandy','candyapple','licorice'],
    3: ['penguin','snowman','igloo','polarbear','narwhal','saturn','comet','spacestation','moon','snowyowl','rover','spacedog'],
    4: ['trex','triceratops','stegosaurus','brontosaurus','pterodactyl','velociraptor','dinoegg','fossil','parasaur','ankylosaurus','spinosaurus','plesiosaur'],
    5: ['tugboat','crane','wrench','screwdriver','toolboxtoy','gearset','lighthouseboat','steamboat','hammertool','shipwheel','ladder','drill'],
    6: ['cakeslice','cupcake','birthdaycake','rainbowcake','weddingcake','donut','icecream','macaron','fruittart','chocolatecake','gingerbread','cupcakestand'],
}
def cell(name):
    for sheet, names in SHELF.items():
        if name in names:
            i = names.index(name); im = Image.open(f'app/toys/{sheet}.webp').convert('RGBA')
            return im.crop((i % 4 * 320, i // 4 * 320, i % 4 * 320 + 320, i // 4 * 320 + 320)).resize((256, 256), Image.LANCZOS)
    raise SystemExit('no toy called ' + name)
for w, names in WORLDS.items():
    out = Image.new('RGBA', (1024, 768))
    for k, n in enumerate(names): out.paste(cell(n), (k % 4 * 256, k // 4 * 256))
    out.save(f'app/scenes/t{w:02d}.webp', lossless=False, quality=88, method=6); print('t%02d' % w, names)
