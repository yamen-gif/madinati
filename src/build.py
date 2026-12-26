"""Build the game.
  python3 src/build.py <quran.json>
  -> index.html          (Claude artifact: audio from files the parent imports or none)
  -> site/               (standalone web app: streams recitation from everyayah.com, installable)
"""
import json, sys, os, hashlib
from PIL import Image, ImageDraw

q = json.load(open(sys.argv[1], encoding='utf-8'))
tpl = open('src/template.html', encoding='utf-8').read()
js = json.dumps(q, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
for mark in ('/*@@QURAN@@*/', '/*@@STREAM@@*/false', '<!--@@HEAD@@-->'):
    assert tpl.count(mark) == 1, mark
base = tpl.replace('/*@@QURAN@@*/', js)

open('index.html', 'w', encoding='utf-8').write(base.replace('<!--@@HEAD@@-->', ''))

os.makedirs('site', exist_ok=True)
import shutil
if os.path.isdir('models'):
    shutil.copytree('models', 'site/models', dirs_exist_ok=True)
head = ('<link rel="manifest" href="manifest.webmanifest">'
        '<meta name="theme-color" content="#2fa35e">'
        '<meta name="apple-mobile-web-app-capable" content="yes">'
        '<meta name="mobile-web-app-capable" content="yes">'
        '<meta name="apple-mobile-web-app-title" content="مدينتي">'
        '<link rel="apple-touch-icon" href="icon-180.png">'
        '<link rel="icon" href="icon-192.png">')
site = base.replace('/*@@STREAM@@*/false', 'true').replace('<!--@@HEAD@@-->', head)
open('site/index.html', 'w', encoding='utf-8').write(site)

ver = hashlib.sha1(site.encode()).hexdigest()[:10]
open('site/sw.js', 'w').write(f"""// offline shell for Madinati. Recitation audio (everyayah.com) is NOT intercepted.
const V='madinati-{ver}';
const SHELL=['./','index.html','manifest.webmanifest','icon-192.png'];
self.addEventListener('install',e=>{{e.waitUntil(caches.open(V).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))}});
self.addEventListener('fetch',e=>{{const u=new URL(e.request.url);if(e.request.method!=='GET')return;
 const cdn=/(^|\\.)(jsdelivr\\.net|googleapis\\.com|gstatic\\.com|cdnjs\\.cloudflare\\.com)$/.test(u.hostname);
 const same=u.origin===self.location.origin;if(!cdn&&!same)return;
 if(same&&(e.request.mode==='navigate'||u.pathname.endsWith('/')||u.pathname.endsWith('index.html'))){{
  e.respondWith(fetch(e.request).then(r=>{{const cp=r.clone();caches.open(V).then(c=>c.put('index.html',cp));return r}}).catch(()=>caches.match('index.html')));return}}
 e.respondWith(caches.match(e.request).then(hit=>hit||fetch(e.request).then(r=>{{if(r.ok||r.type==='opaque'){{const cp=r.clone();caches.open(V).then(c=>c.put(e.request,cp))}}return r}})))}});
""")

json.dump({
    "name": "مدينتي — احفظ القرآن وابنِ مدينتك",
    "short_name": "مدينتي",
    "lang": "ar", "dir": "rtl",
    "start_url": "./", "scope": "./",
    "display": "standalone", "orientation": "landscape",
    "background_color": "#8fd3f4", "theme_color": "#2fa35e",
    "icons": [
        {"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}
    ]
}, open('site/manifest.webmanifest', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def icon(n):
    S = 4 * n
    im = Image.new('RGB', (S, S), '#8fd3f4')
    d = ImageDraw.Draw(im)
    u = S / 100
    d.ellipse([-20*u, 62*u, 120*u, 140*u], fill='#62b845')          # hill
    d.ellipse([70*u, 12*u, 88*u, 30*u], fill='#ffe27a')              # sun
    # little house
    d.rectangle([20*u, 52*u, 46*u, 76*u], fill='#fff1d6')
    d.polygon([(16*u, 54*u), (33*u, 38*u), (50*u, 54*u)], fill='#e4573d')
    d.rectangle([30*u, 63*u, 37*u, 76*u], fill='#9a6236')
    # palace with dome
    d.rectangle([52*u, 44*u, 84*u, 76*u], fill='#fff5e6')
    d.pieslice([56*u, 24*u, 80*u, 48*u], 180, 360, fill='#f6b631')
    d.rectangle([66*u, 58*u, 71*u, 76*u], fill='#3d7dd8')
    # tree
    d.rectangle([9*u, 64*u, 12*u, 78*u], fill='#7a4a26')
    d.ellipse([2*u, 50*u, 19*u, 68*u], fill='#2f8a45')
    return im.resize((n, n), Image.LANCZOS)

for n in (180, 192, 512):
    icon(n).save(f'site/icon-{n}.png')
print('built index.html and site/ (sw', ver + ')')
