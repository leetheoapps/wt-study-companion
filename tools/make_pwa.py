# Builds the Watchtower Study Companion home-screen version (pwa/) from the Claude version (index.html) + weeks/*.json
import os,re,json,shutil,hashlib,datetime
src=open('index.html',encoding='utf-8').read()
i=src.lower().find('<!doctype html>',1); h=src[i:src.rindex('</html>')+7] if i>0 else src
cut=(datetime.date.today()-datetime.timedelta(days=13)).isoformat()
ids=sorted(x for x in json.load(open('weeks/index.json')) if x>=cut)
wk=[json.load(open(f'weeks/{x}.json')) for x in ids]
for w in wk: w.setdefault('id',w['start'])
# home-screen tags must sit inside <head>, or Safari makes a plain bookmark instead of an app
APPTAGS='<title>Watchtower Study Companion</title><link rel="manifest" href="manifest.webmanifest"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="WT Study"><meta name="theme-color" content="#2f6b5e"><link rel="apple-touch-icon" href="wsc-icon-180.png">'
HEAD='''<style>#netpill{position:fixed;right:10px;bottom:84px;z-index:99;font:600 13px/1 system-ui,sans-serif;padding:8px 12px;border-radius:20px;background:#fff;border:1px solid #ddd;color:#555;box-shadow:0 2px 8px rgba(0,0,0,.12);pointer-events:none;transition:opacity .4s}#netpill i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:7px;background:#3a9a5b}#netpill.off i{background:#c8862a}#netpill.fade{opacity:0}</style>
<script type="application/json" id="embeddedWeeks">'''+json.dumps(wk,ensure_ascii=False).replace('</','<\\/')+'</script>\n'
t=re.search(r'<title>[^<]*</title>',h).group(0); h=h.replace(t,t+'\n'+HEAD,1)
k=h.lower().index('</head>'); h=h[:k]+APPTAGS+h[k:]
old='  if (!manualPick) pickDue();'
assert old in h
h=h.replace(old,"  if (!weeks.length){ try { weeks = JSON.parse(document.getElementById('embeddedWeeks').textContent) || []; } catch(e){} if (weeks.length) dbState = 'ok'; }\n"+old,1)
TAIL='''<div id="netpill" aria-live="polite"><i></i><span></span></div>
<script>(function(){var p=document.getElementById('netpill'),s=p.querySelector('span'),t=null;function show(){var on=navigator.onLine;p.classList.toggle('off',!on);s.textContent=on?'Online \\u00b7 up to date':'Offline mode \\u00b7 everything is saved on this iPad';p.classList.remove('fade');clearTimeout(t);if(on)t=setTimeout(function(){p.classList.add('fade')},4000);}addEventListener('online',show);addEventListener('offline',show);show();if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(function(){});})();</script>
'''
k=h.rindex('</body>');h=h[:k]+TAIL+h[k:]
os.makedirs('pwa/weeks',exist_ok=True)
# Safety check: home-screen settings must sit inside <head>, or Safari makes a plain bookmark instead of an app.
_e=re.search(r'</head\s*>',h,re.I)
for _k in ('apple-mobile-web-app-capable','rel="manifest"','apple-touch-icon'):
    assert _e and 0<=h.find(_k)<_e.start(), 'STOP: '+_k+' is missing or outside <head>; Safari will not install this as an app'
open('pwa/index.html','w',encoding='utf-8').write(h)
shutil.copy('weeks/index.json','pwa/weeks/index.json')
for x in json.load(open('weeks/index.json')): shutil.copy(f'weeks/{x}.json',f'pwa/weeks/{x}.json')
ver=hashlib.sha1(h.encode()).hexdigest()[:10]
open('pwa/sw.js','w').write(open('tools/sw.template.js').read().replace('__VER__',ver))
for f in ('manifest.webmanifest','wsc-icon-180.png','wsc-icon-512.png','.nojekyll'):shutil.copy('tools/'+f,'pwa/'+f)
print('built',len(h)//1024,'KB | weeks:',ids,'| cache',ver)
