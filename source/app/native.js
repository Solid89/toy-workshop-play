/* What the game tells the app around it (the iPhone wrapper, later Android), and what it hears back. The page never waits on any of it:
   with no app around, every call does nothing. Messages go out as webkit.messageHandlers.app.postMessage({...}); answers come in as
   calls on workshopNative (ack, permission, cloud). What was already sent is remembered in its own key, never in the save.
   Game Center: medals as achievements (percent), two leaderboards. Reminders: local notifications, planned here and sent whole, so the
   app only has to clear what it had and schedule this list. iCloud: the save goes out as text and the other device's copy comes in. */
const workshopNative = (() => {
  const KEY = 'toy-workshop.native', PREFIX = 'com.gettribune.toyworkshop.ach.', BOARDS = {stars:'com.gettribune.toyworkshop.lb.stars', levels:'com.gettribune.toyworkshop.lb.levels'};
  const IDS = {'First Win':'first_win', 'Star Collector':'star_collector', 'Toy Hunter':'toy_hunter', 'Perfectionist':'perfectionist', 'Love Notes':'love_notes', 'Level 50':'level_50', 'Quick Finish':'quick_finish', 'Workshop Regular':'workshop_regular'};
  // ----- Game Center: the medals as percents, the boards as numbers, both straight from the save -----
  const percent = a => a.done ? 100 : Math.max(0, Math.min(99, Math.floor(100*a.have/a.need)));
  const medals = list => list.filter(a => IDS[a.name]).map(a => ({id:PREFIX+IDS[a.name], percent:percent(a)}));
  const boards = s => [{id:BOARDS.stars, value:Object.values(s.stars ?? {}).reduce((n, v) => n+v, 0)}, {id:BOARDS.levels, value:s.completedThrough}];
  // What changed since it was last sent; ones with nothing to say (0 percent, 0 score) are not sent at all.
  const fresh = (items, sent, field) => items.filter(q => q[field] > 0 && sent[q.id] !== q[field]);
  // ----- reminders: at most one a day, between 10:00 and 20:00, only the next week, nothing after the last 'miss you' -----
  const LINES = {   // Wording approved by Kelly, Dec 30
    gift:[`🎁 Your daily gift is ready`, `Something small is waiting in the workshop.`],
    miss3:[`🤖 The workshop misses you`, `The robot saved your spot. Come and play a level.`],
    miss7:[`🧸 Still here, whenever you are`, `Your toys are waiting. No rush.`],
    event:name => [`⏳ ${name} ends tomorrow`, `One more day to collect the special toys.`]};
  const day0 = d => new Date(d.getFullYear(), d.getMonth(), d.getDate()), plus = (d, n) => new Date(d.getFullYear(), d.getMonth(), d.getDate()+n, 10, 30);
  // events: [{name, end}] with end in ms (the first moment it is over). Returns [{id, at, kind, title, body}], earliest first.
  function plan(s, now, events = []) {
    if (!s.settings.reminders) return [];
    const today = day0(now), out = new Map(), put = (n, kind, line, rank) => { const at = plus(today, n); if (at <= now) return; const day = at.getTime(), old = out.get(day); if (!old || rank < old.rank) out.set(day, {id:'tw-'+kind+'-'+n, at:at.getTime(), kind, title:line[0], body:line[1], rank}); };
    for (const e of events) { const over = day0(new Date(e.end-1)), n = Math.round((over-today)/864e5); if (n >= 2 && n <= 8) put(n-1, 'event', LINES.event(e.name), 0); }
    put(3, 'miss', LINES.miss3, 1); put(7, 'miss', LINES.miss7, 1); put(1, 'gift', LINES.gift, 2);
    return [...out.values()].sort((a, b) => a.at-b.at).map(({rank, ...q}) => q);
  }
  // ----- the line to the app -----
  const send = m => { try { const h = globalThis.webkit?.messageHandlers?.app; if (!h) return false; h.postMessage(m); return true; } catch { return false; } };
  const present = () => { try { return Boolean(globalThis.webkit?.messageHandlers?.app); } catch { return false; } };
  let store = null, memory = {gc:{}, ask:''}, flying = {}, api = null, timer = null, last = '';
  const mine = () => { try { return {gc:{}, ask:'', ...JSON.parse(store?.getItem(KEY) ?? '{}')}; } catch { return {gc:{}, ask:''}; } };
  const remember = m => { memory = m; try { store?.setItem(KEY, JSON.stringify(m)); } catch {} };
  function attach(campaign, storage) {
    api = campaign; store = storage ?? null; memory = mine();
    if (typeof campaign.onChange === 'function') campaign.onChange(() => { clearTimeout(timer); timer = setTimeout(tell, 1500); });
    tell();
  }
  function tell() {
    if (!api || !present()) return;
    const s = api.peek(), items = fresh(medals(api.achievements()), memory.gc, 'percent'), scores = fresh(boards(s), memory.gc, 'value');
    if (items.length || scores.length) { for (const q of items.concat(scores)) flying[q.id] = q.percent ?? q.value; send({gc:{achievements:items, scores}}); }
    const reminders = plan(s, api.clock(), (api.ending?.() ?? [])), text = JSON.stringify(reminders);
    if (text !== last) { last = text; send({notify:{plan:reminders}}); }
    const raw = api.copy(); if (raw !== memory.cloud && send({cloud:{save:raw}})) { const m = mine(); m.cloud = raw; remember(m); }
  }
  // Answers from the app.
  function ack(ids) { const m = mine(); for (const id of ids ?? []) if (id in flying) { m.gc[id] = flying[id]; delete flying[id]; } remember(m); }
  function permission(answer) { const m = mine(); m.ask = String(answer); remember(m); }
  function ask() { send({notify:{ask:true}}); }
  function cloud(raw) { if (!api) return false; try { api.sync(raw); const m = mine(); m.cloud = api.copy(); remember(m); return true; } catch { return false; } }
  function cloudSaved() { const m = mine(); m.cloud = api?.copy(); remember(m); }
  return {IDS, PREFIX, BOARDS, LINES, medals, boards, fresh, plan, attach, tell, ack, permission, ask, cloud, cloudSaved, present, send, percent};
})();
if (typeof module !== 'undefined') module.exports = workshopNative;
