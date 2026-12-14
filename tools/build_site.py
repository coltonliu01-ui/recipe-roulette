"""Build the standalone Recipe Roulette website from the artifact source.
Usage: python3 build_site.py SRC_DIR OUT_DIR
SRC_DIR holds the artifact's index.html, data.js, land.json (the one source of truth).
OUT_DIR gets the website: same files plus a web app manifest, icons and an offline service worker.
"""
import sys, os, shutil, hashlib
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
for f in ('data.js', 'land.json'):
    shutil.copy(os.path.join(src, f), os.path.join(out, f))
h = open(os.path.join(src, 'index.html'), encoding='utf-8').read()
ver = hashlib.sha1((h + open(os.path.join(src, 'data.js'), encoding='utf-8').read()).encode()).hexdigest()[:10]
head = ('<meta name="theme-color" content="#c73d22">\n'
        '<meta name="description" content="Recipe Roulette picks a recipe from around the world for you to cook.">\n'
        '<link rel="manifest" href="manifest.webmanifest">\n'
        '<link rel="icon" href="icon.svg" type="image/svg+xml">\n'
        '<link rel="apple-touch-icon" href="icon-180.png">\n'
        '<meta name="apple-mobile-web-app-capable" content="yes">\n'
        '<meta name="mobile-web-app-capable" content="yes">\n'
        '<meta name="apple-mobile-web-app-title" content="Recipes">\n')
assert h.count('<title>Recipe Roulette</title>') == 1
h = h.replace('<title>Recipe Roulette</title>', '<title>Recipe Roulette</title>\n' + head, 1)
# Downloads: outside Claude, save the print card as a normal browser download.
old = "if(!DL){msg.textContent='Downloads aren’t available here. Use Copy text instead.';return}"
new = ("if(!DL){try{const u=URL.createObjectURL(new Blob([html],{type:'text/html'}));const a=document.createElement('a');a.href=u;a.download=name;"
       "document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),4000);msg.textContent='Saved '+name+'. Open it and print.'}"
       "catch(e){msg.textContent='The download didn’t go through. Use Copy text instead.'}return}")
assert h.count(old) == 1
h = h.replace(old, new, 1)
sw_reg = ("<script>if('serviceWorker' in navigator&&location.protocol==='https:')"
          "addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}))</script>\n</body>")
i = h.rindex('</body>')
h = h[:i] + sw_reg + h[i+len('</body>'):]
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(h)
open(os.path.join(out, 'sw.js'), 'w').write(f"""const C='rr-{ver}';
const CORE=['./','index.html','data.js','land.json','manifest.webmanifest','icon.svg','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{{e.waitUntil(caches.open(C).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))}});
self.addEventListener('fetch',e=>{{const r=e.request;if(r.method!=='GET')return;
 const u=new URL(r.url);const own=u.origin===location.origin;
 if(own){{e.respondWith(fetch(r).then(res=>{{const cp=res.clone();caches.open(C).then(c=>c.put(r,cp));return res}}).catch(()=>caches.match(r,{{ignoreSearch:true}}).then(m=>m||caches.match('index.html'))))}}
 else if(/fonts\\.(googleapis|gstatic)\\.com|cdnjs\\.cloudflare\\.com/.test(u.host)){{e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{{const cp=res.clone();caches.open(C).then(c=>c.put(r,cp));return res}})))}}
}});
""")
open(os.path.join(out, 'manifest.webmanifest'), 'w').write("""{
 "name": "Recipe Roulette",
 "short_name": "Recipes",
 "description": "Picks a recipe from around the world for you to cook.",
 "start_url": "./",
 "scope": "./",
 "display": "standalone",
 "background_color": "#fffaf4",
 "theme_color": "#c73d22",
 "icons": [
  {"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
  {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
  {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
  {"src": "icon.svg", "sizes": "any", "type": "image/svg+xml"}
 ]
}
""")
here = os.path.dirname(os.path.abspath(__file__))
for f in ('icon.svg', 'icon-180.png', 'icon-192.png', 'icon-512.png'):
    shutil.copy(os.path.join(here, 'icons', f), os.path.join(out, f))
open(os.path.join(out, '.nojekyll'), 'w').close()
print('built', out, 'version', ver)
