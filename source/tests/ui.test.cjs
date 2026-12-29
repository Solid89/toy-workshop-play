// The piece kit's arithmetic: the 9-slice must tile the target exactly, keep corner sizes, and never let caps overlap.
const test = require('node:test'), assert = require('node:assert/strict');
const ui = require('../app/ui.js');
const area = r => r.reduce((a, s) => a + s[6] * s[7], 0);

test('nine slices tile the target with no gap or overlap', () => {
  for (const [dw, dh] of [[400, 120], [90, 90], [200, 60], [1000, 1000]]) {
    const r = ui.slices(120, 80, [30, 20, 30, 20], dw, dh);
    assert.equal(r.length, 9); assert.equal(Math.round(area(r)), dw * dh, `${dw}x${dh}`);
  }
});
test('corners keep their size when there is room, and the middle takes the stretch', () => {
  const r = ui.slices(120, 80, [30, 20, 30, 20], 400, 200);
  assert.deepEqual(r[0].slice(4), [0, 0, 30, 20]);          // top-left corner
  assert.deepEqual(r[8].slice(4), [370, 180, 30, 20]);      // bottom-right corner
  assert.deepEqual(r[4].slice(4), [30, 20, 340, 160]);      // centre
});
test('a target smaller than the caps shrinks them in step', () => {
  const r = ui.slices(120, 80, [30, 20, 30, 20], 40, 20);
  for (const s of r) assert.ok(s[4] >= 0 && s[5] >= 0 && s[4] + s[6] <= 40.0001 && s[5] + s[7] <= 20.0001);
  assert.equal(Math.round(area(r)), 40 * 20);
});
test('every state the brief names has a look, and none of them washes the piece out', () => {
  for (const s of ['pressed', 'disabled', 'locked', 'completed', 'owned', 'soldout', 'short']) assert.ok(ui.LOOK[s], s);
  assert.deepEqual(ui.STATES.slice().sort(), Object.keys(ui.LOOK).sort());
});
test('numerals take one width, so a clock does not tremble', () => {
  const widths = {}; const g = {measureText: c => ({width: /[0-9]/.test(c) ? {'1': 10}[c] || 18 : 8}), fillText() {}, set font(v) {}};
  const w = t => ui.digits(g, t, 0, 0, 20); assert.equal(w('1:11'), w('0:00')); assert.equal(w('1450'), w('8888'));
});
