// Private host for Daily News (used on Railway; GitHub Pages ignores this file).
// One password, set as the APP_PASSWORD variable on the host. Never put it in this repo.
// After signing in once, a cookie keeps the phone signed in for a year.
const http = require('http');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const PASSWORD = process.env.APP_PASSWORD || '';
const PORT = process.env.PORT || 8080;
const ROOT = __dirname;
const COOKIE = 'dn_auth';
const YEAR = 365 * 24 * 3600;

if (!PASSWORD) console.warn('APP_PASSWORD is not set: every sign-in will be refused.');

// The cookie holds a keyed hash of the password, so changing the password signs every device out.
const token = () => crypto.createHmac('sha256', 'daily-news:' + PASSWORD).update('ok').digest('hex');
const same = (a, b) => { const x = Buffer.from(String(a)), y = Buffer.from(String(b)); return x.length === y.length && crypto.timingSafeEqual(x, y); };

// Only these are served; everything else in the repo (runbook, tools, this file) stays hidden.
const PUBLIC = new Set(['/manifest.json', '/icon.svg', '/icon-180.png', '/icon-192.png', '/icon-512.png']);
const PRIVATE_FILES = new Set(['/index.html', '/sw.js']);
const allowed = p => PUBLIC.has(p) || PRIVATE_FILES.has(p) || /^\/data\/(today|archive\/\d{4}-\d{2}-\d{2})\.json$/.test(p);

const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.svg': 'image/svg+xml' };

const fails = new Map(); // ip -> {n, until}: slow down password guessing
const ipOf = req => (req.headers['x-forwarded-for'] || req.socket.remoteAddress || '').split(',')[0].trim();

function cookies(req) {
  const out = {};
  (req.headers.cookie || '').split(';').forEach(c => { const i = c.indexOf('='); if (i > 0) out[c.slice(0, i).trim()] = decodeURIComponent(c.slice(i + 1).trim()); });
  return out;
}
const signedIn = req => PASSWORD && same(cookies(req)[COOKIE] || '', token());

function loginPage(res, msg, code = 200) {
  res.writeHead(code, { 'Content-Type': TYPES['.html'], 'Cache-Control': 'no-store' });
  res.end(`<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#17181b"><meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="News"><link rel="apple-touch-icon" href="/icon-180.png">
<link rel="manifest" href="/manifest.json"><title>Daily News</title>
<style>
:root{color-scheme:dark}*{box-sizing:border-box}
body{margin:0;min-height:100dvh;display:grid;place-items:center;background:#17181b;color:#eef0f3;font:400 17px/1.5 system-ui,-apple-system,sans-serif;padding:24px}
form{width:100%;max-width:340px}
h1{font:800 34px/1 "Arial Narrow",system-ui,sans-serif;letter-spacing:-.02em;margin:0 0 6px;text-transform:uppercase}
p{margin:0 0 22px;color:#9aa0aa}
input{width:100%;font:inherit;font-size:18px;padding:14px 16px;border-radius:12px;border:1px solid #30333a;background:#202226;color:inherit;outline:none}
input:focus{border-color:#aed244}
button{margin-top:12px;width:100%;font:600 17px system-ui,sans-serif;padding:14px;border:0;border-radius:12px;background:#aed244;color:#111}
.err{color:#ff8a65;margin:12px 0 0;min-height:1.5em}
</style></head><body>
<form method="post" action="/login" autocomplete="on">
<h1>Daily News</h1><p>Private edition. Enter your password.</p>
<input type="text" name="username" value="karan" autocomplete="username" hidden>
<input type="password" name="password" autocomplete="current-password" placeholder="Password" autofocus required>
<button type="submit">Open</button><div class="err">${msg || ''}</div>
</form></body></html>`);
}

function serveFile(res, p) {
  const file = path.join(ROOT, p);
  fs.readFile(file, (err, buf) => {
    if (err) { res.writeHead(404, { 'Content-Type': 'text/plain' }); return res.end('Not found'); }
    const ext = path.extname(file);
    const cache = ext === '.png' || ext === '.svg' ? 'public, max-age=86400' : 'no-cache';
    res.writeHead(200, { 'Content-Type': TYPES[ext] || 'application/octet-stream', 'Cache-Control': cache, 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer', 'X-Robots-Tag': 'noindex, nofollow' });
    res.end(buf);
  });
}

http.createServer((req, res) => {
  const url = new URL(req.url, 'http://x');
  let p = decodeURIComponent(url.pathname);
  if (p === '/') p = '/index.html';

  if (p === '/robots.txt') { res.writeHead(200, { 'Content-Type': 'text/plain' }); return res.end('User-agent: *\nDisallow: /\n'); }
  if (p === '/healthz') { res.writeHead(200); return res.end('ok'); }

  if (p === '/login' && req.method === 'POST') {
    const ip = ipOf(req), f = fails.get(ip);
    if (f && f.until > Date.now()) return loginPage(res, 'Too many tries. Wait a minute.', 429);
    let body = '';
    req.on('data', c => { body += c; if (body.length > 4096) req.destroy(); });
    req.on('end', () => {
      const given = new URLSearchParams(body).get('password') || '';
      if (PASSWORD && same(given, PASSWORD)) {
        fails.delete(ip);
        res.writeHead(303, { Location: '/', 'Set-Cookie': `${COOKIE}=${token()}; Max-Age=${YEAR}; Path=/; HttpOnly; Secure; SameSite=Lax` });
        return res.end();
      }
      const n = (f ? f.n : 0) + 1;
      fails.set(ip, { n, until: n >= 5 ? Date.now() + 60000 : 0 });
      loginPage(res, 'That password is not right.', 401);
    });
    return;
  }
  if (p === '/logout') { res.writeHead(303, { Location: '/', 'Set-Cookie': `${COOKIE}=; Max-Age=0; Path=/` }); return res.end(); }

  if (!allowed(p)) { res.writeHead(404, { 'Content-Type': 'text/plain' }); return res.end('Not found'); }
  if (PUBLIC.has(p)) return serveFile(res, p);
  if (!signedIn(req)) {
    if (p.endsWith('.json')) { res.writeHead(401, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }); return res.end('{"error":"sign in"}'); }
    return loginPage(res);
  }
  serveFile(res, p);
}).listen(PORT, () => console.log('Daily News on port ' + PORT));
