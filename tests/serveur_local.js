/* Service de scores en local, avec une base Redis imitée : node tests/serveur_local.js [port]
   Sert aux essais du classement sans toucher au vrai. Ajoute ?essai=vide pour tout effacer, ?essai=panne / ?essai=ok pour couper ou rendre la base. */
const http = require('http'), path = require('path');
const Z = new Map(), S = new Map(); let PANNE = false;
const tri = k => [...(Z.get(k) || new Map())].sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? 1 : -1));
const CMD = {
  ZADD(k, ...a) { const s = +a[a.length - 2], m = a[a.length - 1], h = Z.get(k) || new Map(); Z.set(k, h); const o = h.get(m); if (o != null && a.includes('GT') && o >= s) return 0; h.set(m, s); return o === s ? 0 : 1; },
  ZREVRANGE(k, a, b) { return tri(k).slice(+a, +b + 1).flatMap(([m, s]) => [m, String(s)]); }, ZCARD: k => (Z.get(k) || new Map()).size,
  ZREVRANK(k, m) { const i = tri(k).findIndex(x => x[0] === m); return i < 0 ? null : i; }, ZREM: (k, m) => +(Z.get(k) || new Map()).delete(m), ZREMRANGEBYRANK: () => 0, EXPIRE: () => 1,
  SET(k, v) { S.set(k, v); return 'OK'; }, GET: k => S.get(k) || null,
};
const corps = q => new Promise(f => { let s = ''; q.on('data', d => { s += d; }); q.on('end', () => f(s)); });
const base = http.createServer(async (q, r) => { const L = JSON.parse(await corps(q)); if (PANNE || q.headers.authorization !== 'Bearer essai') { r.statusCode = 500; return r.end(); } r.setHeader('Content-Type', 'application/json'); r.end(JSON.stringify(L.map(([c, ...a]) => ({ result: CMD[c](...a) })))); });
module.exports = (port, fini) => base.listen(0, () => {
  process.env.KV_REST_API_URL = 'http://127.0.0.1:' + base.address().port; process.env.KV_REST_API_TOKEN = 'essai'; process.env.CLE_GERANT = process.env.CLE_GERANT || 'gerant-essai';
  const f = require(path.join(__dirname, '..', 'serveur', 'api', 'scores.js'));
  const s = http.createServer(async (q, r) => {
    const u = new URL(q.url, 'http://x'), e = u.searchParams.get('essai'); if (e) { if (e === 'vide') { Z.clear(); S.clear(); } PANNE = e === 'panne'; r.setHeader('Access-Control-Allow-Origin', '*'); return r.end('ok'); }
    q.query = Object.fromEntries(u.searchParams); const c = await corps(q); q.body = /json/.test(q.headers['content-type'] || '') && c ? JSON.parse(c) : c;
    r.status = n => { r.statusCode = n; return r; }; r.json = o => { r.setHeader('Content-Type', 'application/json; charset=utf-8'); r.end(JSON.stringify(o)); return r; }; f(q, r);
  }).listen(port || 0, () => fini && fini(s.address().port, () => { s.close(); base.close(); }));
});
if (require.main === module) module.exports(+process.argv[2] || 8799, p => console.log('http://127.0.0.1:' + p + '/api/scores'));
