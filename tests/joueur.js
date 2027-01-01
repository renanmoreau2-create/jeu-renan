/* Joueur automatique pour les tests et le calibrage.
   Il suit une liste d'objectifs dans l'ordre ; quand l'objectif en cours est trop cher, il regarde
   un peu plus loin pour un achat léger, sinon il économise. Il place ses tours là où elles couvrent
   le plus de route ouverte. Il ne vise pas, n'appelle pas de vague en avance et prend une carte au hasard. */
window.JOUEUR = (() => {
  const D = window.__DB, T = 40;
  const pos = (p, d) => { let s = p.segs[p.segs.length - 1]; for (const g of p.segs) if (d <= g.start + g.len) { s = g; break; } const t = Math.max(0, Math.min(s.len, d - s.start)); return [s.a.x + s.dx * t, s.a.y + s.dy * t]; };
  function couverture(x, y, R, m) {
    const w = D.G.wave + 2; let s = 0;
    for (const p of D.PATHS) { if (p.opens > w) continue; for (let d = 0; d < p.total - 20; d += 10) { const q = pos(p, d), k = Math.hypot(q[0] - x, q[1] - y); if (k <= R && k >= (m || 0)) s += 0.6 + 0.6 * d / p.total; } }
    return s;
  }
  const libre = (c, r) => !D.G.defs.some(d => d.c === c && d.r === r);
  function meilleurePlace(type) {
    const G = D.G, side = D.DEF[type].place === 'side', L = D.DEF[type].levels[Math.min(2, G.defTech[type] || 0)];
    let best = null, bs = -1;
    (side ? D.SLOTS : D.TRAP_SLOTS).forEach(([c, r]) => {
      if (!libre(c, r) || !D.canPlace(type, c, r)) return;
      const x = c * T + 20, y = r * T + 20; let s;
      if (side) s = couverture(x, y, L.range, L.min);
      else {
        const i = D.PATHS.findIndex(p => p.opens <= G.wave + 1 && p.cells.includes(c + ',' + r));
        if (i < 0) return;
        s = 1 + G.defs.filter(d => D.DEF[d.type].place === 'side' && Math.hypot(d.x - x, d.y - y) <= (D.DEF[d.type].levels[d.lv].range || 0)).length;
        // répartir les pièges entre les routes
        s /= 1 + G.defs.filter(d => D.DEF[d.type].place === 'path' && D.PATHS[i].cells.includes(d.c + ',' + d.r)).length * 0.5;
      }
      if (s > bs) { bs = s; best = [c, r]; }
    });
    return bs > 0 ? best : null;
  }
  const nb = (t, lv) => D.G.defs.filter(d => d.type === t && d.lv >= (lv || 0)).length;
  // une tour de plus seulement s'il reste quelqu'un pour la tenir (V6.1)
  const bras = () => !D.opsOn || !D.opsOn() || D.G.resc.length > D.G.defs.filter(d => D.DEF[d.type].place === 'side').length;
  let DMEM = { k: '', q: null };      // meilleure dalle libre, cherchée une fois par vague
  // un objectif : null s'il est atteint ou impossible, sinon { cout, faire }
  function objectif(o) {
    const G = D.G, [k, a, b, c] = o;
    if (k === 'n') { const n = D.NODE[a]; if (!n || !D.nodeAvailable(n)) return null; const u = D.UNLOCK_COST || { mgnest: 50, wire: 80, sniper: 250, mine: 150, ditch: 120, mortar: 600, flamer: 600 };
      const cost = n.kind === 'weapon' ? D.WEAPONS.find(w => w.id === n.ref).cost : n.kind === 'def' ? u[n.ref] : n.kind === 'tech' ? Math.round(D.DEF[n.ref].levels[n.lv].cost * 1.5) : n.kind === 'bonus' ? D.BONUS[n.ref].levels[0].cost : n.kind === 'bunker' ? D.BUNKER_LV[n.ref].cost : D.MODULES[n.ref].levels[0].cost;
      return { cout: cost, faire: () => D.buyNode(a) }; }
    if (k === 'b') { if (!G.unlocked[a] || nb(a) >= b || (D.DEF[a].place === 'side' && !bras())) return null; const p = meilleurePlace(a); if (!p) return null; return { cout: D.placeCost(a), faire: () => D.buildAt(a, p[0], p[1]) }; }
    if (k === 'u') { if (G.defTech[a] < b || nb(a, b) >= c) return null; const l = G.defs.filter(d => d.type === a && d.lv === b - 1).sort((x, y) => y.st.dmg - x.st.dmg)[0]; if (!l) return null; return { cout: D.DEF[a].levels[b].cost, faire: () => D.upgradeInst(l) }; }
    if (k === 'k') { const l = G.defs.filter(d => d.type === a && !d.kit).sort((x, y) => y.st.dmg - x.st.dmg)[0]; if (!l || G.defs.filter(d => d.type === a && d.kit).length >= b) return null; const K = D.GUN[a]; return { cout: K.kitCost, faire: () => { G.money -= K.kitCost; l.kit = 1; l.spent += K.kitCost; return true; } }; }
    if (k === 's') { const l = G.defs.filter(d => d.type === a && d.lv === 2); if (l.filter(d => d.spec).length >= b) return null; const d = l.filter(d => !d.spec).sort((x, y) => y.st.dmg - x.st.dmg)[0]; if (!d) return null; return { cout: D.SPEC[a].cost, faire: () => D.buySpec(d, c) }; }
    if (k === 'l') { if (G.light >= a) return null; const cost = [250, 700, 1600][G.light]; return { cout: cost, faire: () => { D.act('lightUp', {}); return true; } }; }
    if (k === 'w') { const id = G.equipped, w = D.WEAPONS.find(x => x.id === id), st = G.weapons[id]; if (st.up[a]) return null; return { cout: D.upCost(w, a), faire: () => { D.act('upW', { id, b: a }); return true; } }; }
    if (k === 'm') { const lv = G.mods[a]; if (lv < 1 || lv >= b) return null; return { cout: D.MODULES[a].levels[lv].cost, faire: () => { D.act('modUp', { id: a }); return true; } }; }
    if (k === 'D') { if (!D.dallesLibres || G.mission || G.bunkerLv < 2 || !bras() || G.dalles.length >= a || D.SLOTS.some(([c, r]) => libre(c, r))) return null;      // seulement quand tout est pris
      const cle = G.map + G.wave + '|' + G.dalles.length; if (DMEM.k !== cle) { let m = -1; DMEM = { k: cle, q: null }; D.dallesLibres().forEach(([c, r]) => { const s = couverture(c * T + 20, r * T + 20, 115); if (s > m) { m = s; DMEM.q = [c, r]; } }); } const q = DMEM.q; return q ? { cout: D.dalleCost(), faire: () => D.poserDalle(q[0], q[1]) } : null; }
    if (k === 'B') { const lv = G.bonus[a]; if (lv < 1 || lv >= b) return null; return { cout: D.BONUS[a].levels[lv].cost, faire: () => { D.act('upB', { id: a }); return true; } }; }
    return null;
  }
  const n = a => ['n', a], b = (a, q) => ['b', a, q], u = (a, l, q) => ['u', a, l, q];
  const PLANS = {
    equilibre: [n('mgnest'), b('mgnest', 2), n('wire'), b('wire', 1), n('glock'), n('mp5'), b('mgnest', 3), n('mine'), b('mine', 1), n('sniper'), b('sniper', 1), ['l', 1], n('muret'), b('mine', 2), n('mgnest2'), u('mgnest', 1, 2),
      ['w', 1], n('ditch'), b('ditch', 1), b('sniper', 2), ['w', 0], n('mortar'), b('mortar', 1), u('mgnest', 1, 3), n('hesco'), n('mWire'), ['l', 2], n('wire2'), u('wire', 1, 1), n('mine2'), u('mine', 1, 2), n('repair'), n('hk416'), n('sniper2'), u('sniper', 1, 2),
      n('mgnest3'), u('mgnest', 2, 2), b('mortar', 2), n('mClay'), n('superTir'), b('mine', 4), u('mine', 1, 4), n('ditch2'), u('ditch', 1, 1), n('casemate'), ['l', 3], n('mortar2'), u('mortar', 1, 2), n('flamer'), b('flamer', 1), n('arty'), u('mgnest', 2, 3), ['k', 'mgnest', 3], ['s', 'mgnest', 1, 'perfo'], n('mMg'), ['w', 1], ['w', 0],
      n('sniper3'), u('sniper', 2, 2), ['s', 'mgnest', 2, 'appui'], b('ditch', 3), u('ditch', 1, 3), n('minimi'), ['w', 1], ['w', 0], n('mine3'), u('mine', 2, 4), n('blinde'), n('mortar3'), u('mortar', 2, 2), ['s', 'sniper', 1, 'guet'], n('flamer2'), u('flamer', 1, 1), b('flamer', 2), b('sniper', 3), u('sniper', 1, 3), u('sniper', 2, 3), n('m32'), ['w', 1], ['w', 0], ['m', 'claymore', 2], ['m', 'mg', 2], ['s', 'mortar', 1, 'frag'], ['s', 'sniper', 2, 'tete'], ['s', 'mgnest', 3, 'perfo'],
      ['k', 'sniper', 3], ['k', 'flamer', 2], n('wire3'), b('wire', 3), u('wire', 1, 3), u('wire', 2, 3), n('ditch3'), u('ditch', 2, 3), n('mFlame'), n('mRock'), n('flamer3'), u('flamer', 1, 2), u('flamer', 2, 2), b('mortar', 3), u('mortar', 1, 3), u('mortar', 2, 3), ['s', 'mortar', 2, 'eclair'], ['s', 'flamer', 1, 'nappe'], ['s', 'flamer', 2, 'jet'], ['s', 'mortar', 3, 'frag'], ['s', 'sniper', 3, 'tete'], b('mine', 6), u('mine', 1, 6), u('mine', 2, 6), ['m', 'wire', 3], ['m', 'claymore', 3], ['m', 'mg', 3], ['B', 'repair', 3], ['B', 'arty', 3], ['B', 'superTir', 3],
      n('scar'), n('carlg'), ['w', 1], ['w', 0], ['w', 2], ['m', 'flame', 3], ['m', 'rockets', 3], n('hecate'), n('m2flame'), n('shmel'), ['w', 1], ['w', 0], ['w', 2]],
    genie: [n('mgnest'), b('mgnest', 2), n('wire'), b('wire', 1), n('mine'), b('mine', 2), n('ditch'), b('ditch', 1), n('glock'), n('mp5'), b('mgnest', 3), n('mine2'), u('mine', 1, 2), ['l', 1], n('muret'), b('mine', 4), u('mine', 1, 4), n('sniper'), b('sniper', 2), n('ditch2'), b('ditch', 2), u('ditch', 1, 2), n('mgnest2'), u('mgnest', 1, 3), n('mWire'), n('hesco'),
      ['w', 1], ['w', 0], n('flamer'), b('flamer', 1), ['l', 2], n('wire2'), b('wire', 2), u('wire', 1, 2), n('mine3'), u('mine', 2, 4), n('repair'), n('mClay'), b('flamer', 2), n('mortar'), b('mortar', 1), n('flamer2'), u('flamer', 1, 2), n('casemate'), ['l', 3], n('ditch3'), u('ditch', 2, 2), b('mine', 6), u('mine', 1, 6), u('mine', 2, 6), n('hk416'), n('sniper2'), u('sniper', 1, 2), n('mgnest3'), u('mgnest', 2, 3), ['s', 'mgnest', 1, 'perfo'], n('mFlame'),
      n('flamer3'), u('flamer', 2, 2), ['s', 'flamer', 1, 'nappe'], ['s', 'mgnest', 3, 'appui'], n('blinde'), ['m', 'claymore', 3], n('arty'), n('mortar2'), b('mortar', 2), u('mortar', 1, 2), n('minimi'), ['w', 1], ['w', 0], n('mortar3'), u('mortar', 2, 2), n('mMg'), n('mRock'), ['m', 'mg', 3], ['m', 'flame', 3], n('sniper3'), u('sniper', 2, 2), n('m32'), n('carlg'), ['w', 1], ['w', 0], ['m', 'rockets', 3], n('m2flame'), n('shmel'), ['w', 1], ['w', 0]],
  };
  // énergie (V6.0) : mêmes débuts, puis le courant à la place des lance-flammes, et des dalles pour tout loger
  { const E = PLANS.equilibre.filter(o => !/^flamer/.test(o[1])), i = E.findIndex(o => o[0] === 's' && o[1] === 'mgnest' && o[2] === 2), sans = E.slice(i);
    PLANS.energie = E.slice(0, i).concat([n('gene'), n('tesla'), b('tesla', 1), b('sniper', 3), n('batt'), b('mortar', 2), n('tesla2'), u('tesla', 1, 1), ['m', 'gene', 2], b('tesla', 2), u('tesla', 1, 2)], sans.slice(0, 6), [n('impul'), n('laser'), b('laser', 1), n('solar')], sans.slice(6, 12),
      [['D', 1], n('laser2'), u('laser', 1, 1), ['m', 'batt', 2], n('eol'), n('tesla3'), u('tesla', 2, 1), ['s', 'tesla', 1, 'tempete'], ['m', 'gene', 3]], sans.slice(12, 18), [['D', 2], n('plasma'), b('plasma', 1), ['m', 'eol', 2], n('plasma2'), u('plasma', 1, 1), ['m', 'solar', 2], ['D', 3], b('impul', 1), n('impul2'), u('impul', 1, 1)], sans.slice(18, 30),
      [n('reac'), n('laser3'), u('laser', 2, 1), ['s', 'laser', 1, 'chaud'], n('plasma3'), u('plasma', 2, 1), ['s', 'plasma', 1, 'nova'], ['D', 4], b('tesla', 2), u('tesla', 1, 2), u('tesla', 2, 2), ['s', 'tesla', 2, 'fige'], ['m', 'batt', 3], n('impul3'), u('impul', 2, 1), ['s', 'impul', 1, 'choc'], ['D', 5], b('plasma', 2), u('plasma', 1, 2), u('plasma', 2, 2), ['s', 'plasma', 2, 'fusion'], ['m', 'solar', 3], ['m', 'eol', 3], ['D', 6], b('laser', 2), u('laser', 1, 2), u('laser', 2, 2), ['s', 'laser', 2, 'prisme'], ['m', 'reac', 2]], sans.slice(30), [['m', 'reac', 3]]); }
  // équilibre et dalles : les mêmes tours, plus nombreuses quand toutes les places sont prises
  PLANS.dalles = PLANS.equilibre.concat([['D', 1], b('sniper', 4), ['D', 2], b('mortar', 4), u('sniper', 1, 4), u('sniper', 2, 4), u('mortar', 1, 4), u('mortar', 2, 4), ['D', 3], b('flamer', 3), u('flamer', 1, 3), u('flamer', 2, 3), ['D', 4], b('sniper', 5), u('sniper', 1, 5), u('sniper', 2, 5), ['D', 5], b('mortar', 5), u('mortar', 1, 5), u('mortar', 2, 5), ['D', 6], b('mgnest', 4), u('mgnest', 1, 4), u('mgnest', 2, 4), ['s', 'sniper', 5, 'perce'], ['s', 'mortar', 5, 'eclair'], ['s', 'flamer', 3, 'nappe']]);
  function acheter(plan) {
    const G = D.G, L = PLANS[plan] || PLANS.equilibre;
    for (let tour = 0; tour < 400; tour++) {
      let fait = false, vus = 0;
      for (const o of L) {
        const x = objectif(o); if (!x) continue;
        vus++;
        if (x.cout <= G.money && (vus === 1 || x.cout <= G.money * 0.3)) { const m = G.money; if (x.faire() !== false && G.money < m + 1) { fait = true; break; } }
        if (vus > 5) break;
      }
      if (!fait) break;
    }
    doctrines();
    // réparer avec le tiers de ce qui reste, ou tout si le bastion est bas
    const max = D.bunkerMax(), manque = max - G.hp;
    if (manque > max * 0.08) { const garde = G.hp < max * 0.55 ? 0 : G.money * 0.6, m = G.money; G.money = m - garde; D.act('repair', {}); G.money += garde; }
  }
  /* Rescapés : « attentif » prévoit les déplacements et réagit aussitôt ; « humain » juge à l'œil et met 0,8 s à réagir ; « distrait » ne touche à rien. */
  let guide = 'humain', pris = 0, risque = 0; const TRAV = { ok: [0, 0], ko: [0, 0] };
  // qui guider : le trajet sûr, ou celui qui ramène deux personnes (risque 1)
  function choisir() { const N = D.G.svNext; if (N && N.c.length > 1) { const i = N.c.findIndex(c => !!c.x2 === !!risque); N.k = i < 0 ? 0 : i; } }
  function rescape() {
    const G = D.G, s = G.sv; if (!s || guide === 'distrait') return; const hum = guide === 'humain';
    if (s.s === 'prise') { if (!pris) pris = G.time; if (!hum || G.time - pris > 0.8) D.svAgir(); return; } pris = 0; if (s.s !== 'abri' || (hum && s.cov - s.t < 1.2)) return;
    const a = s.st[s.i], b = s.i + 1 < s.st.length ? s.st[s.i + 1] : s.pts.length - 1, libre = !G.zombies.some(z => { if (z.dead) return false; for (let i = a; i <= b; i++) { const t = hum ? 0 : (s.L[i] - s.L[a]) / s.vit, v = z.stun > 0 || z.atBase ? 0 : z.speed * t, x = z.x + Math.cos(z.ang) * v, y = z.y + Math.sin(z.ang) * v; if (Math.hypot(x - s.pts[i][0], y - s.pts[i][1]) < z.r + 16) return true; } return false; });
    if (libre) D.svAgir();
  }
  /* Après l'arbre complet (V6.1) : doctrines le jour, renforts la nuit. Le joueur garde de quoi appeler une bombe. */
  let renforts = true, RES = 0.9;
  function doctrines() {
    const G = D.G; if (!D.apres || !D.apres() || G.mode !== 'build') return; const garde = renforts ? D.soldeNuit(G.wave + 1) * RES : 0, P = { dAppui: 1, dTir: 1.5, dFort: 1.25, dGenie: 1.6, dLog: 1.5, dCour: G.defs.some(d => D.DEF[d.type].en) ? 1.1 : 9 };
    for (let i = 0; i < 300; i++) { const L = Object.keys(D.DOCT).sort((a, b) => D.doctCost(a) * P[a] - D.doctCost(b) * P[b]); const id = L.find(k => D.doctCost(k) <= G.money - garde); if (!id || !D.buyDoct(id)) break; }
  }
  function appeler() {
    const G = D.G; if (!renforts || !D.apres || !D.apres()) return; const max = D.bunkerMax(), vifs = G.zombies.filter(z => !z.dead), pres = vifs.filter(z => z.path.total - z.d < 110).length, peut = id => !D.renfNon(id) && D.prixRenf(id) <= G.money;
    if (G.hp < max * 0.45 && peut('repare')) D.acheterRenf('repare');
    // il n'appelle qu'en danger : zombies nombreux près du bastion, ou bastion entamé
    const danger = pres > 12 || (G.hp < max * 0.6 && pres > 4); if (!danger) return;
    if (pres > 16 && peut('bombe')) { D.acheterRenf('bombe'); return; }
    if (peut('napalm')) D.acheterRenf('napalm'); else if (peut('helico')) D.acheterRenf('helico'); else if (peut('mercs')) D.acheterRenf('mercs'); else if (peut('fouet')) D.acheterRenf('fouet');
    if (G.bonus.arty && G.bcd.arty > 40 && peut('obus')) D.acheterRenf('obus');
  }
  // joue une vague entière ; rend le résumé
  function vague(opts) {
    const G = D.G; opts = opts || {};
    const hp0 = G.hp, w = G.wave + 1; choisir(); D.startWave();
    let t = 0; const lim = 60 * 600;
    for (let i = 0; i < lim && G.mode === 'wave'; i++) {
      D.update(1 / 60); t += 1 / 60;
      if (i % 15 === 0) rescape();
      if (i % 30 === 0) {
        const max = D.bunkerMax(); appeler();
        if (G.bonus.repair && G.bcd.repair <= 0 && G.hp < max * 0.6) D.useBonus('repair');
        if (G.bonus.superTir && G.bcd.superTir <= 0 && G.zombies.length > 25) D.useBonus('superTir');
        if (G.bonus.arty && G.bcd.arty <= 0 && G.zombies.length > 20) { const z = G.zombies.filter(q => !q.dead).sort((p, q) => (q.type === 'boss') - (p.type === 'boss') || (p.path.total - p.d) - (q.path.total - q.d))[0]; if (z) D.artyStrike(z.x, z.y); }
      }
    }
    if (G.draft) { const c = G.draft[Math.floor(Math.random() * G.draft.length)]; D.pickCard(c); while (D.G.draft) D.pickCard(D.G.draft[0]); }
    return { w, lost: G.mode === 'over' ? 100 : Math.round(Math.max(0, G.waveDmg || 0) / D.bunkerMax() * 100), t: Math.round(t), mort: G.mode === 'over', m: Math.round(G.money), miss: G.report ? G.report.miss : 0, hp: Math.round(G.hp / D.bunkerMax() * 100) };
  }
  return { choisir, risque: k => { risque = k; }, acheter, vague, PLANS, couverture, meilleurePlace, rescape, guider: k => { guide = k; }, doctrines, appeler, renforts: k => { renforts = k; }, reserve: k => { RES = k; } };
})();
