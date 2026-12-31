// The page's side of Game Center, reminders and iCloud: what is reported, when, and that two copies of a save never lose progress.
const {test}=require('node:test'),a=require('node:assert/strict'),S=require('../saves.js'),C=require('../app/campaign.js'),N=require('../app/native.js'),M=require('../app/merge.js');
const mem=()=>{const m=new Map();return{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,v),m};};
const IDS=['first_win','star_collector','toy_hunter','perfectionist','love_notes','level_50','quick_finish','workshop_regular'].map(k=>'com.gettribune.toyworkshop.ach.'+k);

test('every medal in the game has a Game Center id, all eight, none twice',()=>{
  const c=C.open(mem()),names=c.achievements().map(q=>q.name);a.equal(names.length,8);a.deepEqual(names.map(n=>N.IDS[n]).filter(Boolean).length,8);
  a.deepEqual(N.medals(c.achievements()).map(q=>q.id).sort(),[...IDS].sort());
});
test('a medal reports its percent, capped below 100 until it is earned',()=>{
  const q=(have,need,done)=>({name:'Star Collector',have,need,done});
  a.equal(N.percent(q(0,25,false)),0);a.equal(N.percent(q(12,25,false)),48);a.equal(N.percent(q(24,25,false)),96);a.equal(N.percent(q(25,25,true)),100);
});
test('the leaderboards are total stars and the furthest level, from the save only',()=>{
  const c=C.open(mem());c.win(1,80,1);c.win(2,80);const b=N.boards(c.peek());
  a.deepEqual(b.map(q=>q.id),['com.gettribune.toyworkshop.lb.stars','com.gettribune.toyworkshop.lb.levels']);a.equal(b[1].value,2);a.equal(b[0].value,Object.values(c.peek().stars).reduce((n,v)=>n+v,0));
});
test('only what changed is sent, and nothing at zero',()=>{
  const items=[{id:'x',percent:0},{id:'y',percent:40},{id:'z',percent:100}];
  a.deepEqual(N.fresh(items,{},'percent').map(q=>q.id),['y','z']);a.deepEqual(N.fresh(items,{y:40},'percent').map(q=>q.id),['z']);a.deepEqual(N.fresh(items,{y:40,z:100},'percent'),[]);
});
test('with no app around nothing is sent and nothing breaks',()=>{
  a.equal(N.present(),false);a.equal(N.send({x:1}),false);const c=C.open(mem());N.attach(c,mem());N.tell();a.equal(N.cloud('{}'),false);
});

const on=()=>({...S.defaults(),settings:{...S.defaults().settings,reminders:true}}),at=(d,h=12)=>new Date(2026,11,d,h,0,0);
test('reminders are off by default and the setting is saved as a plain flag',()=>{
  a.equal(S.defaults().settings.reminders,false);a.deepEqual(N.plan(S.defaults(),at(10)),[]);
  const c=C.open(mem());c.setting('reminders',true);a.equal(C.open(c.copy&&mem()).peek().settings.reminders,false);a.equal(c.peek().settings.reminders,true);
});
test('a gift reminder tomorrow, a miss-you after three and after seven days, then nothing',()=>{
  const p=N.plan(on(),at(10));a.deepEqual(p.map(q=>q.kind),['gift','miss','miss']);
  a.deepEqual(p.map(q=>new Date(q.at).getDate()),[11,13,17]);a.ok(p.every(q=>{const d=new Date(q.at);return d.getHours()>=10&&d.getHours()<20;}));
});
test('never more than one a day; an ending event wins over the others and is the day before its last day',()=>{
  const end=new Date(2026,11,14).getTime(),p=N.plan(on(),at(10),[{name:'Winter Fair',end}]),days=p.map(q=>new Date(q.at).getDate());
  a.equal(new Set(days).size,days.length);a.ok(days.includes(12));const e=p.find(q=>q.kind==='event');a.equal(new Date(e.at).getDate(),12);a.match(e.title,/^⏳ Winter Fair ends tomorrow$/);
  a.equal(p.filter(q=>new Date(q.at).getDate()===12).length,1);
});
test('an event that ends today or tomorrow gets no reminder, and none ever lands in the past',()=>{
  const p=N.plan(on(),at(10),[{name:'Soon',end:new Date(2026,11,11).getTime()}]);a.ok(!p.some(q=>q.kind==='event'));a.ok(p.every(q=>q.at>at(10).getTime()));
});
test('the reminder lines say nothing about hearts, coins or buying',()=>{
  const text=JSON.stringify([N.LINES.gift,N.LINES.miss3,N.LINES.miss7,N.LINES.event('X')]).toLowerCase();for(const w of ['heart','coin','buy','sale','$','offer'])a.ok(!text.includes(w),w);
});

const base=()=>{const s=S.defaults();return {...s,revision:5,completedThrough:10,coins:100,stars:{'level-001':3,'level-002':1},shelf:{a:1},love:{...s.love,total:4}};};
test('merging two saves never lowers progress, whichever is newer',()=>{
  const x=base(),y={...base(),revision:9,completedThrough:7,coins:30,stars:{'level-001':2,'level-003':3},shelf:{b:1},love:{...x.love,total:9},feats:{quick:2,dares:0}};
  for(const [p,q] of [[x,y],[y,x]]){const m=M.merge(p,q);a.equal(m.completedThrough,10);a.deepEqual(m.stars,{'level-001':3,'level-002':1,'level-003':3});a.deepEqual(m.shelf,{a:1,b:1});a.equal(m.love.total,9);a.equal(m.feats.quick,2);}
  a.equal(M.merge(x,y).coins,30);a.equal(M.merge(y,x).coins,30);
});
test('on equal revision this device wins the rest, and fewer practice moves is the better score',()=>{
  const x={...base(),coins:11,practiceBestMoves:{p:8}},y={...base(),coins:22,practiceBestMoves:{p:5,q:9}};const m=M.merge(x,y);a.equal(m.coins,11);a.deepEqual(m.practiceBestMoves,{p:5,q:9});
});
test('the merged save is a valid save, and a bought car stays bought',()=>{
  const x=base(),y={...base(),revision:2,train:{...x.train,paid:1}};const m=M.merge(x,y);a.equal(m.train.paid,1);S.decode(JSON.stringify({...m,revision:5}));
});
test('syncing in another device\'s copy keeps both players\' progress, sets the old copy aside, and does nothing when they match',()=>{
  const st=mem(),c=C.open(st);c.win(1,80,1);const mine=JSON.parse(c.copy()),other={...mine,revision:mine.revision+3,completedThrough:30,stars:{...mine.stars,'level-020':3},coins:5};
  a.equal(c.sync(JSON.stringify(other)),true);const now=c.peek();a.equal(now.completedThrough,30);a.equal(now.stars['level-020'],3);a.ok(now.stars['level-001']>=1);a.ok(st.getItem('toy-workshop.save.before-sync'));
  a.equal(c.sync(c.copy()),false);
});

test('the daily streak counts days in a row, starts over after a missed day, and keeps the best',()=>{
  let day=new Date(2026,11,10,12),st=mem();const open=()=>C.open(st,{clock:()=>day});
  const come=(d)=>{day=new Date(2026,11,d,12);const c=open();c.checkIn();return c.streak();};
  const n=r=>({count:r.count,best:r.best});a.deepEqual(n(come(10)),{count:1,best:1});a.deepEqual(n(come(10)),{count:1,best:1});a.deepEqual(n(come(11)),{count:2,best:2});a.deepEqual(n(come(12)),{count:3,best:3});
  a.deepEqual(n(come(15)),{count:1,best:3});a.deepEqual(n(come(16)),{count:2,best:3});
  day=new Date(2026,11,20,12);a.equal(open().streak().count,0);                  // a streak she has not kept up shows nothing until she comes by
  day=new Date(2027,0,1,12);st=mem();come(0);                                      // across a month and a year
  day=new Date(2026,11,31,12);st=mem();open().checkIn();day=new Date(2027,0,1,12);open().checkIn();a.equal(open().streak().count,2);
});
test('the calendar knows the streak, and merging keeps the further-on one and the best of both',()=>{
  const x={...base(),streak:{day:'2026-12-10',count:4,best:4,paid:3}},y={...base(),streak:{day:'2026-12-12',count:2,best:9,paid:0}};
  const m=M.merge(x,y);a.deepEqual(m.streak,{day:'2026-12-12',count:2,best:9,paid:2});S.decode(JSON.stringify({...m,revision:5}));
});

test('days in a row pay 10, 15, 20, 25, then 30 coins a day, plus gifts at 3 and 7 days, never hearts, and never twice',()=>{
  let day=new Date(2026,11,1,12);const st=mem(),open=()=>C.open(st,{clock:()=>day,random:()=>.5});
  const claim=d=>{day=new Date(2026,11,d,12);const c=open();c.checkIn();const got=c.claimGift()||[];return {streak:got.filter(p=>p.streak),paid:c.peek().streak.paid,next:c.streak().next};};
  const coins=r=>r.streak.filter(p=>p.kind==='coins').reduce((t,p)=>t+p.amount,0),tools=r=>r.streak.filter(p=>['freeze','hammer','sand'].includes(p.kind));
  const paid=[1,2,3,4,5,6,7,8].map(d=>claim(d));
  a.deepEqual(paid.map(coins),[10,15,20+100,25,30,30,30,30],'daily coins, and 100 more on the third day');
  a.deepEqual(paid.map(r=>tools(r).length),[0,0,0,0,0,0,3,0],'day 7 gives one of each tool, and no extra tool is added');
  a.ok(paid.every(r=>!r.streak.some(p=>p.kind==='heart')));a.equal(paid[6].paid,7);a.deepEqual([paid[0].next,paid[3].next,paid[7].next],[3,7,14]);
  a.equal(claim(8).streak.length,0,'the same day pays nothing more');
  claim(11);const restart=claim(12);a.equal(coins(restart),15,'a missed day starts the count again at one: 10, then 15');
  a.equal(claim(13).streak.filter(p=>p.kind==='coins').reduce((t,p)=>t+p.amount,0),20+100,'and the third day of the new run pays the gift again');
});
test('older saves without the paid mark still open, and merging never pays a gift twice',()=>{
  const old={...base(),streak:{day:'2026-12-10',count:4,best:4}};a.equal(S.decode(JSON.stringify({...old,revision:5})).streak.paid,0);
  const x={...base(),streak:{day:'2026-12-10',count:8,best:8,paid:7}},y={...base(),streak:{day:'2026-12-10',count:8,best:8,paid:3}};a.equal(M.merge(x,y).streak.paid,7);
  const z={...base(),streak:{day:'2026-12-12',count:1,best:9,paid:0}};a.equal(M.merge(x,z).streak.paid,1);
});
