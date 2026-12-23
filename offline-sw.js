// Keeps the whole game on the phone. The program itself is stored before this version takes over; music, toys, clothes and scenes follow while
// she plays, each under its own fingerprint, so an update only fetches what changed. Everything is relative, so separate copies stay separate.
const scope = self.registration.scope, prefix = 'toy-workshop-offline:' + scope + ':';
const CORE = {"index.html":"e1985ebc4c324f25","manifest.webmanifest":"09611eefe1f27b71","icon-180.png":"a7857fb9215f0e56","icon-192.png":"95b9d8f934ef15b9","icon-512.png":"644f5decd901846c","icon-mask-512.png":"b92f8e39cb670593"}, EXTRA = {"audio/birthday.mp3":"b30abfdf60f03a7c","audio/carols.mp3":"6efd65a6b3269126","audio/christmas.mp3":"d4fb5acaaecfd125","audio/effects.mp3":"5a32ae79fbc3187e","audio/fireworks.mp3":"50ced8aeae554973","audio/harvest.mp3":"53a4cedd250ffcf5","audio/newyear.mp3":"639fa713f935e667","audio/spooky.mp3":"fd310f2e198226a3","audio/spring.mp3":"541121d93495830e","audio/valentine.mp3":"908ccde5643813a6","audio/w01.mp3":"d0bc598674b67958","audio/w02.mp3":"c222695d7c332d07","audio/w03.mp3":"1b5ac01946e78651","audio/w04.mp3":"8deb4064c61af4c9","audio/w05.mp3":"3caabbd11b959268","audio/w06.mp3":"fa0b63b57862f8fa","audio/w07.mp3":"cce988685ed4f477","audio/w08.mp3":"649cfc706e7bb2fb","audio/w09.mp3":"dd648a823b8495bc","audio/w10.mp3":"9e20ea3ed0abf1a6","audio/w11.mp3":"e584403dfb9ab26b","audio/w12.mp3":"d9a84cd07c9fd64c","audio/w13.mp3":"b6d7aaef8d3a67b8","audio/w14.mp3":"2937422aa9b6c711","audio/w15.mp3":"377c3757e2175dbc","audio/w16.mp3":"b7b205f8f7dc3573","audio/w17.mp3":"ac398b1d15b1cb30","audio/w18.mp3":"3bad17af02af5c89","audio/w19.mp3":"9fec90137e80b7a4","audio/w20.mp3":"9809494c03933668","toys/beach.webp":"07ffde8abfaa9c05","toys/birds.webp":"5818b3cdc5e8fe29","toys/breakfast.webp":"929132881a025317","toys/bugs.webp":"dcdd80dcd985c6fb","toys/cakes.webp":"70262774f9aa4a1c","toys/camp.webp":"c30b3d7a52feb218","toys/candy.webp":"ada65fa8432d601f","toys/cars.webp":"e7e9c9679fdd3f85","toys/cats.webp":"35577b4c56744f47","toys/circus.webp":"35ce5d3d5b856ecf","toys/classics.webp":"5a685cf4e120174a","toys/critters.webp":"e355926b3fb5dbde","toys/diner.webp":"13caac20bc54e79e","toys/dinos.webp":"3022e4eb4685b859","toys/dogs.webp":"3f60bfa531c7fc36","toys/dollhouse.webp":"67652266360675e4","toys/ev-anniversary.webp":"120c20bbe0cf6937","toys/ev-apr.webp":"1d1ea908225d34d1","toys/ev-aug.webp":"ba9af99c16c0717b","toys/ev-birthday.webp":"77e021337d7ed08e","toys/ev-days.webp":"e10bb60d194595ee","toys/ev-dec.webp":"cd5e2467992ab21f","toys/ev-feb.webp":"44e4b562ec572558","toys/ev-jan.webp":"804b6f000e55d0ca","toys/ev-jul.webp":"b22f651034e784d5","toys/ev-jun.webp":"85667cc5a5215789","toys/ev-mar.webp":"ce950dfd97b9130d","toys/ev-may.webp":"5e4a9509adedddfd","toys/ev-nov.webp":"021f0ba2338ba7c3","toys/ev-oct.webp":"e9bab21013b46961","toys/ev-sep.webp":"46ee27cd8ac82d9c","toys/farm.webp":"43c8a2ee3e2baa99","toys/flowers.webp":"471c78c17f09e28c","toys/frozen.webp":"630929f79c97bc7e","toys/fruit.webp":"a35cf07edd6e25ea","toys/garden.webp":"339d1dfe161a3604","toys/harbor.webp":"64916c7dffe80e2a","toys/hats.webp":"8e2d0079d715ab48","toys/legends.webp":"4a147d976eab5def","toys/love.webp":"b0c9750997310de2","toys/machines.webp":"0fb28dd74e9e19d7","toys/monsters.webp":"04ac46c94bee1f51","toys/music.webp":"9a9abce5baab714a","toys/ocean.webp":"123da2602cbaba4d","toys/pirates.webp":"1d71d60d746deb97","toys/railway.webp":"ffedf853195bfbf8","toys/rides.webp":"48590b4dc5400bc5","toys/robots.webp":"29807c90cf30b905","toys/safari.webp":"c8764eb9f9aff530","toys/school.webp":"f715dde5cf7acd0d","toys/sewing.webp":"6117f0e460ba2df4","toys/sky.webp":"dc1488404db6c25b","toys/space.webp":"b2c4bc57eddd628d","toys/sports.webp":"2c86703e38b68a25","toys/story.webp":"3a944b6c841484e8","toys/tea.webp":"864fa6d8ddfa72af","toys/teddies.webp":"da282568204100e3","toys/tools.webp":"68e5b19f9213686e","toys/town.webp":"2afac7be60c15237","toys/treats.webp":"adf98e17ee899deb","toys/trophies.webp":"cdfbfe8c2488d832","toys/veggies.webp":"c5a8ca8b405f86bb","toys/village.webp":"0d5dabe14aa4fb37","toys/weather.webp":"39f99d20d0d865fd","toys/wonders.webp":"d9294c13f605670d","toys/woods.webp":"2eeb8c7f1a7f457a","avatar/body.webp":"cb1dcff6f82944c9","avatar/crests.webp":"7f4266eb264c2b7f","avatar/ears.webp":"d25c0ce17b342d25","avatar/face.webp":"10c4b3ad73df33ee","avatar/hair.webp":"706bd629f3bb6761","avatar/hat.webp":"6d3736bbf4f149b5","avatar/neck.webp":"0ea8534f28a94ceb","avatar/skin.webp":"c7ae139548b4d415","scenes/t03.webp":"717b2b410658e6f3","scenes/t04.webp":"4dc82f6f1db67125","scenes/t05.webp":"502a8f41d746fac3","scenes/t06.webp":"6655521920a44318","scenes/t07.webp":"a087cccc2fb08d60","scenes/t08.webp":"bb48a7fe9523d11b","scenes/t09.webp":"45433cd022818acc","scenes/t10.webp":"8dc5c4a6d8c7f019","scenes/t11.webp":"b6aa35d31747c541","scenes/t12.webp":"925b47eb4643bb5c","scenes/t13.webp":"ca01dcc31e31e68e","scenes/t14.webp":"0f0e82b400188256","scenes/t15.webp":"7f17c4a5d19559e3","scenes/t16.webp":"2be00008fc391951","scenes/t17.webp":"c5e1aa7cd3eb9ad8","scenes/t18.webp":"9d03ed9a2d65ca38","scenes/t19.webp":"6de3eca1e3d787af","scenes/t20.webp":"4124a82e57860dff","scenes/w01.webp":"567328bc73d3211c","scenes/w02.webp":"c5080ba9c2c527d0","scenes/w03.webp":"56713cd0447f0e05","scenes/w04.webp":"60ac8485d075a60b","scenes/w05.webp":"d9ff91c9d1a4a9e2","scenes/w06.webp":"197a12e42ac7a43e","scenes/w07.webp":"71ab7f71c45a9152","scenes/w08.webp":"589fa6aabe4ffdb9","scenes/w09.webp":"75c5288b88a174e1","scenes/w10.webp":"a2d925c326c85a39","scenes/w11.webp":"bc35b48f207bece2","scenes/w12.webp":"cff521712496f9c2","scenes/w13.webp":"e03cc43a2c347d55","scenes/w14.webp":"d433ea0e5356d205","scenes/w15.webp":"68028dacf335872c","scenes/w16.webp":"175a8ee2b2215678","scenes/w17.webp":"db6c20d6aafb29fd","scenes/w18.webp":"b7a2fbeca9a2b8b2","scenes/w19.webp":"aac59974edd1fd7d","scenes/w20.webp":"eb076f7162a4f6f9"};                    // path: fingerprint, filled in by tools/build.py
const coreName = prefix + 'core:26e910102094597f', filesName = prefix + 'files';
const at = path => new URL(path, scope).href, keyed = path => at(path) + '?' + EXTRA[path];
const print = async data => [...new Uint8Array(await crypto.subtle.digest('SHA-256', data))].map(b => b.toString(16).padStart(2, '0')).join('').slice(0, 16);

self.addEventListener('install', event => {
  // A failed download must not retire the previous working version.
  event.waitUntil(caches.open(coreName).then(cache => cache.addAll(Object.keys(CORE).map(path => new Request(at(path), {cache:'reload'})))));
});
self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    for (const name of await caches.keys()) if (name.startsWith(prefix) && name !== coreName && name !== filesName) await caches.delete(name);
    const files = await caches.open(filesName), wanted = new Set(Object.keys(EXTRA).map(keyed));
    for (const request of await files.keys()) if (!wanted.has(request.url)) await files.delete(request);
    await self.clients.claim();
  })());
});
async function core(path) {
  return await (await caches.open(coreName)).match(at(path)) || new Response('Part of the game is missing. Connect to the internet and open it again.', {status:503});
}
// From the phone if it is there; otherwise from the network, and kept if it is exactly the file this version expects.
async function extra(path) {
  const cache = await caches.open(filesName), kept = await cache.match(keyed(path)); if (kept) return kept;
  const got = await fetch(new Request(at(path), {cache:'no-cache'})); if (!got.ok) return got;
  const data = await got.arrayBuffer(), headers = {'content-type':got.headers.get('content-type') || 'application/octet-stream'};
  if (await print(data) === EXTRA[path]) try { await cache.put(keyed(path), new Response(data, {headers})); } catch { /* no room left: it still plays while online */ }
  return new Response(data, {headers});
}
self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET') return;
  const url = event.request.url.split(/[?#]/)[0]; if (!url.startsWith(scope)) return;
  const path = decodeURIComponent(url.slice(scope.length)), page = event.request.mode === 'navigate' && (path === '' || path === 'index.html');
  if (page || Object.hasOwn(CORE, path)) event.respondWith(core(page ? 'index.html' : path));
  else if (Object.hasOwn(EXTRA, path)) event.respondWith(extra(path));
});
// The page asks what is still missing, then fetches those files itself; asking for a file is what stores it.
self.addEventListener('message', event => {
  if (event.data !== 'workshop-offline-check' || !event.ports[0]) return;
  event.waitUntil((async () => {
    const cache = await caches.open(coreName), files = await caches.open(filesName), here = new Set((await files.keys()).map(r => r.url));
    const whole = (await Promise.all(Object.keys(CORE).map(path => cache.match(at(path))))).every(Boolean);
    event.ports[0].postMessage({core:whole, total:Object.keys(EXTRA).length, missing:Object.keys(EXTRA).filter(path => !here.has(keyed(path)))});
  })().catch(() => event.ports[0].postMessage({core:false, total:0, missing:[]})));
});
