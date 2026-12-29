// The studded block set must cover every shape and colour the campaign uses (tools/studs.py builds it into app/ui/blocks).
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path');
const shapes = require('../tools/shapes.cjs'), dir = path.join(__dirname, '../app/ui/blocks');
const used = new Set(), colours = new Set();
for (const f of fs.readdirSync(path.join(__dirname, '../content/campaign'))) {
  const level = JSON.parse(fs.readFileSync(path.join(__dirname, '../content/campaign', f))).level;
  for (const p of level.pieces) { used.add(p.shape + ' ' + p.color); }
}
test('every shape + colour a level uses has a studded picture', () => {
  assert.ok(used.size > 20);
  for (const key of used) {
    const [shape, colour] = key.split(' ');
    assert.ok(shapes[shape], 'known shape ' + shape);
    assert.ok(fs.existsSync(path.join(dir, `${colour}_${shape}.webp`)), `${colour}_${shape}.webp is missing`);
  }
});
