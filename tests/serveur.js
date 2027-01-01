/* Vérifie le service de scores avec une base imitée : node tests/serveur.js */
let bons = 0, rates = 0; const ok = (c, q) => { c ? bons++ : rates++; console.log((c ? '  ok   ' : '  RATE ') + q); };
require('./serveur_local.js')(0, async (port, fin) => {
  const U = `http://127.0.0.1:${port}/api/scores`, R = require('../serveur/api/_regles.js'); let n = 0;
  const post = async (o, ip) => { const r = await fetch(U, { method: 'POST', body: JSON.stringify(o), headers: { 'x-forwarded-for': ip || '10.0.0.' + (n++ % 250) } }); return [r.status, await r.json()]; }, get = async q => { const r = await fetch(U + '?' + q, { headers: { 'x-forwarded-for': '10.1.0.' + (n++ % 250) } }); return [r.status, await r.json(), r.headers]; };
  const jour = 'j-' + new Date().toISOString().slice(0, 10), s = v => R.attendus(v) - 7, moi = 'appareil01';
  let r = await get('sante=1'); ok(r[1].base && r[1].ecrit && r[1].gerant, 'base reliée, écriture relue');
  r = await get('b=normal'); ok(r[0] === 200 && r[1].n === 0 && r[1].top.length === 0 && /s-maxage/.test(r[2].get('cache-control')) && r[2].get('access-control-allow-origin') === '*', 'tableau vide, lisible depuis le jeu');
  r = await post({ b: 'normal', n: 'renan', i: moi, v: 23, k: s(23) }); ok(r[0] === 200 && r[1].rang === 1 && r[1].n === 1 && r[1].mieux === 1 && JSON.stringify(r[1].top[0]) === JSON.stringify([1, 'RENAN', 23, s(23), 1]), 'premier score ' + JSON.stringify(r[1].top));
  r = await post({ b: 'normal', n: 'Renan', i: moi, v: 12, k: s(12) }); ok(r[1].mieux === 0 && r[1].top[0][2] === 23 && r[1].n === 1, 'un score plus bas ne remplace pas le meilleur');
  r = await post({ b: 'normal', n: 'Renan', i: moi, v: 23, k: s(23) + 5 }); ok(r[1].mieux === 1 && r[1].top[0][3] === s(23) + 5, 'à vague égale, les zombies abattus départagent');
  for (let i = 0; i < 30; i++) await post({ b: 'normal', n: 'J' + i, i: 'autre' + String(i).padStart(5, '0'), v: 24 + i, k: s(24 + i) });
  r = await get(`b=normal&n=renan&i=${moi}`); ok(r[1].rang === 31 && r[1].n === 31 && r[1].top.length === 10 && r[1].autour.length === 2 && r[1].autour[1][0] === 31 && r[1].autour[1][4] === 1 && r[1].autour[0][0] === 30, 'hors du top 10 : sa place et son voisin ' + JSON.stringify(r[1].autour));
  await post({ b: 'normal', n: 'renan', i: moi, v: 40, k: s(40) }); r = await get(`b=normal&n=renan&i=${moi}`); ok(r[1].autour.length === 3 && r[1].autour[1][4] === 1, 'un voisin au-dessus, un au-dessous ' + JSON.stringify(r[1].autour.map(x => x[0])));
  r = await get(`b=normal&n=renan&i=appareil02`); ok(r[1].rang === undefined && !r[1].top.some(x => x[4]), "le même pseudo sur un autre appareil n'est pas le même joueur"); ok(!JSON.stringify(r[1]).includes('autre0'), "aucun numéro d'appareil dans la réponse");
  for (const [o, e, q] of [[{ v: 99, k: 12 }, 'score', 'vague 99 avec 12 zombies'], [{ v: 5, k: 90000 }, 'score', 'trop de zombies'], [{ v: 23.5 }, 'score', 'vague non entière'], [{ v: 1e9, k: 1e12 }, 'score', 'vague absurde'], [{ n: 'C0nnard' }, 'pseudo', 'insulte déguisée'], [{ n: '<<<' }, 'pseudo', 'pseudo vide'], [{ b: 'mission' }, 'tableau', 'tableau inconnu'], [{ b: 'j-2020-01-01' }, 'tableau', 'défi trop ancien'], [{ i: 'x' }, 'appareil', 'appareil absent']]) { r = await post({ b: 'normal', n: 'Zoé', i: 'appareil03', v: 23, k: s(23), ...o }); ok(r[0] === 400 && r[1].err === e, 'refusé : ' + q); }
  r = await fetch(U, { method: 'POST', body: 'n importe quoi' }); ok(r.status === 400, 'corps illisible refusé');
  r = await post({ b: jour, n: 'Zoé', i: 'appareil03', v: 9, k: s(9) }); ok(r[0] === 200 && r[1].n === 1 && r[1].b === jour, 'défi du jour : tableau à part');
  let c = 0; for (let i = 0; i < 16; i++) if ((await post({ b: 'facile', n: 'Vite', i: 'appareil04', v: 3, k: s(3) }, '9.9.9.9'))[0] === 429) c++; ok(c === 4, 'au-delà de douze envois par minute, le service refuse ' + c);
  r = await post({ act: 'liste', b: 'normal', cle: 'mauvaise' }); ok(r[0] === 403, 'mauvaise clé de gérant refusée'); r = await post({ act: 'liste', b: 'normal', cle: 'gerant-essai' }); const m = r[1].lignes[0][1]; ok(r[1].lignes.length === 31 && m.includes('|'), 'gérant : lignes complètes');
  r = await post({ act: 'efface', b: 'normal', membre: m, cle: 'gerant-essai' }); const q = await get('b=normal'); ok(r[1].efface === 1 && q[1].n === 30, 'gérant : une ligne effacée');
  await fetch(U + '?essai=panne'); r = await get('b=normal'); ok(r[0] === 503 && r[1].err === 'base', 'base en panne : réponse propre'); await fetch(U + '?essai=ok');
  console.log(`\n${bons}/${bons + rates} vérifications réussies`); fin(); process.exit(rates ? 1 : 0);
});
