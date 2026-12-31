/* Two copies of one player's save, from two devices: what she has earned is never lost. Progress (levels, best stars, toys found, medals,
   event stars) is combined by best-of; everything else (coins, tools, hearts, settings, today's lists) comes from the copy that has been
   played more (the higher revision; ties go to this device). Pure: it only reads the two and returns a new state. */
const workshopMerge = (() => {
  // Every key of both maps; where both have a number, the larger (or the smaller when low is set: fewer moves is better).
  const maps = (a = {}, b = {}, low = false) => { const out = {...a}; for (const k of Object.keys(b)) out[k] = typeof a[k] === 'number' && typeof b[k] === 'number' ? (low ? Math.min(a[k], b[k]) : Math.max(a[k], b[k])) : k in a ? a[k] : b[k]; return out; };
  const BEST = ['stars', 'perfect', 'shelf', 'marks', 'closet', 'feted', 'events', 'tokens', 'feats'];
  function merge(here, there) {
    const [base, other] = there.revision > here.revision ? [there, here] : [here, there], s = structuredClone(base);
    s.completedThrough = Math.max(here.completedThrough, there.completedThrough);
    for (const k of BEST) s[k] = maps(base[k], other[k]);
    s.practiceBestMoves = maps(base.practiceBestMoves, other.practiceBestMoves, true);
    s.love = {...base.love, total:Math.max(here.love.total, there.love.total)};
    s.train = {...base.train, paid:Math.max(here.train.paid, there.train.paid)};      // a bought car stays bought
    const [p, q] = [here.streak, there.streak], ahead = p.day !== q.day ? (p.day > q.day ? p : q) : p.count >= q.count ? p : q;     // the streak that is further on; the best of both is kept
    s.streak = {...ahead, best:Math.max(p.best, q.best), paid:Math.min(ahead.count, Math.max(p.paid ?? 0, q.paid ?? 0))};   // gifts already paid on either device are not paid again
    s.fresh = Object.fromEntries(Object.entries(base.fresh).filter(([k]) => s.shelf[k] || s.closet[k]));
    return s;
  }
  return {merge, maps};
})();
if (typeof module !== 'undefined') module.exports = workshopMerge;
