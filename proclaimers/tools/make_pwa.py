# Builds the Proclaimers Study Guide home-screen version (../) from the Claude version (tools/source.html) and ../data/*.json
# Run from the proclaimers/ folder: python3 -I tools/make_pwa.py
import os,re,json,shutil,hashlib,glob
h=open('tools/source.html',encoding='utf-8').read()
APPTAGS=('<link rel="manifest" href="manifest.webmanifest"><meta name="apple-mobile-web-app-capable" content="yes">'
 '<meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Proclaimers">'
 '<meta name="theme-color" content="#142a4f"><link rel="apple-touch-icon" href="pks-icon-180.png">')
k=h.lower().index('</head>'); h=h[:k]+APPTAGS+h[k:]
TAIL='<script>if("serviceWorker" in navigator)navigator.serviceWorker.register("sw.js").catch(function(){});</script>\n'
k=h.rindex('</body>'); h=h[:k]+TAIL+h[k:]
# Safety check: home-screen settings must sit inside <head>, or Safari makes a plain bookmark instead of an app.
_e=re.search(r'</head\s*>',h,re.I)
for _k in ('apple-mobile-web-app-capable','rel="manifest"','apple-touch-icon'):
    assert _e and 0<=h.find(_k)<_e.start(), 'STOP: '+_k+' is missing or outside <head>; Safari will not install this as an app'
open('index.html','w',encoding='utf-8').write(h)
data=sorted('data/'+os.path.basename(f) for f in glob.glob('data/*.json'))
ver=hashlib.sha1((h+''.join(open(f).read() for f in data)).encode()).hexdigest()[:10]
core=['./','./index.html','./manifest.webmanifest','./pks-icon-180.png','./pks-icon-512.png']+['./'+f for f in data]
open('sw.js','w').write('''/* Proclaimers Study Guide offline helper */
const CACHE='pks-%s', CORE=%s;
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()));});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('pks-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;
  const net=()=>fetch(r).then(res=>{if(res&&(res.ok||res.type==='opaque')){const c=res.clone();caches.open(CACHE).then(x=>x.put(r,c));}return res;});
  if(r.mode==='navigate'||/\\.json$/.test(new URL(r.url).pathname)){e.respondWith(net().catch(()=>caches.match(r,{ignoreSearch:true}).then(m=>m||caches.match('./index.html'))));return;}
  e.respondWith(caches.match(r).then(m=>m||net()));});
'''%(ver,json.dumps(core)))
json.dump({"name":"Proclaimers Study Guide","short_name":"Proclaimers","start_url":"./","scope":"./","display":"standalone","orientation":"any","background_color":"#fbfaf7","theme_color":"#142a4f","icons":[{"src":"pks-icon-180.png","sizes":"180x180","type":"image/png"},{"src":"pks-icon-512.png","sizes":"512x512","type":"image/png"}]},open('manifest.webmanifest','w'))
for f in ('pks-icon-180.png','pks-icon-512.png'): shutil.copy('tools/'+f,f)
print('built',len(h)//1024,'KB | data:',data,'| cache',ver)
