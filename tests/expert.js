/* Joueur expert : ajoute au joueur automatique ce qu'un humain aguerri fait en plus. Chaque levier s'active séparément. */
window.EXPERT = (() => {
  const D = window.__DB;
  const PRIO = ['elTours', 'elMerc', 'elCour', 'elMur', 'elSouffle', 'elHomme', 'elObus', 'elPiege', 'elRenf', 'elOr', 'elGros', 'elFeu', 'chasse', 'bandes', 'charge', 'surt', 'supra', 'conden', 'lunette', 'obus', 'charges', 'cadence', 'intend', 'elec', 'napalm', 'calme', 'nuit', 'perf', 'radio', 'fosse', 'rations', 'sacs', 'blind', 'ravit', 'macon'];
  const DANGER = { boss: 9, brute: 6, screamer: 5, spitter: 4, bloater: 3, armored: 3, runner: 2, walker: 1, crawler: 1 };
  let O = {};
  function carte() { const G = D.G; let g = 0; while (G.draft && g++ < 6) { const L = G.draft.slice(); if (O.cartes) L.sort((a, b) => PRIO.indexOf(a) - PRIO.indexOf(b)); else L.sort(() => Math.random() - 0.5); D.pickCard(L[0]); } }
  function commencer(diff, o) {
    O = o || {}; const P = D.PERKS; D.META.perks = {}; if (O.qg) Object.keys(P).forEach(k => { D.META.perks[k] = Math.min(O.qg, P[k].cost.length); });
    D.newGame(null, diff, O.carte ? { map: O.carte } : {}); if (O.menace) { D.G.menace = O.menace; } carte();
    if (O.force) { const b = D.G.mz.horde; D.G.mz = Object.assign({}, D.G.mz, { horde: b * O.force / 100 }); }
  }
  function cible() {
    const G = D.G, s = D.ws(G.equipped), C = D.mapOf(G.map).bc, bx = C[0] * 40 + 20, by = C[1] * 40 + 20; let b = null, bs = -1;
    for (const z of G.zombies) { if (z.dead) continue; const k = Math.hypot(z.x - bx, z.y - by); if (k > s.range) continue; const q = (DANGER[z.type] || 1) + 6 * z.d / z.path.total; if (q > bs) { bs = q; b = z; } }
    if (b) G.focus = b;
  }
  function vague(plan) {
    const G = D.G; JOUEUR.choisir(); D.startWave(); let t = 0;
    for (let i = 0; i < 60 * 600 && G.mode === 'wave'; i++) {
      D.update(1 / 60); t += 1 / 60; if (i % 15 === 0) JOUEUR.rescape();
      if (i % 20 === 0 && O.cible) cible();
      if (i % 30 === 0) {
        const max = D.bunkerMax(); JOUEUR.appeler();
        if (G.bonus.repair && G.bcd.repair <= 0 && G.hp < max * 0.7) D.useBonus('repair');
        if (G.bonus.superTir && G.bcd.superTir <= 0 && G.zombies.length > 18) D.useBonus('superTir');
        if (G.bonus.arty && G.bcd.arty <= 0 && G.zombies.length > 14) { const z = G.zombies.filter(q => !q.dead).sort((p, q) => (q.type === 'boss') - (p.type === 'boss') || (p.path.total - p.d) - (q.path.total - q.d))[0]; if (z) D.artyStrike(z.x, z.y); }
      }
      if (O.pendant && i % 60 === 0) JOUEUR.acheter(plan);
      if (O.tot && D.canEarly() && G.zombies.length < 12 && G.hp > D.bunkerMax() * 0.9) D.startWave();
    }
    const mort = G.mode === 'over'; if (!mort) carte();
    return { w: G.wave, lost: mort ? 100 : Math.max(0, G.waveDmg || 0) / D.bunkerMax() * 100, t, mort, m: G.money, p: G.power, a: D.advisedPower(G.wave), pr: G.pressure, dep: G.lastDepth };
  }
  return { commencer, vague };
})();
