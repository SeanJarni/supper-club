"""Build the standalone Supper Club site from original/index.html (the claude.ai version).

Run from the repo root:  python tools/build.py
It writes index.html and bumps the cache version in sw.js so installed phones pick up the change.
"""
import hashlib, pathlib, re

root = pathlib.Path(__file__).resolve().parent.parent
s = (root / 'original' / 'index.html').read_text(encoding='utf-8')

def sub(old, new):
    global s
    if old not in s:
        raise SystemExit('build.py: expected text not found:\n' + old[:120])
    s = s.replace(old, new, 1)

# 1. Home-screen app setup: edge to edge, manifest, icons, status bar
sub('<meta name="viewport" content="width=device-width, initial-scale=1">',
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
    '<meta name="apple-mobile-web-app-capable" content="yes">\n'
    '<meta name="mobile-web-app-capable" content="yes">\n'
    '<meta name="apple-mobile-web-app-title" content="Supper Club">\n'
    '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n'
    '<meta name="theme-color" content="#93456D">\n'
    '<link rel="manifest" href="manifest.webmanifest">\n'
    '<link rel="icon" href="icons/icon-192.png">\n'
    '<link rel="apple-touch-icon" href="icons/icon-180.png">')
# keep the pink band clear of the clock and notch
sub('.band{background:var(--pink);color:#fff;padding:20px max(5vw,16px) 0}',
    '.band{background:var(--pink);color:#fff;padding:calc(20px + env(safe-area-inset-top)) max(5vw,16px) 0}')

# 2. Storage: no claude.ai account here, so start straight on the phone's own storage
sub("  let tries=0;while(!(window.claude&&window.claude.use)&&tries<30){await new Promise(r=>setTimeout(r,100));tries++}\n"
    "  const C=window.claude;\n"
    "  if(C&&C.use){try{[db,user]=await Promise.all([C.use('db'),C.use('user')])}catch(e){db=null}}\n"
    "  if(!db)return startLocal();",
    "  return startLocal();")

# 3. Offline: register the service worker
sub('</body>', "<script>if('serviceWorker' in navigator){const had=!!navigator.serviceWorker.controller;let done=false;navigator.serviceWorker.addEventListener('controllerchange',()=>{if(had&&!done){done=true;location.reload()}});addEventListener('load',()=>navigator.serviceWorker.register('sw.js').then(r=>{r.update();document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')r.update().catch(()=>{})})}).catch(()=>{}))}</script>\n</body>")

(root / 'index.html').write_text(s, encoding='utf-8')

# 4. Bump the service worker cache name from the content of every cached file
files = ['index.html', 'manifest.webmanifest', 'icons/icon-180.png', 'icons/icon-192.png', 'icons/icon-512.png']
h = hashlib.sha256()
for f in files:
    h.update((root / f).read_bytes())
sw = (root / 'sw.js').read_text(encoding='utf-8')
sw = re.sub(r"const VERSION='[^']*'", "const VERSION='" + h.hexdigest()[:12] + "'", sw)
(root / 'sw.js').write_text(sw, encoding='utf-8')
print('Built index.html, cache version', h.hexdigest()[:12])
