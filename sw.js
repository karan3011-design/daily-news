// Network first, so a new edition shows as soon as it is online; falls back to the last copy offline.
// Only the page's own files and fonts are kept here. Account calls are never cached; account.js keeps the offline news in dn-data.
const C='dn-v6',KEEP=[C,'dn-data'];
self.addEventListener('install',e=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>!KEEP.includes(x)).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET'||new URL(e.request.url).hostname.endsWith('.supabase.co'))return;
  e.respondWith(fetch(e.request).then(r=>{if(r.ok||r.type==='opaque'){const c=r.clone();caches.open(C).then(x=>x.put(e.request,c))}return r})
    .catch(()=>caches.open(C).then(x=>x.match(e.request,{ignoreSearch:true})).then(r=>r||Response.error())));
});
