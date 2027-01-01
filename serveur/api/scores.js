/* Classement de Dernier Bastion : reçoit un score, rend les meilleurs et la place du joueur.
   Base : Redis (Upstash) relié au projet Vercel. Un ensemble trié par tableau ; membre « PSEUDO|appareil », note = vague puis zombies abattus.
   Rien d'autre n'est gardé : ni adresse, ni courriel. */
const { createHash, timingSafeEqual } = require('crypto');
const { MODES, tableau, propre, interdit, possible } = require('./_regles.js');
const E = process.env, cherche = re => { const k = Object.keys(E).find(x => re.test(x)); return k ? E[k] : ''; };
const base = () => [cherche(/(^|_)(KV_REST_API_URL|REDIS_REST_URL)$/), cherche(/(^|_)(KV_REST_API_TOKEN|REDIS_REST_TOKEN)$/)];
const PAS = 1e7, CLE = b => 'dernierbastion:' + b, note = (v, k) => v * PAS + Math.min(k, PAS - 1), lit = n => [Math.floor(n / PAS), n % PAS];
async function redis(L) {
  const [u, j] = base(); if (!u || !j) throw new Error('base absente');
  const r = await fetch(u.replace(/\/$/, '') + '/pipeline', { method: 'POST', headers: { Authorization: 'Bearer ' + j, 'Content-Type': 'application/json' }, body: JSON.stringify(L) });
  if (!r.ok) throw new Error('base ' + r.status); return (await r.json()).map(x => { if (x.error) throw new Error(x.error); return x.result; });
}
// freins gardés en mémoire : suffisants pour une petite affluence, et rien n'est écrit sur les joueurs
const VUS = new Map();
function trop(qui, n, s) { const t = Date.now(), L = (VUS.get(qui) || []).filter(x => t - x < s * 1e3); L.push(t); VUS.set(qui, L); if (VUS.size > 5000) VUS.clear(); return L.length > n; }
const paires = R => { const o = []; for (let i = 0; i < R.length; i += 2) o.push([R[i], +R[i + 1]]); return o; };
const ligne = (rang, [m, s], moi) => { const [v, k] = lit(s), i = m.lastIndexOf('|'); return [rang, m.slice(0, i), v, k, m === moi ? 1 : 0]; };
async function classement(b, moi, avant) {
  const c = CLE(b), R = await redis((avant || []).concat([['ZREVRANGE', c, 0, 9, 'WITHSCORES'], ['ZCARD', c]], moi ? [['ZREVRANK', c, moi]] : [])), D = R.slice((avant || []).length);
  const top = paires(D[0]).map((x, i) => ligne(i + 1, x, moi)), o = { b, n: D[1], top };
  if (moi && D[2] != null) { const r = D[2]; o.rang = r + 1; if (r > 9) { const a = Math.max(10, r - 1), P = await redis([['ZREVRANGE', c, a, r + 1, 'WITHSCORES']]); o.autour = paires(P[0]).map((x, i) => ligne(a + i + 1, x, moi)); } }
  return [o, R];
}
const egal = (a, b) => timingSafeEqual(createHash('sha256').update(String(a)).digest(), createHash('sha256').update(String(b)).digest());
const DURE = new Set();
module.exports = async (req, res) => {
  const dire = (c, o, cache) => { res.setHeader('Cache-Control', cache || 'no-store'); res.status(c).json(o); };
  res.setHeader('Access-Control-Allow-Origin', '*'); res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS'); res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
  if (req.method === 'OPTIONS') return res.status(204).end();
  const ip = String(req.headers['x-forwarded-for'] || '').split(',')[0].trim() || '?', qui = createHash('sha256').update('db' + ip).digest('hex').slice(0, 16);
  try {
    if (req.method === 'GET') {
      const q = req.query || {};
      if (q.sante) { const o = { base: base().every(Boolean), gerant: !!E.CLE_GERANT, ecrit: false }; if (o.base) { const k = CLE('sante'), t = String(Date.now()), R = await redis([['SET', k, t, 'EX', 60], ['GET', k]]); o.ecrit = R[1] === t; } return dire(200, o); }
      if (trop('g' + qui, 60, 60)) return dire(429, { err: 'trop' });
      const b = tableau(q.b); if (!b) return dire(400, { err: 'tableau' });
      const n = propre(q.n), moi = n && /^[a-z0-9]{8,16}$/.test(q.i || '') ? n + '|' + q.i : null;
      return dire(200, (await classement(b, moi))[0], moi ? '' : 'public, s-maxage=15, stale-while-revalidate=60');
    }
    if (req.method !== 'POST') return dire(405, { err: 'methode' });
    let d = req.body; if (typeof d === 'string' || Buffer.isBuffer(d)) { try { d = JSON.parse(String(d)); } catch (e) { d = null; } } if (!d || typeof d !== 'object') return dire(400, { err: 'illisible' });
    const b = tableau(d.b);
    // un joueur se retire : son numéro d'appareil suffit, lui seul le connaît
    if (d.act === 'retrait') {
      const n = propre(d.n); if (trop('r' + qui, 10, 60)) return dire(429, { err: 'trop' }); if (!n || !/^[a-z0-9]{8,16}$/.test(d.i || '')) return dire(400, { err: 'appareil' });
      const L = MODES.concat((Array.isArray(d.j) ? d.j : []).slice(0, 12).map(x => tableau(x)).filter(x => x && x[0] === 'j')); return dire(200, { retire: (await redis(L.map(x => ['ZREM', CLE(x), n + '|' + d.i]))).reduce((a, x) => a + x, 0) });
    }
    // gérant : voir les lignes complètes, en effacer une ; clé choisie par Renan dans Vercel
    if (d.act) {
      if (trop('c' + qui, 8, 600)) return dire(429, { err: 'trop' }); if (!E.CLE_GERANT || !egal(d.cle || '', E.CLE_GERANT)) return dire(403, { err: 'cle' }); VUS.delete('c' + qui); if (!b) return dire(400, { err: 'tableau' });
      if (d.act === 'liste') return dire(200, { b, lignes: paires((await redis([['ZREVRANGE', CLE(b), 0, 99, 'WITHSCORES']]))[0]).map(([m, s], i) => [i + 1, m, ...lit(s)]) });
      if (d.act === 'efface') return dire(200, { b, efface: (await redis([['ZREM', CLE(b), String(d.membre)]]))[0] });
      return dire(400, { err: 'acte' });
    }
    if (trop('p' + qui, 12, 60)) return dire(429, { err: 'trop' }); if (!b) return dire(400, { err: 'tableau' });
    const n = propre(d.n); if (!n || interdit(n)) return dire(400, { err: 'pseudo' }); if (!/^[a-z0-9]{8,16}$/.test(d.i || '')) return dire(400, { err: 'appareil' });
    if (!possible(d.v, d.k)) return dire(400, { err: 'score' });
    const c = CLE(b), moi = n + '|' + d.i, avant = [['ZADD', c, 'GT', 'CH', note(d.v, d.k), moi]];
    if (b[0] === 'j' && !DURE.has(b)) { avant.push(['EXPIRE', c, 60 * 86400]); DURE.add(b); } if (Math.random() < 0.02) avant.push(['ZREMRANGEBYRANK', c, 0, -5001]);
    const [o, R] = await classement(b, moi, avant); o.mieux = R[0] ? 1 : 0; return dire(200, o);
  } catch (e) { console.error(e && e.message); return dire(503, { err: 'base' }); }
};
