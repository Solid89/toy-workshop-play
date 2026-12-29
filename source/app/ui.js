/* The workshop's piece kit: how every screen draws the new art from app/ui/ (cut by tools/slice_ui.py).
   Nothing here knows about a particular screen. It gives the screens four things:
   - nine(): a panel, card or plaque stretched to any size with its corners kept (9-slice),
   - fill(): a progress track that ships empty + full and is revealed by clipping, never by scaling,
   - look(): one picture in each state (pressed, disabled, locked, completed, owned, sold out, short of coins),
   - digits(): text with fixed-width numerals so a clock or a coin count never jitters.
   Rule from the brief: no state is ever drawn with a whitish wash. Dim states go darker and greyer. */
const workshopUI = (() => {
  const FONT = "'Toy', 'Trebuchet MS', sans-serif";
  const STATES = ['normal', 'pressed', 'disabled', 'locked', 'completed', 'owned', 'soldout', 'short'];

  // The nine rectangles of a 9-slice: [sx, sy, sw, sh, dx, dy, dw, dh]. insets = [left, top, right, bottom] in source pixels.
  // When the target is smaller than the two caps together, the caps shrink in step so they never overlap.
  function slices(sw, sh, [l, t, r, b], dw, dh) {
    const fx = Math.min(1, dw / (l + r || 1)), fy = Math.min(1, dh / (t + b || 1));
    const L = l * fx, R = r * fx, T = t * fy, B = b * fy;
    const sx = [0, l, sw - r, sw], sy = [0, t, sh - b, sh], dx = [0, L, dw - R, dw], dy = [0, T, dh - B, dh];
    const out = [];
    for (let j = 0; j < 3; j++) for (let i = 0; i < 3; i++) {
      const w = sx[i + 1] - sx[i], h = sy[j + 1] - sy[j], ow = dx[i + 1] - dx[i], oh = dy[j + 1] - dy[j];
      if (w > 0 && h > 0 && ow > 0 && oh > 0) out.push([sx[i], sy[j], w, h, dx[i], dy[j], ow, oh]);
    }
    return out;
  }
  function nine(g, img, insets, x, y, w, h) {
    for (const [a, b, c, d, e, f, k, m] of slices(img.width, img.height, insets, w, h)) g.drawImage(img, a, b, c, d, x + e, y + f, k, m);
  }

  // A progress track: the full picture is drawn only inside the first `frac` of the empty one's width.
  // (Clipping keeps the end cap round and the rivets where the artist put them; scaling would squash them.)
  function fill(g, empty, full, x, y, w, h, frac) {
    g.drawImage(empty, x, y, w, h);
    const f = Math.max(0, Math.min(1, frac)); if (f <= 0) return;
    g.save(); g.beginPath(); g.rect(x, y, w * f, h); g.clip(); g.drawImage(full, x, y, w, h); g.restore();
  }

  // Pixel work for the dim states, done once per picture and kept. No ctx.filter: Safari's canvas lacks it.
  const made = new WeakMap();
  function bake(img, how) {
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
    const q = c.getContext('2d'); q.drawImage(img, 0, 0);
    const d = q.getImageData(0, 0, c.width, c.height), p = d.data;
    for (let i = 0; i < p.length; i += 4) {
      const grey = p[i] * .3 + p[i + 1] * .59 + p[i + 2] * .11;
      if (how === 'dark')  { p[i] *= .88; p[i + 1] *= .88; p[i + 2] *= .88; }
      if (how === 'grey')  { for (let k = 0; k < 3; k++) p[i + k] = (p[i + k] * .25 + grey * .75) * .62; }          // greyer and darker, never lighter
      if (how === 'lock')  { for (let k = 0; k < 3; k++) p[i + k] = (p[i + k] * .15 + grey * .85) * .42; }
    }
    q.putImageData(d, 0, 0); return c;
  }
  function version(img, how) {
    let m = made.get(img); if (!m) made.set(img, m = {});
    return m[how] || (m[how] = bake(img, how));
  }

  // What each state does to a piece: which baked version, how far it sinks, and which badge sits on it.
  const LOOK = {
    normal:    {how: null,   sink: 0, badge: null},
    pressed:   {how: 'dark', sink: 0.04, badge: null, scale: .96},
    disabled:  {how: 'grey', sink: 0, badge: null},
    locked:    {how: 'lock', sink: 0, badge: 'lock'},
    completed: {how: null,   sink: 0, badge: 'check'},
    owned:     {how: null,   sink: 0, badge: 'owned'},
    soldout:   {how: 'grey', sink: 0, badge: 'soldout'},
    short:     {how: null,   sink: 0, badge: null, priceRed: true},
  };
  // look(g, img, state, x, y, w, h, badges): draws `img` in the state; badges = {lock, check, ribbon} pictures from app/ui/badges.
  // Returns the box the badge text may use (owned / sold out ribbons carry live words), or null.
  function look(g, img, state, x, y, w, h, badges = {}) {
    const s = LOOK[state] || LOOK.normal, k = s.scale || 1, sw = w * k, sh = h * k;
    const px = x + (w - sw) / 2, py = y + (h - sh) / 2 + h * s.sink;
    g.drawImage(s.how ? version(img, s.how) : img, px, py, sw, sh);
    let lettering = null;
    if (s.badge === 'lock' && badges.lock) { const u = Math.min(w, h) * .42; g.drawImage(badges.lock, x + (w - u) / 2, y + (h - u) / 2, u, u * badges.lock.height / badges.lock.width); }
    if (s.badge === 'check' && badges.check) { const u = Math.min(w, h) * .36; g.drawImage(badges.check, x + w - u * .8, y - u * .2, u, u); }
    if ((s.badge === 'owned' || s.badge === 'soldout') && badges.ribbon) {
      const bw = w * .86, bh = bw * badges.ribbon.height / badges.ribbon.width, bx = x + (w - bw) / 2, by = y + h * .08;
      g.drawImage(badges.ribbon, bx, by, bw, bh); lettering = {x: bx + bw * .17, y: by + bh * .16, w: bw * .66, h: bh * .56, text: s.badge === 'owned' ? 'OWNED' : 'SOLD OUT'};
    }
    return lettering;
  }

  // Text with every numeral the same width: a clock reading 1:11 and 0:00 takes the same room, so it never trembles.
  function digits(g, text, x, y, px, align = 'center', weight = 800) {
    g.font = `${weight} ${px}px ${FONT}`; g.textBaseline = 'middle';
    const cell = Math.max(...'0123456789'.split('').map(c => g.measureText(c).width));
    const adv = ch => /[0-9]/.test(ch) ? cell : g.measureText(ch).width;
    const total = [...text].reduce((a, ch) => a + adv(ch), 0);
    let cx = align === 'left' ? x : align === 'right' ? x - total : x - total / 2;
    g.textAlign = 'center';
    for (const ch of text) { const a = adv(ch); g.fillText(ch, cx + a / 2, y); cx += a; }
    return total;
  }
  return {FONT, STATES, LOOK, slices, nine, fill, look, digits, version};
})();
if (typeof module !== 'undefined') module.exports = workshopUI;
