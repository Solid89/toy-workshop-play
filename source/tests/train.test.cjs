const test=require('node:test'),a=require('node:assert/strict'),C=require('../app/campaign.js');
const mem=()=>{const m=new Map();return {getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)};};
test('a train every other day: two cars open with wins, the rest wait on the pay car',()=>{
  let now=new Date(2026,7,3,12);const s=mem(),g=C.open(s,{clock:()=>now,random:()=>.5});g.state();
  if(!g.train()){now=new Date(2026,7,4,12);g.forget();}
  let t=g.train();a.equal(t.cars.length,8);a.equal(g.claimCar(0),null);
  g.win(1,9,0);a.equal(g.claimCar(0)[0].kind,'coins');a.equal(g.claimCar(0),null);a.equal(g.claimCar(1),null);g.win(2,9,0);g.win(3,9,0);a.ok(g.claimCar(1));
  a.equal(g.claimCar(2),null);a.equal(g.claimCar(3),null);
  now=new Date(now.getTime()+864e5);g.forget();a.equal(g.train(),null);
});
test('no heart is spent while lives are unlimited, and a hint is carried by old saves',()=>{
  let now=new Date(2026,7,3,12);const m=mem(),g=C.open(m,{clock:()=>now,random:()=>.5}),s=g.state();
  s.unlimited=now.getTime()+6e4;delete s.inventory.hint;delete s.train;m.setItem('toy-workshop.save',JSON.stringify(s));g.forget();
  a.equal(g.state().inventory.hint,3);a.ok(g.unlimited()>0);g.lose(1);a.equal(g.state().hearts,C.HEARTS);now=new Date(2026,7,3,13);g.forget();g.lose(1);a.equal(g.state().hearts,C.HEARTS-1);
  const q=g.state();q.inventory.sand=1;q.coins=400;m.setItem('toy-workshop.save',JSON.stringify(q));g.forget();
  a.equal(g.buyTime(),true);a.equal(g.state().coins,400);a.equal(g.buyTime(),true);a.equal(g.state().coins,0);a.equal(g.buyTime(),false);
});
test('the train runs toward its front: collected cars leave, and only the first two places can be claimed',()=>{
  let now=new Date(2026,7,3,12);const m=mem(),g=C.open(m,{clock:()=>now,random:()=>.5});g.state();
  if(!g.train()){now=new Date(2026,7,4,12);g.forget();}
  g.win(1,9,0);const key=g.state().train.key,set=(wins,got,paid)=>{const s=g.state();s.train={key,wins,got,paid};m.setItem('toy-workshop.save',JSON.stringify(s));g.forget();};
  set(3,0,0);let t=g.train();a.deepEqual(t.cars.map(q=>q.place),[0,1,2,3,4,5,6,7]);a.deepEqual(t.cars.map(q=>q.claim),[true,true,false,false,false,false,false,false]);
  g.claimCar(0);g.claimCar(1);t=g.train();a.deepEqual(t.cars.map(q=>q.place),[-1,-1,0,1,2,3,4,5]);a.ok(t.cars.every(q=>!q.claim),'the pay car waits for money, the ones behind it for the pay car');
  set(3,3,1);t=g.train();a.deepEqual(t.cars.map(q=>q.place),[-1,-1,-1,0,1,2,3,4]);a.deepEqual(t.cars.map(q=>q.claim),[false,false,false,true,true,false,false,false]);
  a.equal(g.claimCar(5),null,'a car behind the top two cannot be claimed yet');a.ok(g.claimCar(3));t=g.train();a.equal(t.cars[5].claim,true);a.equal(t.cars[6].claim,false);
});
test('the medals count from the save: first win, stars and perfect levels',()=>{
  const now=new Date(2026,7,3,12),g=C.open(mem(),{clock:()=>now,random:()=>.5});g.state();
  let m=g.achievements();a.equal(m.length,8);a.ok(m.every(q=>!q.done&&q.have===0));
  for(let n=1;n<=10;n++)g.win(n,9,0);m=g.achievements();
  a.ok(m[0].done);a.ok(m[1].have>0);a.equal(m[1].need,25);a.ok(m[5].have===10&&!m[5].done);a.equal(m[6].name,'Quick Finish');a.equal(m[6].have,0);a.equal(m[7].name,'Workshop Regular');a.ok(m[7].have<=5);
  g.win(11,9,0,0,0,true);m=g.achievements();a.ok(m[6].done&&m[6].have===1,'a win with 30 seconds left');g.win(12,9,0,0,0,false);a.equal(g.achievements()[6].have,1,'a slow win adds nothing');
});
