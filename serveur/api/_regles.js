/* Règles du classement : tableaux, pseudos, scores possibles. Aucune dépendance. */
const MODES = ['facile', 'normal', 'cauchemar'], JOUR = 864e5;
// tableau demandé : une difficulté de la partie libre, ou « j-2027-01-31 » pour un défi du jour (8 jours au plus : un score peut attendre le réseau)
function tableau(b, t) {
  if (MODES.includes(b)) return b; const m = /^j-(\d{4})-(\d{2})-(\d{2})$/.exec(b || ''); if (!m) return null;
  const d = Date.UTC(+m[1], m[2] - 1, +m[3]), a = (t || Date.now()) - d; return new Date(d).toISOString().slice(0, 10) === b.slice(2) && a > -JOUR && a < 9 * JOUR ? b : null;
}
// dix caractères : lettres, chiffres, espace et quelques signes ; en capitales, comme sur une borne
function propre(n) {
  const s = Array.from(String(n == null ? '' : n).normalize('NFC').toLocaleUpperCase('fr').replace(/[^\p{L}\p{N} ._!?'-]/gu, '').replace(/\s+/g, ' ').trim()).slice(0, 10).join('').trim();
  return /[\p{L}\p{N}]/u.test(s) ? s : '';
}
// liste codée, pour ne pas l'étaler dans le dépôt
const [REFUS, PERMIS] = JSON.parse(Buffer.from('W1siY29ubmFyZCIsICJjb25hcmQiLCAiY29ubmFzIiwgImNvbmFzIiwgInNhbG9wIiwgImVuY3VsIiwgImVucXVsIiwgImJhdGFyZCIsICJwdXRhaW4iLCAicGV0YXNzZSIsICJwb3VmaWFzIiwgIj1wdXRlIiwgIj1wdXRlcyIsICI9cHV0YSIsICJwdXRlZGV0IiwgImZpbHNkZXB1dCIsICI9ZmRwIiwgIj1udG0iLCAiPXRnIiwgIj1wZCIsICI9cGRzIiwgIj1wZWRlIiwgIj1wZWRlcyIsICJ0YXBldHRlIiwgIj10YXBldGUiLCAidGFudG91eiIsICJnb3VpbmUiLCAiPXRyYXZlbG8iLCAibmVncm8iLCAibmVncmUiLCAiIW5pZ2dlciIsICIhbmlnZ2EiLCAiYm91Z25vdWwiLCAieW91cGluIiwgImJpY290IiwgImNoaW5ldG9rIiwgImNoaW5ldG9jIiwgIj1iYW1ib3VsYSIsICJyYXRvbm4iLCAiY3JvdWlsbGUiLCAiaGl0bGVyIiwgImhlaWxoaXQiLCAic2llZ2hlaWwiLCAiPW5hemkiLCAiPW5hemlzIiwgIm5hemlzbWUiLCAiZ2VzdGFwbyIsICI9c3MiLCAiPWtrayIsICJkYWVzaCIsICJ0ZXJyb3JpcyIsICJebmlxdWUiLCAibmlxdWVyIiwgIm5pa2V0YSIsICJ0YW1lcmUiLCAidGFyYWNlIiwgIm1lcmRlIiwgIj1jYWNhIiwgIj1jaGllciIsICJmYWlyZWNoaWVyIiwgIj1jb24iLCAiPWNvbnMiLCAiPWNvbm5lIiwgIj1jb25uZXMiLCAiPWN1bCIsICI9Y3VscyIsICI9Yml0ZSIsICI9Yml0ZXMiLCAiPWNvdWlsbGUiLCAiPWNvdWlsbGVzIiwgImNvdWlsbG9uIiwgIj1jaGF0dGUiLCAiPXpvYiIsICI9eml6aSIsICI9cGVuaXMiLCAidmFnaW4iLCAiZm91dHJlIiwgIj1mb3V0cmUiLCAiYnJhbmxldSIsICJicmFubGV0IiwgInN1Y2V1IiwgInN1Y2VtbyIsICJzdWNldGEiLCAiPXN1Y2UiLCAiZW5mb2lyIiwgIj1ib3JkZWwiLCAiPXZpb2wiLCAidmlvbGV1ciIsICI9dmlvbGVyIiwgInBlZG9waGlsIiwgInBlZG9maWwiLCAiPXBlZG8iLCAiem9vcGhpbCIsICJpbmNlc3QiLCAiPXBvcm4iLCAicG9ybm8iLCAiPXNleCIsICI9c2V4ZSIsICI9eHh4IiwgInlvdXBvcm4iLCAiZnVjayIsICI9ZnVrIiwgIj1zaGl0IiwgImJ1bGxzaGl0IiwgImJpdGNoIiwgIj1jdW50IiwgIj1zbHV0IiwgIndob3JlIiwgImFzc2hvbGUiLCAiPWRpY2siLCAiPWNvY2siLCAiPXB1c3N5IiwgIj1yYXBlIiwgInJhcGlzdCIsICJmYWdnb3QiLCAiPWZhZyIsICI9Y3VtIiwgIm1vdGhlcmYiLCAidHVldG9pIl0sIFsiY29tcHV0ZXIiLCAiZGlzcHV0ZSIsICJwb3JuaWMiLCAicG9ybmljaGV0IiwgImRvbWluaXF1ZSIsICJ1bmlxdWUiLCAiY2xpbmlxdWUiLCAidGVjaG5pcXVlIiwgIm5pZ2VyaWEiLCAiZHJhcGVhdSIsICJ2aW9sZXR0ZSIsICJ2aW9sb24iLCAidmlvbGFpbmUiLCAiY29uc3RhbmNlIiwgImhlcmN1bGUiLCAiYXJiaXRyZSIsICJoYWJpdGUiLCAibWl0dGVycmFuZCIsICJjb2NrdGFpbCJdXQ==', 'base64').toString('utf8'));
const CHIFFRE = { 0: 'o', 1: 'i', 3: 'e', 4: 'a', 5: 's', 7: 't', 8: 'b', '!': 'i' }, serre = s => s.replace(/(.)\1+/g, '$1');
function interdit(n) {
  const a = String(n).normalize('NFD').replace(/\p{M}/gu, '').toLowerCase(), mots = a.split(/[^a-z0-9!]+/).filter(Boolean);
  const lettres = s => s.replace(/[013457 8!]/g, c => CHIFFRE[c] || '').replace(/[^a-z]/g, ''), tout = lettres(a), T = mots.map(lettres).concat(tout);
  if (PERMIS.some(p => tout === p)) return false;
  return REFUS.some(r => { const c = r[0], x = /[a-z]/.test(c) ? r : r.slice(1); return c === '=' ? T.some(m => m === x || (serre(x).length > 2 && serre(m) === serre(x))) : c === '^' ? tout.startsWith(x) : c === '!' ? tout.includes(x) : tout.includes(x) || serre(tout).includes(serre(x)); });
}
// zombies prévus jusqu'à la vague v comprise : le jeu en envoie le même nombre à tout le monde
const attendus = v => { let s = 0; for (let w = 1; w <= v; w++) { const e = 1 + (w - 1) * 1.6; s += Math.min(900, Math.round(12 + e * 5 + 0.35 * Math.pow(e, 1.7))); } return s; };
const possible = (v, k) => Number.isInteger(v) && Number.isInteger(k) && v >= 1 && v <= 400 && k >= 0.9 * attendus(v - 1) - 5 && k <= 1.1 * attendus(v) + 40;
module.exports = { MODES, tableau, propre, interdit, attendus, possible };
