/* The calendar of the month and the workshop store: both are pop-ups. Money can't be taken on the web, so what costs money says it is coming;
   hearts can be had for coins. Every card in the store opens up to say exactly what it holds. */
const workshopStore = (() => {
  function create(env) {
    const {D, C, save, info, sfx, go, refresh} = env, img = D.images, MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December'];
    const el = (tag, cls, ...kids) => { const e = document.createElement(tag); e.className = cls ?? ''; e.append(...kids); return e; };
    const art = (name, size = 46) => { const c = el('canvas'); c.width = c.height = size*3; c.style.width = c.style.height = size+'px'; const q = c.getContext('2d'), i = img[name], k = c.width/Math.max(i.width, i.height); q.drawImage(i, (c.width-i.width*k)/2, (c.height-i.height*k)/2, i.width*k, i.height*k); return c; };
    // The month's token itself, drawn again if its picture was not ready.
    const sticker = (e, size) => { const c = el('canvas'); c.width = c.height = 170; c.style.width = c.style.height = size+'px'; let tries = 0; const paint = () => { const q = c.getContext('2d'); q.clearRect(0, 0, 170, 170); env.F.token(e.token.i, 85, 85, 160, q); if (++tries < 6) setTimeout(paint, 150); }; paint(); return c; };
    const button = (cls, label, fn, off = false) => { const b = el('button', cls, label); b.type = 'button'; b.disabled = off; b.onclick = () => { sfx('tap'); fn(); }; return b; };

    // The store dresses up for the month: its own nameplate, counter, display, token and tile (art from the seasonal sheets).
    const SEASON = ['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'], season = () => SEASON[new Date().getMonth()];
    const piece = (k, cls) => { const i = el('img', cls); i.src = 'ui/store/' + season() + '_' + k + '.webp'; i.alt = ''; i.draggable = false; return i; };
    const tile = pic => { const t = el('span', 'tile', pic); t.style.backgroundImage = 'url(ui/store/' + season() + '_tile.webp)'; return t; };

    // ----- the calendar -----
    const WON = {coins:['coins', n => n+' coins'], hammer:['hammer', () => 'Hammer'], tools:['freezeIcon', () => '3 items'], scratch:['gift', n => n+' scratches'], toy:['gift', () => 'A toy']};
    function calendar(note) {
      const m = save().month(), today = new Date(), name = MONTHS[today.getMonth()], count = new Date(today.getFullYear(), today.getMonth()+1, 0).getDate(), first = new Date(today.getFullYear(), today.getMonth(), 1).getDay();
      const grid = el('div', 'cal', ...[...'SMTWTFS'].map(d => el('b', '', d)), ...Array.from({length:first}, () => el('span')));
      for (let d = 1; d <= count; d++) { const came = m.seen & 2**(d-1), now = d === m.day, cell = el('div', 'day' + (now && m.ready ? ' now' : came ? ' got' : d < m.day ? ' miss' : ''), came && !(now && m.ready) ? '' : String(d));   // a visited day shows only its check mark, in the middle of the tile
        cell.append(now && m.ready ? art('gift', 22) : el('i', '', came ? '✓' : '')); cell.setAttribute('aria-label', name+' '+d+(came ? ', visited' : '')); grid.append(cell); }
      const fill = el('i'); fill.style.width = Math.min(100, m.visits/m.miles.at(-1).days*100)+'%';
      const miles = m.miles.map(q => { const [pic, say] = WON[q.kind]; return el('div', 'mile' + (q.won ? ' won' : ''), art(pic, 30), el('span', '', say(q.amount)), el('b', '', q.days+' days'), el('em', '', q.won ? '✓ won' : Math.max(0, q.days-m.visits)+' to go')); });
      const again = [];
      info(name+' Calendar', note ?? 'Come by every day. More days, bigger prizes.', m.ready ? [['Open today’s gift', () => go('gift', 'map'), 'go'], ...again, ['Not now', () => {}]] : [['Come back tomorrow', () => {}, 'go'], ...again], false,
        {parts:[grid, el('div', 'cal-track', el('strong', '', m.visits + (m.visits === 1 ? ' visit' : ' visits') + ' this month'), ...m.streak >= 2 ? [el('span', 'streak', '🔥 ' + m.streak + ' days in a row'), el('span', 'streak plus', '+' + m.streakBonus + ' coins a day · ' + (m.streakTool ? 'a tool in ' + m.streakTool + (m.streakTool === 1 ? ' day' : ' days') : 'a tool today'))] : [], el('div', 'track', fill), el('div', 'miles', ...miles))]});
    }

    // ----- the train: it comes every other day, with a name of its own. A car's lock teeters and drops once the car is open. -----
    const WHAT = {coins:['coins', n => n.toLocaleString('en-US')+' coins'], hammer:['hammer', () => 'A hammer'], freeze:['freezeIcon', () => 'A freeze'], sand:['sand', () => 'An hourglass'], hint:['bulb', () => 'A hint'], unlimited:['heart', n => n+' min unlimited']};
    // Two columns of cars on an S of track. The train runs toward the top left. A car that is collected drives off and the rest move up; the two at the top can be claimed, the others say Free until they get there. The line comes in at the bottom right.
    function train() {
      const t = save().train(); if (!t) return; const here = t.cars.filter(q => !q.gone).sort((a, b) => a.place-b.place), n = here.length, rows = Math.ceil(n/2), col = i => { const r = i >> 1, first = i % 2 === 0; return (r % 2 === 0) === first ? 1 : 3; };
      const cars = here.map(q => {
        const i = t.cars.indexOf(q), [pic, say] = WHAT[q.kind], free = !q.price;
        const how = q.price ? 'In the store soon' : q.claim ? '' : !q.open ? (q.need ? 'Win ' + q.need + (q.need > 1 ? ' levels' : ' level') : 'After the ' + t.cars[2].price + ' car') : 'Next in line';
        const b = button('wagon' + (q.price ? ' pay' : '') + (q.claim ? ' open' : ''), '', () => { const got = save().claimCar(i); if (got) { sfx('coin'); refresh(); train(); } }); b.disabled = !q.claim;
        b.style.gridArea = (2*(q.place >> 1)+1) + ' / ' + col(q.place); b.append(art(pic, q.price ? 52 : 46), el('b', 'what', say(q.amount)), el('span', 'how', how), el('span', 'tag', q.price ? q.price : q.claim ? 'Claim' : 'Free'));
        if (free && !q.claim) { const lock = el('i', 'lock'); lock.setAttribute('aria-hidden', 'true'); b.append(lock); } else if (q.claim && q.need) { const lock = el('i', 'lock falls'); lock.setAttribute('aria-hidden', 'true'); b.append(lock); }
        return b;
      });
      // the track between them: sideways inside a row (the arrow points toward the front), upward between rows, and the way in under the last car
      const links = [];
      for (let r = 0; r < rows; r++) { if (2*r+1 < n) { const l = el('i', 'link side ' + (r % 2 ? 'east' : 'west')); l.style.gridArea = (2*r+1) + ' / 2'; links.push(l); }
        if (r < rows-1) { const u = el('i', 'link up'); u.style.gridArea = (2*r+2) + ' / ' + (r % 2 ? 1 : 3); links.push(u); } }
      if (n) { const tail = el('i', 'link tail ' + (col(n-1) === 3 ? 'straight' : 'around')); tail.style.gridArea = (2*rows) + ' / 1 / auto / 4'; links.push(tail); }
      const fill = el('i'); fill.style.width = t.wins/t.of*100+'%'; const road = el('div', 'train', ...links, ...cars); road.style.gridTemplateRows = Array.from({length:rows}, () => 'auto 24px').join(' ') + ' 40px';
      info(t.name, 'Here today only: ' + workshopEvents.left(t.ends-Date.now()) + ' left.', [['Close', () => {}, 'go']], false, {fit:true, parts:[el('div', 'meter', el('div', 'track', fill), el('span', '', t.wins+'/'+t.of+' wins')), n ? road : el('p', '', 'Every car is collected. A new train comes in two days.')]});
    }

    // ----- the store -----
    const each = n => [['hammer', n+' hammer'+(n > 1 ? 's' : '')], ['freezeIcon', n+' freeze'+(n > 1 ? 's' : '')], ['sand', n+' hourglass'+(n > 1 ? 'es' : '')]];
    // Locked prices (Dec 28/29): no ads, no cosmetic carts. What a pack holds is provisional until it is ruled on.
    function goods() {
      const s = save().peek(), list = [], on = save().live().find(e => e.token), tree = save().tree();
      list.push({id:'starter', pic:() => art('gift'), name:'Starter Bundle', short:'Starter', line:'A good beginning', tag:'Once', price:'$1.99', holds:[['heart', 'All 5 hearts'], ['coins', '250 coins'], ...each(2)]});
      if (on) list.push({id:'season', pic:() => sticker(on, 46), name:on.name+' Special', short:'Holiday', line:'A holiday bundle, only while the event is on', tag:workshopEvents.left(on.end-Date.now())+' left', price:'$4.99', holds:[['coins', '1,000 coins'], ['heart', '1 hour of unlimited lives'], ['hammer', '1 hammer'], ['sand', '1 hourglass'], ['freezeIcon', '2 freezes'], ['bulb', '3 hints']]});
      list.push({id:'tools', pic:() => art('hammer'), name:'Tool Pack', line:'Hammers, freezes, hourglasses and hints', price:'$1.99', holds:[...each(2), ['bulb', '2 hints']]});
      for (const [n, price] of [[100, '$0.99'], [350, '$2.99'], [800, '$5.99']]) list.push({id:'coins'+n, pic:() => art('coins'), name:n+' coins', line:n === 100 ? 'A handful' : n === 350 ? 'A good stack' : 'The big pile', price, holds:[['coins', n+' coins']]});
      list.push({id:'pro', pic:() => art('gift'), name:'Bonus Pack', line:'A bonus chapter, coming soon', tag:'Soon', price:'$5.99', soon:true, holds:[['gift', 'What is inside will be shown here before it opens']]});
      list.push({id:'refill', pic:() => art('heart', 40), name:'Refill hearts', line:'All five, right now', price:C.REFILL+' coins', holds:[['heart', s.hearts >= C.HEARTS ? 'Your hearts are full' : 'Fills all 5 hearts'], ['coins', 'You have '+s.coins.toLocaleString('en-US')+' coins']], buy:() => save().refill(), off:s.hearts >= C.HEARTS || s.coins < C.REFILL, why:s.hearts >= C.HEARTS ? 'Hearts are full' : s.coins < C.REFILL ? 'Not enough coins' : ''});
      return {list, tree};
    }
    // A tree hung with the month's tokens; outside December, a jar of them.
    function stash(t, size) {
      const box = el('div', 'stash' + (t.e.id === 'dec' || t.e.key.startsWith('dec') ? ' fir' : ' jar')); box.style.width = size+'px'; box.style.height = size*1.12+'px';
      const spots = [[50,26],[38,42],[62,44],[50,56],[28,62],[72,62],[40,74],[61,75],[22,80],[78,80]], n = Math.min(spots.length, Math.ceil(t.canes/8));
      for (let i = 0; i < n; i++) { const c = sticker(t.e, size*.25); c.style.left = spots[i][0]+'%'; c.style.top = spots[i][1]+'%'; c.style.transform = 'translate(-50%,-50%) rotate('+(i%3-1)*16+'deg)'; box.append(c); }
      return box;
    }
    const treeName = t => t.e.key.startsWith('dec') ? 'Candy Cane Tree' : t.e.token.many.replace(/^./, c => c.toUpperCase())+' Jar';
    function treeCard(t) {
      return {id:'tree', pic:() => piece('display', 'disp'), name:treeName(t), line:t.canes ? t.canes+' '+t.e.token.many+' ready to add' : 'Fills as you win '+t.e.token.many, price:'$2.99', part:(t.at+Math.min(t.canes, t.need))/t.of};
    }
    // A prize as the sticker it is won as; drawn again while its picture is on the way.
    function prize(p, label) {
      const c = el('canvas'); c.width = c.height = 156; let tries = 0; const paint = () => { const q = c.getContext('2d'), pic = workshopStickers.make(p); q.clearRect(0, 0, 156, 156); q.drawImage(pic, 0, 0, 156, 156); if (++tries < 8) setTimeout(paint, 180); }; paint(); c.setAttribute('role', 'img'); c.setAttribute('aria-label', label);
      return el('figure', '', c, el('figcaption', '', label));
    }
    const PRIZE = {scratch:n => n > 1 ? n+' scratches' : 'A scratch', coins:n => n+' coins', hammer:() => 'A hammer', freeze:() => 'A freeze', sand:() => 'An hourglass'};
    function treeDetail(t, back) {
      const many = t.e.token.many, mine = el('i', 'mine'), add = el('i', 'add'); mine.style.width = t.at/t.of*100+'%'; add.style.width = Math.min(t.of-t.at, t.canes)/t.of*100+'%';
      const bar = el('div', 'goal', el('div', 'two', mine, add)); bar.setAttribute('role', 'progressbar'); bar.setAttribute('aria-valuenow', t.at); bar.setAttribute('aria-valuemax', t.of); bar.setAttribute('aria-label', t.need+' more '+many+' for the next prize');
      const gets = [...t.lots.map(p => prize(p, PRIZE[p.kind](p.amount))), ...t.golden ? [prize({kind:'toy', id:t.e.token.toy, amount:1}, 'The golden toy')] : []];
      info(treeName(t), '', [[money({price:'$2.99'}), () => back(), 'go', true], ['Back', back]], false, {store:season(), parts:[
        el('div', 'tree-sum', el('div', 'gain', sticker(t.e, 40), el('b', '', '+'+t.canes+' '+many)), el('span', '', t.need+' more for the next prize'), bar),
        el('div', 'tree-wins', el('b', '', gets.length ? 'You will win' : 'Next prize'), el('div', '', ...gets.length ? gets : [prize(t.next, PRIZE[t.next.kind](t.next.amount))]))]});
    }
    const money = g => g.buy ? g.price : g.price + ' · soon';
    function card(g) {
      const name = el('b', '', g.short ?? g.name); if (g.tag) name.append(el('small', 'tag', g.tag));
      const words = el('span', 'what', name, el('span', '', g.line)); if (g.part !== undefined) { const fill = el('i'); fill.style.width = Math.min(100, g.part*100)+'%'; words.append(el('span', 'track', fill)); }
      const b = button('good' + (g.id === 'tree' ? ' big' : ''), '', () => g.id === 'tree' ? treeDetail(save().tree(), open) : detail(g)); b.append(g.id === 'tree' ? g.pic() : tile(g.pic()), words, el('span', 'price' + (g.buy ? ' coins' : '') + (g.off ? ' off' : ''), g.price)); return b;
    }
    function detail(g, back = open) {
      const lines = g.holds.map(([pic, text]) => el('li', '', pic ? art(pic, 34) : g.on ? sticker(g.on, 34) : el('span'), el('span', '', text)));
      info(g.name, g.line, [[g.soon ? 'Coming soon' : g.off && g.why ? g.why : g.buy ? 'Buy for '+g.price : money(g), () => { if (g.buy?.()) { sfx('coin'); refresh(); } back(); }, 'go', !g.buy || Boolean(g.off)], ['Back', back]], false, {store:season(), parts:[el('div', 'shown', g.pic()), el('ul', 'holds', ...lines)]});
    }
    function open() {
      const {list, tree} = goods(), coins = save().peek().coins, pill = el('span', 'coinpill', el('img', 'coin'), el('b', '', coins.toLocaleString('en-US')));
      pill.firstChild.src = 'ui/main/coin.webp'; pill.firstChild.alt = ''; pill.setAttribute('aria-label', coins + ' coins');
      const top = el('div', 'shop-top', piece('counter', 'counter'), pill);
      const sign = el('p', 'sign', 'Tap a card to see what is inside.');
      info('Workshop Store', '', [['Close', () => {}, 'go']], false, {store:season(), parts:[top, sign, el('div', 'goods', ...tree ? [card(treeCard(tree))] : [], ...list.map(card))]});
    }
    // Out of hearts, for those without love notes: once a day with an offer.
    function noHearts(puzzle) {
      const refill = goods().list.find(g => g.id === 'refill'), offer = {id:'offer', pic:() => art('hammer'), name:'Back in the game', line:'Full hearts and a hammer', tag:'Today', price:'$1.99', holds:[['heart', 'All 5 hearts'], ['hammer', '1 hammer']]}, show = () => { if (!save().peek().hearts) noHearts(puzzle); }, first = shown || save().offer();
      shown = first; const small = g => { const b = card(g); b.onclick = () => { sfx('tap'); detail(g, show); }; return b; };
      info('Out of hearts', 'All five come back at midnight.' + (puzzle ? '\nToday’s puzzle needs no hearts.' : ''), [['Wait for tomorrow', () => {}, 'go'], ...puzzle ? [['Today’s puzzle', puzzle]] : []], false, {parts:[...first ? [small(offer)] : [], small(refill)]});
      shown = false;
    }
    let shown = false;
    return {calendar:() => calendar(), store:open, train, noHearts};
  }
  return {create};
})();
