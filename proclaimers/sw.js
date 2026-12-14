/* Proclaimers Study Guide offline helper */
const CACHE='pks-0771ea97f4', CORE=["./", "./index.html", "./manifest.webmanifest", "./pks-icon-180.png", "./pks-icon-512.png", "./data/ch01.json", "./data/index.json"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()));});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('pks-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;
  const net=()=>fetch(r).then(res=>{if(res&&(res.ok||res.type==='opaque')){const c=res.clone();caches.open(CACHE).then(x=>x.put(r,c));}return res;});
  if(r.mode==='navigate'||/\.json$/.test(new URL(r.url).pathname)){e.respondWith(net().catch(()=>caches.match(r,{ignoreSearch:true}).then(m=>m||caches.match('./index.html'))));return;}
  e.respondWith(caches.match(r).then(m=>m||net()));});
