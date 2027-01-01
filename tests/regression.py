"""Tests de non-régression : parcours réels à la souris et au doigt, sauvegardes, menus, vagues.
   python3 tests/regression.py [nom ...]   (sans nom : tous)"""
import asyncio, json, subprocess, sys, time, urllib.request
from commun import *

BILAN = []
def ok(cond, quoi):
    BILAN.append((bool(cond), quoi)); print(('  ok   ' if cond else '  RATE ') + quoi, flush=True)

J = lambda page, js, *a: page.evaluate(js, *a)
async def bot(page): await page.add_script_tag(path=os.path.join(RACINE, 'tests', 'joueur.js'))
BRAS = "(n) => { const D = __DB, G = D.G; for (let i = 0; i < n; i++) G.resc.push({ j: 'volh', n: 'Bras' + i, w: 0, p: null }); D.equipages(); D.renderAll(); return D.sansOps().length; }"
async def case(page, c, r):
    """Position à l'écran du centre d'une case de la carte."""
    return await J(page, "([c, r]) => { const v = __DB.view(), b = document.getElementById('cv').getBoundingClientRect(); return [b.left + v.bx + (c * 40 + 20) * v.sc, b.top + v.by + ((r * 40 + 20) * 0.8 + 50) * v.sc]; }", [c, r])
async def sans_erreur(err, quoi): ok(not err, quoi + ' sans erreur' + (' : ' + str(err[:2]) if err else ''))

async def t_premiere_partie():
    """De l'accueil à la fin de la première vague, uniquement avec des appuis."""
    async with page_jeu(tactile=True) as (page, err):
        await page.tap('#overlay [data-act=new]'); await page.tap('#overlay [data-act=pickD][data-d=normal]'); await page.tap('#overlay [data-act=newDiff]'); await page.wait_for_timeout(300)
        ok(await J(page, "() => __DB.G.mode === 'build' && __DB.G.wave === 0"), 'partie libre lancée')
        await page.tap('.tab[data-tab=arbre]'); await page.wait_for_timeout(300)
        await page.tap('.gnode[data-id=mgnest]'); await page.wait_for_timeout(200)
        await page.tap('#treeSheet [data-act=node]'); await page.wait_for_timeout(200)
        ok(await J(page, "() => !!__DB.G.unlocked.mgnest"), 'nid débloqué dans l\'arbre')
        await page.tap('#treeX'); await page.wait_for_timeout(200)
        x, y = await case(page, 4, 2); await page.touchscreen.tap(x, y); await page.wait_for_timeout(200)
        await page.tap('#slotMenu [data-type=mgnest]'); await page.wait_for_timeout(100); await page.tap('#slotMenu [data-type=mgnest]'); await page.wait_for_timeout(200)
        ok(await J(page, "() => __DB.G.defs.length === 1 && __DB.G.defs[0].c === 4 && __DB.G.defs[0].r === 2"), 'nid posé en deux appuis')
        argent = await J(page, "() => __DB.G.money")
        await page.touchscreen.tap(x, y); await page.wait_for_timeout(200)
        ok('Annuler' in await J(page, "() => document.querySelector('#slotMenu [data-act=dSell]').innerText"), 'pose récente : bouton Annuler')
        await page.tap('#slotMenu [data-act=dSell]'); await page.tap('#slotMenu [data-act=dSell]'); await page.wait_for_timeout(150)
        ok(await J(page, "() => __DB.G.money") == argent + 200, 'remboursement intégral avant la vague')
        await J(page, "() => { __DB.buildAt('mgnest', 4, 2); __DB.renderAll(); }")
        await page.tap('#btnWave'); await page.wait_for_timeout(400)
        ok(await J(page, "() => __DB.G.mode === 'wave'"), 'vague lancée')
        await J(page, "() => { const d = __DB.G.defs[0]; window.__v = __DB.sellValue(d); }")
        ok(await J(page, "() => window.__v === 120"), 'revente à 60 % une fois la vague lancée')
        await page.tap('#btnPause'); await page.wait_for_timeout(250)
        ok(await J(page, "() => __DB.G.paused && !document.getElementById('pauseBar').classList.contains('hide') && document.getElementById('overlay').classList.contains('hide')"), 'pause active, carte visible')
        n0 = await J(page, "() => __DB.G.defs.length"); await J(page, "() => { __DB.G.money = 900; }")
        x, y = await case(page, 6, 3); await page.touchscreen.tap(x, y); await page.wait_for_timeout(200)
        await page.tap('#slotMenu [data-type=mgnest]'); await page.wait_for_timeout(100); await page.tap('#slotMenu [data-type=mgnest]'); await page.wait_for_timeout(200)
        ok(await J(page, "() => __DB.G.defs.length") == n0 + 1, 'construire pendant la pause')
        await page.tap('#pauseBar [data-act=resume]'); await page.wait_for_timeout(200)
        ok(await J(page, "() => !__DB.G.paused"), 'reprise')
        await J(page, "() => { for (let i = 0; i < 60 * 200 && __DB.G.mode === 'wave'; i++) __DB.update(1 / 60); }"); await page.wait_for_timeout(300)
        ok(await J(page, "() => __DB.G.mode === 'build' && __DB.G.wave === 1"), 'vague 1 repoussée')
        await sans_erreur(err, 'première partie')

async def t_sauvegardes():
    """Trois sauvegardes séparées, reprise après rechargement, anciennes sauvegardes rangées."""
    async with page_jeu() as (page, err):
        await bot(page)
        await J(page, "() => { __DB.newGame(null, 'cauchemar'); JOUEUR.acheter('equilibre'); JOUEUR.vague(); }")
        libre = await J(page, "() => __DB.G.money")
        await J(page, "() => { __DB.newGame(null, 'normal', { mission: { id: 'm1', ch: null } }); JOUEUR.acheter('equilibre'); JOUEUR.vague(); JOUEUR.vague(); }")
        await J(page, "() => { __DB.newGame(null, 'normal', { daily: __DB.todayKey() }); JOUEUR.acheter('equilibre'); JOUEUR.vague(); }")
        s = await J(page, "() => __DB.allSaves().map(x => [x.k, x.s.wave])")
        ok(sorted(x[0] for x in s) == ['defi', 'libre', 'mission'], f'trois parties gardées {s}')
        await page.reload(); await page.wait_for_timeout(400)
        n = await J(page, "() => document.querySelectorAll('#overlay [data-act=continue]').length")
        ok(n >= 1, f'accueil : {n} bouton(s) Reprendre')
        await J(page, "() => __DB.act('continue', { slot: 'libre' })"); await page.wait_for_timeout(200)
        ok(await J(page, "() => __DB.G.diff === 'cauchemar' && __DB.G.wave === 1 && __DB.G.mode === 'build'") and abs(await J(page, "() => __DB.G.money") - libre) < 1, 'partie libre reprise telle quelle')
        # quitter en pleine vague : reprise à l'aube
        await J(page, "() => { __DB.startWave(); for (let i = 0; i < 300; i++) __DB.update(1 / 60); }")
        await page.click('#btnPause'); await page.click('#pauseBar [data-act=menu]'); await page.click('#overlay [data-act=quit]'); await page.wait_for_timeout(300)
        ok(await J(page, "() => __DB.G.mode === 'title'"), 'retour à l\'accueil depuis une vague')
        await J(page, "() => __DB.act('continue', { slot: 'libre' })")
        ok(await J(page, "() => __DB.G.wave === 1 && __DB.G.mode === 'build'"), 'la vague quittée est à rejouer')
        # défaite : seule la partie concernée disparaît
        await J(page, "() => { __DB.act('continue', { slot: 'mission' }); __DB.startWave(); __DB.G.hp = 1; __DB.G.zombies = []; for (let i = 0; i < 60 * 300 && __DB.G.mode === 'wave'; i++) { __DB.G.defs.length = 0; __DB.G.hp = Math.min(__DB.G.hp, 1); __DB.G.weapons.glock.up = [0,0,0]; __DB.update(1/60); } }")
        s = await J(page, "() => [__DB.G.mode, __DB.allSaves().map(x => x.k).sort()]")
        ok(s[0] != 'over' or s[1] == ['defi', 'libre'], f'après une défaite en mission : {s}')
        # ancienne sauvegarde de mission rangée à sa place
        await J(page, "() => { const s = JSON.parse(localStorage.getItem('dernierBastion.save.v4')); s.mission = { id: 'm1', ch: null }; localStorage.clear(); localStorage.setItem('dernierBastion.save.v4', JSON.stringify(s)); }")
        await page.reload(); await page.wait_for_timeout(300)
        ok(await J(page, "() => { const a = __DB.allSaves(); return a.length === 1 && a[0].k === 'mission'; }"), 'ancienne sauvegarde de mission déplacée')
        await sans_erreur(err, 'sauvegardes')

async def t_reglages():
    async with page_jeu() as (page, err):
        await J(page, "() => { __DB.newGame(null, 'normal'); }")
        await page.click('#btnSpeed'); await page.click('#btnPause'); await page.click('#overlay [data-act=reglages]')
        await J(page, "() => { const i = document.querySelector('input[data-set=sfx]'); i.value = 35; i.dispatchEvent(new Event('input', { bubbles: true })); }")
        await page.click('#overlay [data-act=fx]'); await page.wait_for_timeout(100)
        await page.reload(); await page.wait_for_timeout(300)
        s = await J(page, "() => { __DB.newGame(null, 'normal'); return [__DB.SET.sfx, __DB.SET.vitesse, __DB.G.speed, __DB.SET.effets, __DB.GFX.fog]; }")
        ok(s == [35, 2, 2, 0, 0], f'réglages gardés après rechargement {s}')
        await sans_erreur(err, 'réglages')

async def t_vagues():
    """Dix vagues automatiques : cartes, primes, appel anticipé, dernière vague."""
    async with page_jeu() as (page, err):
        await bot(page)
        await J(page, "() => { __DB.newGame(null, 'facile'); }")
        for _ in range(10):
            await J(page, "() => { JOUEUR.acheter('equilibre'); JOUEUR.vague(); }")
        ok(await J(page, "() => __DB.G.wave === 10 && __DB.G.mode === 'build'"), 'dix vagues en Facile')
        await J(page, "() => { __DB.startWave(); for (let i = 0; i < 60 * 300 && __DB.G.queue.length; i++) __DB.update(1 / 60); }")
        if await J(page, "() => __DB.canEarly()"):
            m = await J(page, "() => { const m = __DB.G.money; __DB.startWave(); return [m, __DB.G.money, __DB.G.wave]; }")
            ok(m[1] > m[0] and m[2] == 12, 'appel anticipé avec prime')
        r = await J(page, "() => { const G = __DB.G; G.wave = 25; G.won = false; G.mode = 'wave'; G.queue = []; const a = __DB.canEarly(); G.won = true; const b = __DB.canEarly(); return [a, b]; }")
        ok(r == [False, True], 'pas d\'appel anticipé à la dernière vague avant la victoire')
        await sans_erreur(err, 'vagues')

async def t_nuits():
    """Météo, hordes, foudre, hurlement de l'Abomination, programme gardé dans la sauvegarde, médaillon."""
    async with page_jeu() as (page, err):
        await bot(page)
        await J(page, "() => { __DB.newGame(null, 'normal'); for (let i = 0; i < 4; i++) { JOUEUR.acheter('equilibre'); JOUEUR.vague(); __DB.G.hp = 2000; } JOUEUR.acheter('equilibre'); __DB.G.draft = null; document.getElementById('overlay').classList.add('hide'); }")
        p0 = await J(page, "() => { const L = []; for (let w = 1; w <= 32; w++) L.push(__DB.nightName(__DB.nightOf(w))); return L; }")
        ok(all(p0[w - 1] for w in [5, 8, 10, 11, 25]) and not p0[0] and not p0[5], 'nuits particulières aux vagues prévues')
        ok('orage' in p0[24].lower(), 'orage à la vague 25')
        await page.reload(); await page.wait_for_timeout(300); await J(page, "() => __DB.act('continue', { slot: 'libre' })")
        p1 = await J(page, "() => { const L = []; for (let w = 1; w <= 32; w++) L.push(__DB.nightName(__DB.nightOf(w))); return L; }")
        ok(p0 == p1, 'même programme de nuits après rechargement')
        r = await J(page, """() => { const G = __DB.G, o = {}; G.mode = 'wave'; const base = __DB.ws('glock').range;
            for (const k of Object.keys(__DB.METEO)) { G.nplan[90] = { meteo: k }; __DB.setNight(90); o[k] = [+(__DB.ws('glock').range / base).toFixed(2), G.nt.mod.speed, G.nt.mod.fire, G.nt.mod.reload]; }
            __DB.setNight(0); G.mode = 'build'; o.jour = [__DB.ws('glock').range / base, G.nt.mod.speed, G.nt.mod.fire, G.nt.mod.reload]; return o; }""")
        ok(r['brume'][0] == 0.85 and r['lune'][1] == 1.12 and r['pluie'][2] == 0.65 and r['gel'][3] == 1.25 and r['jour'] == [1, 1, 1, 1], f'effets de chaque météo, aucun le jour')
        r = await J(page, """() => { const G = __DB.G; G.nplan[G.wave + 1] = { meteo: 'orage', horde: 'ruee' }; G.next = __DB.buildWave(G.wave + 1); const q = G.next.length, n = G.next.filter(i => i.type === 'runner').length;
            __DB.startWave(); let f = 0; for (let i = 0; i < 60 * 40 && G.mode === 'wave'; i++) { G.hp = 2000; __DB.update(1 / 60); if (G.flashL > 0) f++; } return [n / q, G.st.foudre.dmg, f, G.nt.meteo]; }""")
        ok(r[0] > 0.5, f'ruée : {r[0]:.0%} de Coureurs'); ok(r[1] > 0 and r[2] > 60, f'foudre : {r[1]:.0f} dégâts, carte éclairée {r[2] / 60:.0f} s')
        r = await J(page, """() => { __DB.newGame(null, "normal"); const G2 = __DB.G; G2.wave = 5; G2.next = __DB.buildWave(6); __DB.startWave(); G2.queue = []; const z = __DB.spawnZombie('boss', 0, 150);
            const b = G2.zombies.find(q => q.type === 'boss'); const n0 = __DB.LAMPS.filter(l => l.broken).length; b.hp = b.maxHp * 0.6; __DB.update(1 / 60); __DB.update(1 / 60); const ph1 = b.ph, n1 = __DB.LAMPS.filter(l => l.broken).length;
            const c0 = G2.zombies.length; b.hp = b.maxHp * 0.3; for (let i = 0; i < 3; i++) __DB.update(1 / 60); __DB.draw(); return [ph1, n1 - n0, b.ph, G2.zombies.length - c0]; }""")
        ok(r[0] == 1 and r[2] == 2 and r[3] >= 3, f'Abomination : hurle à 66 %, se déchire à 33 % {r}')
        await J(page, "() => { __DB.newGame(null, 'normal'); const G = __DB.G; G.wave = 9; G.nplan[10] = { meteo: 'brume', horde: 'rampe' }; G.next = __DB.buildWave(10); __DB.renderAll(); }"); await page.wait_for_timeout(200)
        ok('Brouillard' in await J(page, "() => document.getElementById('nightPill').innerText"), 'médaillon de la prochaine nuit')
        await page.click('#nightPill'); await page.wait_for_timeout(120)
        t = await J(page, "() => { const e = document.getElementById('nightTip'), r = e.getBoundingClientRect(); return [e.innerText, r.left >= 0 && r.right <= innerWidth]; }")
        ok('Marée rampante' in t[0] and t[1], 'explication des effets')
        for k in ['pluie', 'orage', 'brume', 'lune', 'gel', None]:
            await J(page, "(k) => { const G = __DB.G; G.wx = { k, a: 1 }; G.wet = G.snow = 0.7; G.night = 1; G.flashL = 1.4; G.bolts = [{ x: 100, y: 200, t: 0, life: 0.45, s: 5 }]; G.rings = [{ x: 100, y: 200, t: 0.1, life: 0.8, r: 100 }]; __DB.draw(); }", k)
        await sans_erreur(err, 'nuits')

async def t_son():
    """Fabrication des sons après le premier appui, ambiances, voix libérées, volumes."""
    async with page_jeu() as (page, err):
        ok(await J(page, "() => __DB.SND.ctx === null"), 'aucun son avant le premier appui')
        await page.click('#overlay [data-act=reglages]'); await page.wait_for_timeout(100)
        for _ in range(60):
            if await J(page, "() => __DB.SYN.LISTE.every(([n, k]) => (__DB.SND.buf[n] || []).length === k)"): break
            await page.wait_for_timeout(200)
        r = await J(page, "() => { const S = __DB.SND, L = __DB.SYN.LISTE; return [S.ctx && S.ctx.state, L.filter(([n, k]) => (S.buf[n] || []).length !== k).map(q => q[0]), L.filter(([n]) => !__DB.MIX[n] && !__DB.PUPITRE[n]).map(q => q[0])]; }")
        ok(r[0] == 'running' and not r[1], f'tous les sons fabriqués {r}'); ok(not r[2], 'chaque son a son volume')
        await bot(page)
        await J(page, "() => { __DB.newGame(null, 'normal'); JOUEUR.acheter('equilibre'); __DB.G.nplan[1] = { meteo: 'pluie' }; __DB.startWave(); __DB.G.speed = 3; }"); await page.wait_for_timeout(3500)
        l = await J(page, "() => Object.keys(__DB.SND.lits).sort()")
        ok('litPluie' in l and 'litNuit' not in l, f'pluie de la nuit, plus de souffle en boucle {l}')
        inconnus = await J(page, "() => { const S = __DB.SND, vus = new Set(), p = S.play; const src = document.documentElement.innerHTML; for (const m of src.matchAll(/SND\\.play\\((?:[^()]*\\? )?'([a-zA-Z]+)'(?: : '([a-zA-Z]+)')?/g)) { vus.add(m[1]); if (m[2]) vus.add(m[2]); } return [...vus].filter(k => k !== 'feu' && k !== 'laser' && !__DB.MIX[k]); }")
        ok(not inconnus, f'aucun son inconnu demandé {inconnus}')
        await J(page, "() => { __DB.G.zombies = []; __DB.G.queue = []; __DB.G.mode = 'build'; __DB.SND.buf.x = null; }"); await page.wait_for_timeout(6500)
        r = await J(page, "() => [__DB.SND.voix, Object.keys(__DB.SND.lits)]")
        ok(r[0] == 0 and 'litPluie' not in r[1], f'voix libérées, ambiance de pluie coupée {r}')
        await J(page, "() => { __DB.SET.sfx = 0; __DB.SET.amb = 0; __DB.SND.level(); }")
        ok(await J(page, "() => __DB.SND.fx.gain.value === 0 && __DB.SND.am.gain.value === 0"), 'volumes à zéro')
        await sans_erreur(err, 'son')
    # iPhone : le mode silencieux ne coupe plus le jeu, y compris pour un joueur dont les anciens réglages étaient enregistrés
    async with page_jeu(tactile=True) as (page, err):
        await page.add_init_script("Object.defineProperty(navigator, 'audioSession', { value: { type: 'auto' } });")
        await J(page, "() => localStorage.setItem('dernierBastion.reglages.v1', JSON.stringify({ sfx: 80, amb: 60, silencieux: false, vitesse: 2, effets: 1 }))"); await page.reload(); await page.wait_for_timeout(300)
        await page.tap('#overlay [data-act=reglages]'); await page.wait_for_timeout(200)
        ok(await J(page, "() => [navigator.audioSession.type, __DB.SET.sfx, __DB.SET.vitesse].join()") == 'playback,100,2', "iPhone en silencieux : le jeu passe en mode lecture, l'ancien réglage est corrigé")
        await page.tap('#overlay [data-act=muet]'); a = await J(page, "() => navigator.audioSession.type"); await page.tap('#overlay [data-act=muet]'); ok(a == 'ambient' and await J(page, "() => navigator.audioSession.type") == 'playback', 'réglage au choix')
        await page.tap('#overlay [data-act=sonTest]'); await page.wait_for_timeout(600); ok('Bluetooth' in await J(page, "() => document.getElementById('sonEtat').innerText"), 'test du son avec consigne')
        await page.tap('#overlay [data-act=back]'); await page.tap('#overlay .hp'); await page.wait_for_timeout(100); ok(await J(page, "() => __DB.SND.fx.gain.value") == 0, 'bouton haut-parleur : tout coupé')
        await page.tap('#overlay .hp'); await page.wait_for_timeout(100); ok(await J(page, "() => __DB.SND.fx.gain.value") > 0.9, 'puis remis')
        r = await J(page, "() => { const S = __DB.SND; for (let i = 0; i < 90; i++) S.fins.push(S.now() + 0.05); const plein = S.voix; return new Promise(ok => setTimeout(() => ok([plein, S.voix]), 300)); }"); ok(r[0] >= 90 and r[1] < 5, f'voix jamais bloquées {r}')
        await sans_erreur(err, 'son iPhone')

async def t_musique():
    """Thème du jour et de la nuit : départ, passage de l'un à l'autre, montée avec le danger, réglage à part, coupure."""
    async with page_jeu() as (page, err):
        await J(page, "() => localStorage.setItem('dernierBastion.reglages.v1', JSON.stringify({ sfx: 60, amb: 40, v51: 1 }))"); await page.reload(); await page.wait_for_timeout(300)
        ok(await J(page, "() => [__DB.SET.sfx, __DB.SET.amb, __DB.SET.mus].join()") == '60,40,70', 'réglages déjà enregistrés gardés, musique à son volume par défaut')
        await J(page, "() => { const M = __DB.MUS, n = M.note; window.NOTES = []; M.note = function (k, m, t, g) { if (g > 0) NOTES.push([k, m, +t.toFixed(3)]); return n.apply(this, arguments); }; }")
        await page.click('#overlay [data-act=reglages]')
        for _ in range(80):
            if await J(page, "() => __DB.SYN.LISTE.every(([n, k]) => (__DB.SND.buf[n] || []).length === k)"): break
            await page.wait_for_timeout(200)
        await page.wait_for_timeout(1500); r = await J(page, "() => [__DB.MUS.veut, NOTES.filter(q => q[0] === 'mPince').length, NOTES.some(q => q[0] === 'mPique')]"); ok(r[0] == 'jour' and r[1] >= 3 and not r[2], f"thème du jour dès l'accueil {r}")
        await bot(page); await J(page, "() => { __DB.META.guide = 1; __DB.newGame(null, 'normal'); JOUEUR.acheter('equilibre'); NOTES.length = 0; __DB.startWave(); }"); await page.wait_for_timeout(4200)
        r = await J(page, "() => [__DB.MUS.veut, NOTES.some(q => q[0] === 'mPiano'), NOTES.some(q => q[0] === 'mPince' && q[2] > __DB.SND.now())]"); ok(r == ['nuit', True, False], f'nuit : la corde se tait, la boucle commence {r}')
        await J(page, "() => { NOTES.length = 0; __DB.MUS.danger = () => 1; __DB.MUS.T = 1; }"); await page.wait_for_timeout(3600)
        r = await J(page, "() => [...new Set(NOTES.map(q => q[0]))].sort()"); ok(all(k in r for k in ('mPique', 'mBasse', 'mPeau', 'mBidon', 'mFremir')), f'danger au maximum : tous les pupitres {r}')
        r = await J(page, "() => { const S = [...new Set(NOTES.filter(q => q[0] === 'mPique').map(q => q[2]))].sort((a, b) => a - b), d = S.slice(1).map((v, i) => v - S[i]).filter(v => v > 0.05); return [d.length, Math.max(...d)]; }"); ok(r[0] > 10 and r[1] < 0.36, f'boucle régulière, sans trou {r}')
        await J(page, "() => { __DB.SET.mus = 0; __DB.SND.level(); }"); await page.wait_for_timeout(700); r = await J(page, "() => { NOTES.length = 0; return [__DB.SND.mu.gain.value, __DB.MUS.sec === null]; }"); await page.wait_for_timeout(500); ok(r == [0, True] and await J(page, "() => NOTES.length") == 0, 'musique à zéro : plus aucune note, le reste du son continue')
        await sans_erreur(err, 'musique')

async def t_tours():
    """Tours, servants et armes : tous niveaux, voies et directions dans les trois styles, images de l'interface, orientation d'une tour neuve."""
    async with page_jeu(w=390, h=760) as (page, err):
        await J(page, "() => { __DB.META.guide = 1; __DB.newGame(null, 'normal'); __DB.G.mode = 'wave'; __DB.draw(); }")
        for st in ('realiste', 'encre', 'thermique'):
            r = await J(page, """st => { const D = __DB, G = D.G, V = { mgnest: ['appui', 'perfo'], sniper: ['tete', 'guet'], mortar: ['eclair', 'frag'], flamer: ['nappe', 'jet'], tesla: ['tempete', 'fige'], impul: ['longue', 'choc'], laser: ['prisme', 'chaud'], plasma: ['nova', 'fusion'] }; D.choisirStyle(st); let n = 0;
              for (const t in V) for (const [lv, sp] of [[0], [1], [2], [2, V[t][0]], [2, V[t][1]]]) for (let i = 0; i < 8; i++) { D.PB(3); D.drawTower({ type: t, lv, spec: sp || null, x: 100, y: 100, ang: i * 0.8 - 2, cd: 0.3 * (i % 3), heat: i / 7, oh: i === 5 ? 1 : 0, flash: i === 1 ? 0.05 : 0, on: i % 2, no: i, stress: i / 8, fat: 0, acc: i * 2, ch: i / 7, shotT: G.time - [0.02, 0.2, 9][i % 3] }); n++; }
              for (const w of D.WEAPONS) for (const b of [0, 1, 2, 4]) { G.equipped = w.id; G.bunkerLv = b; G.heroAng = n; G.wst[w.id] = { n: 3, rl: b === 1 ? 1 : 0 }; D.drawHero(); n++; } return n; }""", st)
            ok(r == 368, f'{st} : {r} dessins de tours et de l\'homme')
        r = await J(page, "() => { const I = ['mgnest', 'mgnest:1', 'mgnest:2', 'sniper', 'sniper:2', 'mortar', 'flamer:1', 'hk416', 'hecate'].map(k => __DB.icon(k)); return [new Set(I).size, Math.min(...I.map(q => q.length)) > 3000]; }"); ok(r == [9, True], f'images des tours et des armes {r}')
        r = await J(page, """() => { const D = __DB; D.newGame(null, 'normal'); const G = D.G; G.money = 9999; G.unlocked.mgnest = true; const L = D.SLOTS.slice(0, 6).map(([c, r]) => { D.buildAt('mgnest', c, r); const d = G.defMap.get(c + ',' + r); return d ? [Math.round(Math.cos(d.ang) * 10) / 10, Math.round(Math.sin(d.ang) * 10) / 10] : null; }); return [L.every(Boolean), new Set(L.map(String)).size]; }"""); ok(r[0] and r[1] >= 2, f'une tour neuve regarde sa route {r}')
        await sans_erreur(err, 'tours')

async def t_styles():
    """Styles visuels : changement, mémoire, cinq décors, météos, jour et nuit, retour exact au réaliste."""
    async with page_jeu(w=390, h=760) as (page, err):
        await bot(page); await J(page, "() => { __DB.META.guide = 1; __DB.newGame(null, 'normal'); JOUEUR.acheter('equilibre'); }"); await page.wait_for_timeout(4500)      # l'aube finie, la lumière ne bouge plus
        pix = "() => { const c = document.querySelector('canvas'), g = c.getContext('2d'), D = g.getImageData(0, 0, c.width, c.height).data; let n = 0, col = 0, r = 0; for (let i = 0; i < D.length; i += 404) { n++; const m = Math.max(D[i], D[i + 1], D[i + 2]), k = m - Math.min(D[i], D[i + 1], D[i + 2]); if (k > 34) col++; r += m; } return [+(col / n).toFixed(3), Math.round(r / n)]; }"
        res = {}
        for st in ('realiste', 'encre', 'thermique', 'realiste'):
            await J(page, f"() => __DB.choisirStyle('{st}')"); await page.wait_for_timeout(350); res.setdefault(st, []).append(await J(page, pix))
        ok(res['encre'][0][0] < res['realiste'][0][0] * 0.5 and res['thermique'][0][0] < 0.03, f'couleurs retirées {res}'); a, b = res['realiste']; ok(abs(a[0] - b[0]) < 0.03 and abs(a[1] - b[1]) <= 3, f'retour au réaliste {a} {b}')
        for st in ('encre', 'thermique'):
            for d in ('ville', 'neige', 'desert', 'foret', 'friche'):
                for m in ('pluie', 'gel', 'brume', 'lune'):
                    await J(page, "([d, st, m]) => { const D = __DB; D.newGame(null, 'normal'); D.habiller(d); D.choisirStyle(st); D.G.nplan[1] = { meteo: m }; D.G.next = D.buildWave(1); D.startWave(); for (let i = 0; i < 260; i++) D.update(1 / 30); D.renderAll(); }", [d, st, m]); await page.wait_for_timeout(60)
        await sans_erreur(err, 'deux styles, cinq décors, quatre météos')
        await J(page, "() => __DB.choisirStyle('encre')"); await page.reload(); await page.wait_for_timeout(400); ok(await J(page, "() => __DB.SET.style") == 'encre', 'style gardé après rechargement')
        await page.click('#overlay [data-act=reglages]'); await page.click('#overlay [data-act=style][data-k=realiste]'); await page.wait_for_timeout(200); ok(await J(page, "() => __DB.SET.style") == 'realiste', 'choix du style dans les réglages'); await sans_erreur(err, 'styles')

async def t_guide():
    """Nouveau joueur : de l'accueil à la première nuit, en suivant uniquement l'anneau du guide."""
    async with page_jeu(tactile=True) as (page, err):
        etape = lambda: J(page, "() => { const s = __DB.guideStep(); return s && s.k; }")
        async def suivre():
            p = None
            for _ in range(20):      # attendre que l'anneau soit arrivé
                q = p; await page.wait_for_timeout(200)
                p = await J(page, "() => { const a = document.getElementById('guideRing'); if (a.classList.contains('hide')) return null; const r = a.getBoundingClientRect(); return [Math.round(r.left + r.width / 2), Math.round(r.top + r.height / 2)]; }")
                if p and p == q: break
            await page.touchscreen.tap(*p); await page.wait_for_timeout(200)
        await page.wait_for_timeout(300); ok(await J(page, "() => __DB.G.demo && __DB.G.zombies.length > 10 && __DB.allSaves().length === 0"), 'scène vivante à l\'accueil, sans sauvegarde')
        await page.tap('#overlay .go'); await page.tap('#overlay [data-act=mStart]'); await page.wait_for_timeout(200)
        vus = []
        for _ in range(12):
            k = await etape()
            if not k: break
            vus.append(k); await suivre()
            if k == 'lancer': break
        ok(vus == ['arbre', 'nid', 'debloquer', 'fermer', 'case', 'choisir', 'confirmer', 'lancer'], f'étapes suivies au doigt {vus}')
        ok(await J(page, "() => __DB.G.mode === 'wave' && __DB.G.defs.length === 1"), 'première nuit lancée en suivant le guide')
        await J(page, "() => { for (let i = 0; i < 60 * 9; i++) __DB.update(1 / 60); }"); ok(await etape() == 'cibler', 'invitation à cibler un zombie')
        await J(page, "() => { for (let i = 0; i < 60 * 200 && __DB.G.mode === 'wave'; i++) __DB.update(1 / 60); }"); await page.wait_for_timeout(300)
        ok(await etape() == 'suite', 'dernière étape après la nuit'); await page.tap('#guide .btn'); await page.wait_for_timeout(250)
        ok(await J(page, "() => __DB.META.guide === 1 && document.getElementById('guide').classList.contains('hide')"), 'guide terminé pour de bon')
        await page.tap('#tacBtn'); await page.wait_for_timeout(200)
        ok('Nord' in await J(page, "() => document.getElementById('tacLeg').innerText"), 'vue tactique : couverture par route')
        k = await J(page, "() => __DB.META.kz.walker"); ok(k > 5, f'bestiaire : {k} Rôdeurs comptés')
        await J(page, "() => { __DB.G.kz.walker = 100; __DB.G.insRun = 0; const a = __DB.META.ins; __DB.flushKills(); window.__d = __DB.META.ins - a; }"); ok(await J(page, "() => window.__d") == 2, 'palier du bestiaire : 2 insignes')
        await page.reload(); await page.wait_for_timeout(300); await J(page, "() => __DB.newGame(null, 'normal')"); await page.wait_for_timeout(250)
        ok(await etape() is None, 'pas de guide aux parties suivantes')
        await sans_erreur(err, 'guide')

async def t_voies():
    """Voies des tours de niveau 3 : achat en deux appuis, effets, sauvegarde ; seconde chance après une défaite."""
    async with page_jeu() as (page, err):
        await bot(page)
        await J(page, """() => { __DB.newGame(null, 'normal'); const G = __DB.G; G.money = 1e6; ['mgnest', 'sniper', 'mortar', 'flamer'].forEach(t => { G.unlocked[t] = true; G.defTech[t] = 2; });
            const ts = ['mgnest', 'mgnest', 'sniper', 'sniper', 'mortar', 'mortar', 'flamer', 'flamer'];
            // les lance-flammes au plus près de l'entrée Nord : ils doivent tirer à coup sûr
            const [ex, ey] = __DB.PATHS[0].cells[2].split(',').map(Number), L = __DB.SLOTS.slice().sort((a, b) => Math.hypot(a[0] - ex, a[1] - ey) - Math.hypot(b[0] - ex, b[1] - ey)), places = [...L.slice(2, 8), L[0], L[1]];
            ts.forEach((t, i) => __DB.addDef(t, ...places[i], 2, 1)); __DB.renderAll(); }"""); await J(page, BRAS, 6)
        await J(page, "() => __DB.openDefMenu(__DB.G.defs[0], null)"); await page.wait_for_timeout(150)
        m0 = await J(page, "() => __DB.G.money"); await page.click('#slotMenu [data-k=appui]'); await page.wait_for_timeout(80); await page.click('#slotMenu [data-k=appui]'); await page.wait_for_timeout(120)
        r = await J(page, "() => [__DB.G.defs[0].spec, __DB.G.money, document.querySelectorAll('#slotMenu [data-act=dSpec]').length]")
        ok(r[0] == 'appui' and r[1] == m0 - 900 and r[2] == 0, f'voie achetée en deux appuis, choix définitif {r}')
        r = await J(page, "() => { const D = __DB, G = D.G, L = [null, 'perfo', 'tete', 'guet', 'eclair', 'frag', 'nappe', 'jet']; G.defs.forEach((d, i) => { if (L[i]) D.buySpec(d, L[i]); }); const a = D.buySpec(G.defs[1], 'appui'); return [G.defs.map(d => d.spec), a, D.effL('mgnest', 2, 'perfo').pierce, D.effL('flamer', 2, 'jet').range / D.effL('flamer', 2).range]; }")
        ok(None not in r[0] and r[1] is False and r[2] == 3 and abs(r[3] - 1.45) < 0.01, 'huit voies, une seule par tour')
        r = await J(page, """() => { const D = __DB, G = D.G; G.wave = 14; G.next = D.buildWave(15); G.nplan[15] = {}; D.startWave(); G.hpScale *= 4; const v = { slow: 0, mark: 0, feux: 0, sol: 0, gren: 0 };
            for (let i = 0; i < 60 * 45 && G.mode === 'wave'; i++) { G.hp = 5000; D.update(1 / 60); v.slow = Math.max(v.slow, G.zombies.filter(z => z.slowT > 0).length); v.mark = Math.max(v.mark, G.zombies.filter(z => z.markT > 0).length); v.feux = Math.max(v.feux, G.feux.length); v.sol = Math.max(v.sol, G.flares.filter(f => f.sol).length); v.gren = Math.max(v.gren, G.projs.filter(p => p.type === 'gren').length); if (i % 300 === 0) D.draw(); } return v; }""")
        ok(all(r[k] > 0 for k in r), f'effets en combat {r}')
        await J(page, "() => { const G = __DB.G; for (let i = 0; i < 60 * 400 && G.mode === 'wave'; i++) { G.hp = 5000; __DB.update(1 / 60); } }")
        await page.reload(); await page.wait_for_timeout(300); await J(page, "() => __DB.act('continue', { slot: 'libre' })")
        ok(await J(page, "() => __DB.G.defs.every(d => d.spec)"), 'voies gardées dans la sauvegarde')
        # seconde chance
        r = await J(page, "() => { const D = __DB, G = D.G; G.draft = null; const m = G.money, w = G.wave; D.startWave(); for (let i = 0; i < 60 * 12; i++) { G.hp = 5000; D.update(1 / 60); } const g = G.gainW; G.defs.length = 0; G.hp = 0.1; for (let i = 0; i < 60 * 300 && G.mode === 'wave'; i++) D.update(1 / 60); return [G.mode, m, w, g, D.canChance()]; }"); await page.wait_for_timeout(1100)
        ok(r[0] == 'over' and r[4], 'défaite : seconde chance proposée'); await page.click('#overlay [data-act=chance]'); await page.wait_for_timeout(200)
        q = await J(page, "() => [__DB.G.mode, __DB.G.wave, __DB.G.money, __DB.G.chance, __DB.G.defs.length]")
        ok(q[0] == 'build' and q[1] == r[2] and q[2] > r[1] and q[3] == 1 and q[4] == 8, f'reprise à l\'aube avec l\'argent gagné : {r[1]:.0f} -> {q[2]:.0f}')
        r = await J(page, "() => { const D = __DB, G = D.G; G.draft = null; D.startWave(); G.defs.length = 0; G.hp = 0.1; for (let i = 0; i < 60 * 300 && G.mode === 'wave'; i++) D.update(1 / 60); return [G.mode, D.canChance(), D.allSaves().length]; }")
        ok(r == ['over', False, 0], 'une seule fois par partie')
        r = await J(page, "() => { const D = __DB; D.newGame(null, 'cauchemar'); D.startWave(); const G = D.G; G.hp = 0.1; for (let i = 0; i < 60 * 300 && G.mode === 'wave'; i++) D.update(1 / 60); return [G.mode, D.canChance()]; }")
        ok(r[1] is False, 'jamais en Cauchemar')
        await sans_erreur(err, 'voies')

async def t_installation():
    """Jeu servi en http : manifeste, icônes, lecture hors ligne ; transfert de progression entre deux appareils."""
    import http.server, threading, functools, json, os
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=RACINE)); threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{srv.server_port}/index.html'
    async with page_jeu(url=url) as (page, err):
        man = await J(page, "async () => { const l = document.querySelector('link[rel=manifest]').href, m = await (await fetch(l)).json(); const ok = await Promise.all(m.icons.map(async i => (await fetch(new URL(i.src, l))).ok)); return [m.name, m.display, ok, (await fetch(document.querySelector('link[rel=apple-touch-icon]').href)).ok]; }")
        ok(man[0] == 'Dernier Bastion' and man[1] == 'standalone' and all(man[2]) and man[3], f'manifeste et icônes {man}')
        await J(page, "() => navigator.serviceWorker.ready.then(() => true)"); await page.wait_for_timeout(600)
        await page.reload(); await page.wait_for_timeout(500)
        await page.ctx_jeu.set_offline(True); srv.shutdown(); srv.server_close()
        await page.reload(); await page.wait_for_timeout(600)
        ok(await J(page, "() => !!window.__DB && !!document.querySelector('#overlay .go')"), 'le jeu s\'ouvre sans réseau')
        await J(page, "() => __DB.newGame(null, 'normal')"); ok(await J(page, "() => __DB.G.mode === 'build'"), 'une partie se lance sans réseau')
    async with page_jeu() as (page, err):
        await bot(page)
        await J(page, "() => { __DB.newGame(null, 'normal'); for (let i = 0; i < 4; i++) { JOUEUR.acheter('equilibre'); JOUEUR.vague(); __DB.G.draft = null; } __DB.META.ins = 42; __DB.completeGoal('win_n'); __DB.toTitle(); }")
        code = await J(page, "() => __DB.progCode()"); av = await J(page, "() => [__DB.META.ins, __DB.allSaves()[0].s.wave, __DB.META.kz.walker]")
    ok(code.startswith('DB1.') and len(code) < 9000, f'code de {len(code)} caractères')
    async with page_jeu() as (page, err):
        for mauvais in ['bonjour', code[:-40], 'DB0.' + __import__('base64').urlsafe_b64encode(json.dumps({'meta.v1': json.dumps({'ins': 1, 'daily': {'date': '<img src=x onerror=alert(1)>'}})}).encode()).decode().rstrip('=')]:
            q = await J(page, "(c) => __DB.progLire(c).then(() => 'accepté', e => e.message)", mauvais)
            if q == 'accepté': ok(False, 'code douteux accepté')
        ok(True, 'codes tronqués ou piégés refusés')
        await page.click('#overlay [data-act=reglages]'); await page.click('#overlay [data-act=prog]')
        await page.fill('#progTxt', '  ' + code[:60] + '\n' + code[60:] + ' '); await page.click('[data-act=progColler]'); await page.wait_for_timeout(200)
        t = await J(page, "() => document.getElementById('progMsg').innerText"); ok('Code valide' in t and '1 partie' in t, f'code relu : {t}')
        await page.click('[data-act=progColler]'); await page.wait_for_timeout(900)
        ap = await J(page, "() => [__DB.META.ins, __DB.allSaves()[0].s.wave, __DB.META.kz.walker]"); ok(av == ap, f'progression transférée {ap}')
        await sans_erreur(err, 'installation')

HASH_CARTES = 1124979838      # empreinte de quatre cartes : si elle change, les codes déjà partagés donnent d'autres terrains

async def t_alerte():
    """Niveau d'alerte : monte quand on domine, redescend quand on souffre, jamais en Cauchemar ; absent ailleurs ; payé et sauvegardé."""
    async with page_jeu() as (page, err):
        await bot(page)
        r = await J(page, """() => { const D = __DB; D.META.guide = 1; D.newGame(null, 'normal'); const G = D.G; G.wave = 8; G.power = 1e6; const o = {};
            D.alerte(0, 0.2); D.alerte(0, 0.2); o.n = D.alLv(); const b1 = D.hordeBudget(9); G.al = 0; const b0 = D.hordeBudget(9); o.k = b1 / b0; G.al = 6; G.power = 1e6; D.alerte(0.3, 0.6); o.dur = G.al; G.al = 6; G.power = 1; D.alerte(0, 0.35); o.faible = G.al; return o; }""")
        ok(r['n'] >= 4 and r['k'] > 1.3, f"domination : alerte {r['n']}, hordes x{r['k']:.2f}"); ok(r['dur'] == 3.5 and r['faible'] == 5.5, 'le bastion souffre ou prend du retard : elle retombe')
        r = await J(page, """() => { const D = __DB; D.newGame(null, 'cauchemar'); let G = D.G; G.wave = 8; G.power = 1e6; G.al = 6; D.alerte(0.9, 0.9); const c = G.al, rc = D.repairRate(); D.newGame(null, 'facile'); G = D.G; G.wave = 8; G.power = 1e6; D.alerte(0, 0.1); const f = G.al;
            D.newGame(null, 'normal', { mission: { id: 'm1', ch: null } }); G = D.G; G.wave = 5; G.power = 1e6; D.alerte(0, 0.1); return [c, rc, f, G.al, D.alOn()]; }""")
        ok(r[0] == 6 and r[1] < 1, 'Cauchemar : ne redescend jamais, réparations chères'); ok(r[2] == 0 and r[3] == 0 and not r[4], 'ni en Facile, ni en mission')
        # au-delà du plafond : seulement si la horde tombe très loin nuit après nuit ; chaque niveau pèse double ; une nuit dure la fait retomber deux fois plus vite
        r = await J(page, """() => { const D = __DB; D.newGame(null, 'normal'); const G = D.G, X = D.AL.normal.max, o = []; G.wave = 20; G.power = 1; G.al = X; G.dm = 0.15; D.alerte(0, 0.15); o.push(G.al - X); G.al = X + 4; o.push(Math.round((D.alMul() - 1) / D.AL.normal.hp) === X + 8); D.alerte(0.6, 0.5); o.push(G.al - X - 4); G.al = 12; D.alerte(0.6, 0.5); o.push(G.al); G.power = 1e6; G.al = X; G.dm = 0.4; D.alerte(0, 0.4); o.push(G.al === X); G.al = X + 3; D.alerte(0, 0.4); o.push(G.al === X + 3); G.wave = 2; G.al = 3; G.dm = 0.1; G.power = 1; D.alerte(0, 0.1); o.push(G.al <= 3); return o; }"""); ok(r == [2.5, True, -8, 8, True, True, True], f'alerte sans plafond pour qui domine, et qui retombe vite {r}')
        a = await J(page, """() => { const D = __DB; D.newGame(null, 'normal'); const G = D.G; for (let i = 0; i < 6; i++) { G.money += 3000; JOUEUR.acheter('equilibre'); JOUEUR.vague(); G.draft = null; } document.getElementById('overlay').classList.add('hide'); D.renderAll(); return [G.al, G.alMax, D.alLv()]; }""")
        await page.wait_for_timeout(150); ok(a[2] >= 1 and str(a[2]) in await J(page, "() => document.getElementById('alBadge').innerText"), f'pastille : alerte {a[2]}')
        await page.click('#hud .rw'); await page.wait_for_timeout(120); ok(f'Alerte {a[2]}' in await J(page, "() => document.getElementById('alTip').innerText"), 'explication au toucher')
        await page.reload(); await page.wait_for_timeout(300); await J(page, "() => __DB.act('continue', { slot: 'libre' })"); b = await J(page, "() => [__DB.G.al, __DB.G.alMax]")
        ok(abs(a[0] - b[0]) < 0.01 and a[1] == b[1], 'alerte gardée dans la sauvegarde')
        ok(await J(page, "() => __DB.G.best.normal.al") == a[1], "record d'alerte gardé après rechargement")
        await sans_erreur(err, 'alerte')

async def t_cartes():
    """Cartes tirées d'un code : règles de dessin, générateur figé, choix à l'écran, sauvegarde, records, lien, défi du jour."""
    async with page_jeu() as (page, err):
        await bot(page)
        r = await J(page, r"""() => { const D = __DB, W = ['ALPHA','ECHO','KILO','ZULU']; let n = 0, mal = 0, h = 2166136261, ms = performance.now();
            for (const w of W) for (let i = 100; i < 115; i++) { const M = D.GEN(w + '-' + i), pris = new Map(); n++; if (!M || M.slots.length < 9 || M.traps.length < 9 || M.paths.length !== 3) { mal++; continue; }
              M.paths.forEach((p, k) => { const e = p.wp[p.wp.length - 1], d = p.wp[0]; if (e[0] !== M.bc[0] || e[1] !== M.bc[1] || (d[1] < 0 && (d[0] < 2 || d[0] > 4)) || (d[1] > 12 && d[0] < 4)) mal++;
                for (let j = 0; j < p.wp.length - 1; j++) { let [c, r] = p.wp[j]; const [c2, r2] = p.wp[j + 1]; if (c !== c2 && r !== r2) mal++; while (c !== c2 || r !== r2) { if (Math.abs(c - M.bc[0]) > 1 || Math.abs(r - M.bc[1]) > 1) { for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const o = pris.get((c + a) + ',' + (r + b)); if (o != null && o !== k) mal++; } pris.set(c + ',' + r, k); } c += Math.sign(c2 - c); r += Math.sign(r2 - r); } } });
              if (M.slots.some(q => pris.has(q.join()) || q[1] < 1 || q[1] > 11) || M.traps.some(q => q[0] === M.bc[0] && q[1] === M.bc[1] - 1)) mal++; }
            for (const c of JSON.stringify(['TANGO-482', 'BRAVO-118', 'RENAN', 'ZULU-999'].map(D.GEN))) h = Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0;
            return { n, mal, h, ms: (performance.now() - ms) / n, net: ['tango 482', 'Écho12', '  --a_b?c  ', '#XRAY-7', '***'].map(D.codeNet), jour: D.dailyMap('2026-12-31') === D.dailyMap('2026-12-31') && D.dailyMap('2026-12-31') !== D.dailyMap('2027-01-01') }; }""")
        ok(r['mal'] == 0, f"{r['n']} cartes conformes aux règles, {r['ms']:.0f} ms chacune")
        ok(r['h'] == HASH_CARTES, f"générateur inchangé : les codes partagés donnent toujours les mêmes cartes ({r['h']})")
        ok(r['net'] == ['TANGO-482', 'ECHO-12', 'A-B-C', 'XRAY-7', ''], f"codes tapés au clavier {r['net']}"); ok(r['jour'], 'une carte par jour')
        await J(page, "() => { __DB.META.guide = 1; __DB.act('new', {}); }"); await page.click('.carte[data-m=hasard]'); await page.fill('#codeTxt', 'tango 482'); await page.keyboard.press('Enter'); await page.wait_for_timeout(450)
        ok(await J(page, "() => document.getElementById('codeTxt').value") == 'TANGO-482', 'code saisi puis mis au propre')
        await page.click('.choix [data-d=normal]'); await page.click('#overlay [data-act=newDiff]'); await page.wait_for_timeout(200)
        a = await J(page, """() => { const D = __DB, G = D.G; for (let i = 0; i < 3; i++) { G.money += 2500; JOUEUR.acheter('equilibre'); JOUEUR.vague(); G.draft = null; } document.getElementById('overlay').classList.add('hide'); D.act('closeReport', {}); return { map: G.map, w: G.wave, defs: G.defs.map(d => d.type + d.c + d.r).sort().join(), rec: D.recOf('#TANGO-482', 'normal').w, autre: D.recOf('#TANGO-483', 'normal').w, txt: D.shareText() }; }""")
        ok(a['map'] == '#TANGO-482' and a['w'] == 3 and len(a['defs']) > 10, 'partie lancée sur la carte du code')
        ok(a['rec'] == 3 and a['autre'] == 0, 'record gardé pour cette carte'); ok('carte TANGO-482' in a['txt'] and '#carte=TANGO-482' in a['txt'], 'le partage donne le lien de la carte')
        await page.reload(); await page.wait_for_timeout(300)
        b = await J(page, "() => { const D = __DB; D.act('continue', { slot: 'libre' }); return { map: D.G.map, w: D.G.wave, defs: D.G.defs.map(d => d.type + d.c + d.r).sort().join() }; }")
        ok(b == {k: a[k] for k in ('map', 'w', 'defs')}, 'reprise : même carte, mêmes défenses')
        c = await J(page, """() => { const D = __DB, k = 'dernierBastion.save.v4', s = JSON.parse(localStorage.getItem(k)); D.act('replay', {}); const m = D.G.map; delete s.map; s.defs = []; localStorage.setItem(k, JSON.stringify(s)); D.act('continue', { slot: 'libre' }); const v = D.G.map; D.newGame(null, 'normal', { daily: '2027-02-03' }); return [m, v, D.G.map === D.dailyMap('2027-02-03'), D.dailyMap('2027-02-03')]; }""")
        ok(c[0] == '#TANGO-482', 'rejouer garde la carte'); ok(c[1] == 'carrefour', "une sauvegarde d'avant la V5.0 reprend sur le carrefour"); ok(c[2], f'défi du jour sur sa carte {c[3]}')
        await page.goto(JEU + '#carte=delta%20310'); await page.wait_for_timeout(300)
        r = await J(page, "() => [__DB.G.mode, __DB.pickMap(), document.getElementById('toast').textContent.includes('DELTA-310'), location.hash]"); ok(r == ['build', '#DELTA-310', True, ''], f'lien reçu en pleine partie : la carte attend, la partie continue {r}')
        await page.goto('about:blank'); await page.goto(JEU + '#carte=%C3%A9cho%20204'); await page.wait_for_timeout(300)
        ok(await J(page, "() => __DB.pickMap() + '|' + (document.getElementById('codeTxt') || {}).value + '|' + location.hash") == '#ECHO-204|ECHO-204|', 'un lien reçu ouvre sa carte')
        l = await J(page, "() => { const D = __DB; D.newGame(null, 'normal'); D.G.nplan[1] = { meteo: 'orage' }; D.G.next = D.buildWave(1); D.startWave(); return document.getElementById('nightPill').offsetWidth; }")
        ok(30 < l < 60, f"médaillon de la nuit réduit à son icône pendant l'assaut ({l} px)")
        await J(page, "() => { __DB.act('quit', {}); __DB.act('new', {}); }"); await page.fill('#codeTxt', 'ZULU 900'); await page.click('#overlay [data-act=newDiff]'); await page.wait_for_timeout(500)
        ok(await J(page, "() => __DB.G.map + __DB.G.mode") == '#ZULU-900build', "code tapé puis « Jouer » sans quitter le champ")
        await sans_erreur(err, 'cartes')

async def t_decors():
    """Cinq décors : aucun objet sur une route ou un emplacement, ni devant, météos renommées, code et décor liés, aucune règle modifiée."""
    async with page_jeu() as (page, err):
        await bot(page)
        # au pixel près : ce que chaque objet cache réellement des routes et des emplacements
        r = await J(page, r"""() => { const D = __DB, K = 0.8, TOP = 50, PY = y => y * K + TOP, cache = new Map(), out = { vus: new Set(), pied: 0, max: 0, pire: '', objets: 0, n: 0, grands: 0 };
            const img = d => { const o = d.o, k = [D.THM.n, d.kind, o.v, o.m, o.n, o.k].join(); let s = cache.get(k); if (s) return s; const f = D.fabObjet(d.kind, o, 1); s = { l: f.l, u: f.u, w: f.c.width, h: f.c.height, a: f.c.getContext('2d').getImageData(0, 0, f.c.width, f.c.height).data }; cache.set(k, s); return s; };
            for (let i = 0; i < 40; i++) { const id = '#TEST-' + i, M = D.mapOf(id); D.newGame(null, 'normal', { map: id }); D.draw(); out.vus.add(M.dec); out.n++; const pris = new Set(M.slots.map(q => q.join())); D.PATHS.forEach(p => p.cells.forEach(k => pris.add(k)));
              D.DECOR.forEach(d => { if (d.x > 0 && d.x < 360 && d.y > 0 && d.y < 520 && pris.has(Math.floor(d.x / 40) + ',' + Math.floor(d.y / 40))) out.pied++; if (!d.o || !D.DIMS[d.kind]) return; out.objets++; if (d.n === 2) out.grands++; const s = img(d), x0 = d.x - s.l, y0 = PY(d.y) - s.u;
                for (const kk of pris) { const [c, r] = kk.split(',').map(Number), X = c * 40, Y0 = PY(r * 40), Y1 = PY(r * 40 + 40); if (X + 40 < x0 || X > x0 + s.w || Y1 < y0 || Y0 > y0 + s.h) continue; let q = 0, t = 0; for (let y = Math.ceil(Y0); y < Y1; y++) for (let x = X; x < X + 40; x++) { t++; const a = Math.floor(x - x0), b = Math.floor(y - y0); if (a >= 0 && b >= 0 && a < s.w && b < s.h && s.a[(b * s.w + a) * 4 + 3] > 150) q++; } if (q / t > out.max) { out.max = q / t; out.pire = d.kind + ' ' + id; } } }); }
            return { ...out, vus: [...out.vus].sort() }; }""")
        ok(r['pied'] == 0 and r['objets'] > 1500, f"{r['n']} cartes, {r['objets']} objets : aucun sur une route ou un emplacement"); ok(r['max'] < 0.25, f"aucun ne cache plus du quart d'une case de route ou de tour (pire : {round(r['max'] * 100)} %, {r['pire']})"); ok(r['grands'] > 100, f"{r['grands']} grands objets sur deux cases"); ok(r['vus'] == ['desert', 'foret', 'friche', 'neige', 'ville'], f"les cinq décors sortent {r['vus']}")
        r = await J(page, """() => { const D = __DB, o = {}; D.newGame(null, 'normal'); const G = D.G; G.nplan[1] = { meteo: 'pluie' }; G.nplan[2] = { meteo: 'brume' }; const b0 = D.hordeBudget(1);
            for (const k of D.DECOR_IDS) { D.habiller(k); o[k] = [D.nightName(G.nplan[1]), D.nightName(G.nplan[2]), D.hordeBudget(1) === b0]; } return o; }""")
        ok(r['neige'][:2] == ['Chutes de neige', 'Nuit de blizzard'] and r['desert'][1] == 'Tempête de sable' and r['ville'][:2] == ['Nuit de pluie', 'Nuit de brouillard'], 'météos renommées selon le décor, puis remises'); ok(all(v[2] for v in r.values()), 'les règles ne changent pas')
        r = await J(page, """() => { const D = __DB; D.newGame(null, 'normal', { sand: D.SABLE0(), map: '#TANGO-482' }); const G = D.G; D.act('sTree', {}); JOUEUR.acheter('equilibre'); const n = G.defs.length; D.act('sSet', { k: 'dec', v: 'neige' }); const t = D.THM.n; D.saveGame(); D.act('quit', {}); D.act('continue', { slot: 'sable' }); return [n > 5 && D.G.defs.length === n, t, D.THM.n, D.mapOf('#TANGO-482').dec]; }""")
        ok(r[0] and r[1] == r[2] == 'Neige', f'bac à sable : décor changé, défenses en place, gardé à la reprise {r}')
        for k in ['friche', 'neige', 'desert', 'foret', 'ville']:
            for m in ['pluie', 'orage', 'brume', 'lune', 'gel']: await J(page, "([k, m]) => { const D = __DB; D.newGame(null, 'normal'); D.habiller(k); D.G.nplan[1] = { meteo: m }; D.G.next = D.buildWave(1); D.startWave(); for (let i = 0; i < 200; i++) D.update(1 / 60); D.draw(); }", [k, m])
        await sans_erreur(err, 'decors')

async def t_pieges():
    """Pièges V5.3 : trois niveaux et deux sens de route distincts, cratère après l'explosion, fossé profond à l'image seulement, couronne, icônes par niveau."""
    async with page_jeu() as (page, err):
        r = await J(page, r"""() => { const D = __DB; D.META.guide = 1; D.newGame(null, 'normal'); D.draw();
            const px = c => c.getContext('2d').getImageData(0, 0, c.width, c.height).data, ecart = (a, b) => { const p = px(a), q = px(b); let n = 0; for (let i = 3; i < p.length; i += 4) if (Math.abs(p[i] - q[i]) > 40 || Math.abs(p[i - 1] - q[i - 1]) + Math.abs(p[i - 2] - q[i - 2]) + Math.abs(p[i - 3] - q[i - 3]) > 90) n++; return n / (p.length / 4); }, plein = c => { const p = px(c); let n = 0; for (let i = 3; i < p.length; i += 4) if (p[i] > 100) n++; return n / (p.length / 4); };
            const o = { niv: 1, sens: 1, plein: 1, ico: 0 };
            for (const t of ['wire', 'mine', 'ditch']) { const P = {}; for (const e of ['v', 'h']) for (const l of [0, 1, 2]) P[e + l] = D.fabPoste(t, l, e, 2); for (const e of ['v', 'h']) for (const l of [0, 1]) o.niv = Math.min(o.niv, Math.max(ecart(P[e + l].a, P[e + (l + 1)].a), ecart(P[e + l].b, P[e + (l + 1)].b))); if (t !== 'mine') o.sens = Math.min(o.sens, Math.max(ecart(P.v1.a, P.h1.a), ecart(P.v1.b, P.h1.b))); for (const k in P) o.plein = Math.min(o.plein, plein(P[k].a) + plein(P[k].b)); o.ico = Math.max(o.ico, new Set([0, 1, 2].map(l => D.icon(t + ':' + l))).size); }
            const C = [1, 2, 3].map(l => { const c = D.couronne(l); return ecart(c.F[0], c.F[1]); }); o.trou = ecart(D.fabPoste('mine', 0, 'trou', 2).a, D.fabPoste('mine', 0, 'h', 2).a); o.cour = Math.min(...C); return o; }""")
        ok(r['niv'] > 0.01 and r['sens'] > 0.05 and r['plein'] > 0.05, f"trois niveaux et deux sens distincts {[round(r[k], 3) for k in ('niv', 'sens', 'plein')]}"); ok(r['trou'] > 0.05 and r['cour'] > 0.02, 'cratère après explosion, couronne en deux parties'); ok(r['ico'] == 3, 'une image par niveau dans les menus')
        r = await J(page, r"""() => { const D = __DB, G = D.G; const s = D.TRAP_SLOTS[0]; D.addDef('ditch', s[0], s[1], 0); const f = G.defs[0]; D.draw(); D.spawnZombie('walker', 0); const z = G.zombies[0]; z.x = f.x; z.y = f.y; const a = D.auFond(z), av = [z.x, z.y]; D.draw(); const ap = [z.x, z.y]; z.x = f.x + 40; const b = D.auFond(z); z.x = f.x; z.r = 20; const g = D.auFond(z); return [a && a.p, b, g && g.p, av.join() === ap.join()]; }""")
        ok(r[0] > 6 and r[1] is None and r[2] < r[0] and r[3], f"le zombie s'enfonce dans le fossé, à l'image seulement {r}")
        for st in ['realiste', 'encre', 'thermique']:
            await J(page, r"""st => { const D = __DB; D.newGame(null, 'normal'); if (D.SET.style !== st) D.choisirStyle(st); const G = D.G; D.TRAP_SLOTS.forEach(([c, r], i) => D.addDef(['wire', 'mine', 'ditch'][i % 3], c, r, i % 3 === 0 ? 2 : i % 3)); G.bunkerLv = 3; G.mods.wire = 3; G.mods.claymore = 1; G.wave = 4; G.next = D.buildWave(5); D.startWave(); for (let i = 0; i < 1500; i++) { D.update(1 / 60); if (i % 25 === 0) D.draw(); } }""", st)
        await J(page, "() => __DB.choisirStyle('realiste')"); await sans_erreur(err, 'pieges')

async def t_bastion():
    """Bastion V5.3 : stades, dégâts et nuits visibles, effacés par une réparation ; dessiné sans erreur avec ses modules dans les trois styles, de près et de loin."""
    async with page_jeu() as (page, err):
        r = await J(page, r"""() => { const D = __DB; D.META.guide = 1; D.newGame(null, 'normal'); D.draw(); const G = D.G;
            const px = c => c.getContext('2d').getImageData(0, 0, c.width, c.height).data, ecart = (a, b) => { const p = px(a), q = px(b); let n = 0; for (let i = 3; i < p.length; i += 4) if (Math.abs(p[i] - q[i]) > 40 || Math.abs(p[i - 1] - q[i - 1]) + Math.abs(p[i - 2] - q[i - 2]) + Math.abs(p[i - 3] - q[i - 3]) > 60) n++; return n / (p.length / 4); };
            const o = { dm: 1, nt: 1, ms: 0 }; for (const lv of [2, 3, 4]) { const f = (dm, nt) => { const t = performance.now(), q = D.fabBastion(lv, 2, { dm, nt, rk: lv === 4, fl: false }).c; q.getContext('2d').getImageData(0, 0, 1, 1); o.ms = Math.max(o.ms, performance.now() - t); return q; }; const a = f(0, 0), b = f(1, 0), c = f(2, 0); o.dm = Math.min(o.dm, ecart(a, b), ecart(b, c)); o.nt = Math.min(o.nt, ecart(a, f(0, 12))); }
            const M = D.bunkerMax(), E = [1, 0.7, 0.5, 0.3, 0.05].map(k => { G.hp = M * k; return D.etatBastion(); }); G.hp = M; E.push(D.etatBastion()); o.etats = E.join(''); return o; }""")
        ok(r['dm'] > 0.01 and r['nt'] > 0.0005, f"dégâts et nuits visibles à chaque stade [{r['dm']:.3f}, {r['nt']:.4f}]"); ok(r['etats'] == '001220', f"trois états selon les points de vie, réparation comprise {r['etats']}"); ok(r['ms'] < 400, f"peint en {r['ms']:.0f} ms au pire")
        for st in ['realiste', 'encre', 'thermique']:
            await J(page, r"""st => { const D = __DB; D.newGame(null, 'normal'); if (D.SET.style !== st) D.choisirStyle(st); const G = D.G; for (let lv = 0; lv < 5; lv++) for (const k of [1, 0.5, 0.2]) for (const n of [0, 1]) for (const z of [1, 2.5]) { G.bunkerLv = lv; G.hp = D.bunkerMax() * k; G.night = n; G.wave = lv * 7; G.mods = lv > 1 ? { wire: 2, claymore: 1, mg: lv > 2 ? 1 : 0, flame: lv > 2 ? 1 : 0, rockets: lv > 3 ? 1 : 0 } : {}; D.setZoom(z, 180, 260); D.draw(); D.draw(); } D.setZoom(1, 180, 260); }""", st)
        await J(page, "() => __DB.choisirStyle('realiste')"); await sans_erreur(err, 'bastion')

async def t_effets():
    """Explosions, feux, routes fermées, images des menus (V5.3) ; rien de coupé dans la barre du haut sur les petits téléphones."""
    async with page_jeu() as (page, err):
        r = await J(page, r"""() => { const D = __DB; D.META.guide = 1; D.newGame(null, 'normal'); const G = D.G; D.draw(); const moy = c => { const p = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0, r = 0; for (let i = 0; i < p.length; i += 4) if (p[i + 3] > 90) { n++; r += p[i] - p[i + 2]; } return [n / (p.length / 4), n ? r / n : 0]; };
            const V = [0, 1].map(v => [1, 5, 8, 13].map(f => moy(D.imgBoom(v, f)))); D.explodeFx(150, 200, 50); const n = G.booms.length, vie = G.booms[0].life, tard = G.parts.filter(p => p.kind === 'smoke').every(p => p.t < 0); for (let i = 0; i < 12; i++) { D.draw(); G.booms.forEach(b => { b.t += 0.08; }); } return { V, n, vie, tard, ico: ['muret', 'hesco', 'casemate', 'blinde', 'mWire', 'mClay', 'mMg', 'mFlame', 'mRock', 'arty', 'repair', 'superTir'].map(k => D.icon(k).length) }; }""")
        ok(all(v[1][0] > 0.05 and v[1][1] > 90 and v[2][1] < v[1][1] and v[3][1] < 40 for v in r['V']), f"explosion : boule de feu, puis fumée {[round(x[1]) for x in r['V'][0]]}"); ok(r['n'] == 1 and r['vie'] < 1.2 and r['tard'], 'une explosion dure moins de 1,2 s, sa fumée sort après la boule de feu'); ok(min(r['ico']) > 3000 and len(set(r['ico'])) == 12, 'douze images de menu distinctes')
        for st in ['encre', 'thermique', 'realiste']: await J(page, "st => { const D = __DB; D.choisirStyle(st); D.explodeFx(150, 200, 40, true); D.G.feux = [{ x: 100, y: 300, r: 20, t: 1, life: 9 }]; for (let i = 0; i < 10; i++) { D.draw(); D.G.booms.forEach(b => { b.t += 0.09; }); } D.G.feux = []; }", st)
        await sans_erreur(err, 'effets')
    for w, h in [(320, 568), (340, 600), (375, 667), (390, 760), (760, 390)]:
        async with page_jeu(w=w, h=h) as (page, err):
            t = await J(page, "() => [...document.querySelectorAll('.mode b, .mode small, .mode em, .quai b, .bas button')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent)")
            r = await J(page, """() => { const D = __DB; D.META.guide = 1; D.newGame(null, 'normal'); const G = D.G; G.money = 128450; G.wave = 24; G.bunkerLv = 4; G.hp = D.bunkerMax(); D.renderAll(); return ['hudWave', 'hudMoney', 'hpText', 'wSmall', 'wBig'].filter(id => { const e = document.getElementById(id); return e.scrollWidth > e.clientWidth + 1; }).concat(document.getElementById('hud').scrollWidth > document.getElementById('hud').clientWidth + 1 ? ['hud'] : []); }""")
            ok(not t and not r, f'{w} px : rien de coupé à l\'accueil ni en jeu {t} {r}')

async def t_sable():
    """Bac à sable : lancé et réglé au doigt, sans aucun effet sur la progression, reprise après une défaite, sauvegarde à part."""
    async with page_jeu(tactile=True) as (page, err):
        await bot(page); await J(page, "() => { __DB.META.guide = 1; __DB.META.nh = 1; __DB.META.alh = 1; __DB.newGame(null, 'normal'); __DB.G.wave = 6; __DB.saveGame(); __DB.act('quit', {}); }")
        avant = await J(page, "() => { __DB.recOf('carrefour', 'normal'); const m = JSON.parse(JSON.stringify(__DB.META)); delete m.pick; return JSON.stringify(m) + JSON.stringify(__DB.G.best); }")
        await page.tap('#overlay [data-act=sableInfo]'); await page.tap('#overlay [data-act=sable]'); await page.wait_for_timeout(250)
        ok(await J(page, "() => !!__DB.G.sand && __DB.G.panelOpen && __DB.G.money === 999999 && document.getElementById('hudWave').innerText === '0'"), "lancé depuis l'accueil, argent illimité, pas de « /25 »")
        await page.tap('#panel [data-act=sWave][data-v="5"]'); await page.tap('#panel [data-act=sWave][data-v="5"]'); await page.tap('#panel [data-act=sTree]'); await page.wait_for_timeout(100)
        ok(await J(page, "() => __DB.G.wave === 10 && Object.keys(__DB.DEF).every(k => __DB.G.unlocked[k]) && __DB.G.bunkerLv === 4"), 'vague 11 choisie, tout débloqué')
        n0 = await J(page, "() => __DB.G.next.length"); await page.tap('#panel [data-act=sAdd][data-t=boss]'); await page.tap('#panel [data-act=sAdd][data-t=runner]'); await page.wait_for_timeout(80)
        r = await J(page, "() => { const D = __DB, G = D.G; return [G.next.length, G.next.filter(z => z.x && z.type === 'boss').length]; }"); ok(r[1] == 1 and r[0] >= n0, f'une Abomination et dix Coureurs ajoutés {n0} -> {r[0]}')
        await page.tap('#panel [data-act=sSet][data-k=m][data-v=orage]'); await page.tap('#panel [data-act=sSet][data-k=k][data-v="3"]'); await page.wait_for_timeout(80)
        r = await J(page, "() => { const D = __DB, G = D.G, b3 = D.hordeBudget(11); G.sand.k = 1; const b1 = D.hordeBudget(11); G.sand.k = 3; return [D.nightOf(11).meteo, D.nightOf(12).meteo, Math.round(b3 / b1 * 10) / 10]; }"); ok(r == ['orage', 'orage', 3], f'météo et résistance réglées {r}')
        await page.tap('#panel [data-act=sSet][data-k=base][data-v="0"]'); await page.wait_for_timeout(60); ok(await J(page, "() => __DB.G.next.length") == 11, 'horde coupée : seulement les ajouts')
        r = await J(page, "() => { const D = __DB; D.act('sSet', { k: 'base', v: '1' }); D.act('sSet', { k: 'routes', v: '1' }); const a = D.openPaths(30).length; D.act('sSet', { k: 'routes', v: '3' }); const b = D.openPaths(1).length; D.act('sSet', { k: 'routes', v: '0' }); return [a, b, D.openPaths(1).length, D.openPaths(9).length]; }"); ok(r == [1, 3, 1, 3], f'nombre de routes {r}')
        await J(page, "() => { JOUEUR.acheter('equilibre'); __DB.act('sSet', { k: 'k', v: '1' }); __DB.act('closeSheet', {}); }"); await page.tap('#btnWave'); await page.wait_for_timeout(250); await page.tap('#sandBtn'); await page.wait_for_timeout(200)
        q = await J(page, "() => __DB.G.waveCount"); await page.tap('#panel [data-act=sAdd][data-t=brute]'); await page.wait_for_timeout(120); ok(await J(page, "() => __DB.G.waveCount") == q + 1, "une Brute lâchée en plein assaut")
        r = await J(page, "() => { const D = __DB, G = D.G; G.sand.inv = 1; const h = G.hp; D.bunkerHit(500, null); const a = G.hp === h; G.sand.inv = 0; D.act('sVide', {}); for (let i = 0; i < 90 && G.mode === 'wave'; i++) D.update(1 / 60); return [a, G.mode, G.al, G.insRun]; }"); ok(r == [True, 'build', 0, 0], f'bastion invincible, carte vidée {r}')
        r = await J(page, "() => { const D = __DB, G = D.G, w = G.wave; G.draft = null; D.startWave(); D.update(1 / 60); G.hp = 1; D.bunkerHit(9999, G.zombies[0] || null); return [G.mode, w]; }"); await page.wait_for_timeout(1100)
        ok(r[0] == 'over' and 'Bac à sable' in await J(page, "() => document.getElementById('overlay').innerText"), 'défaite sans conséquence')
        await page.tap('#overlay [data-act=sBack]:not([data-inv])'); await page.wait_for_timeout(200); ok(await J(page, "() => __DB.G.mode === 'build' && __DB.G.wave") == r[1] and await J(page, "() => __DB.G.hp === __DB.bunkerMax()"), "reprise à l'aube, bastion réparé")
        apres = await J(page, "() => { const m = JSON.parse(JSON.stringify(__DB.META)); delete m.pick; return JSON.stringify(m) + JSON.stringify(__DB.G.best); }"); ok(avant == apres, 'ni insignes, ni records, ni bestiaire, ni défis')
        await page.reload(); await page.wait_for_timeout(300); s = await J(page, "() => __DB.allSaves().map(x => x.k).sort()"); ok(s == ['libre', 'sable'], f'la partie libre est toujours là {s}')
        r = await J(page, "() => { const D = __DB; D.act('continue', { slot: 'sable' }); return [!!D.G.sand, D.G.sand.m, D.G.money, D.nightOf(20).meteo]; }"); ok(r == [True, 'orage', 999999, 'orage'], 'réglages repris avec la partie')
        await sans_erreur(err, 'sable')

async def t_menu():
    """Un bouton « menu principal » dans toutes les fenêtres : écrans, feuilles du jeu, arbre."""
    async with page_jeu(tactile=True) as (page, err):
        await J(page, "() => { __DB.META.guide = 1; __DB.META.nh = 1; __DB.META.camp = { m1: { stars: 1 } }; }")
        rates = []
        for k in ['diff', 'camp', 'brief', 'daily', 'hq', 'goals', 'best', 'aide', 'reglages', 'prog', 'inst', 'sableInfo', 'proto', 'gerant', 'top']:
            await J(page, "k => k === 'top' ? __DB.act('top', {}) : __DB.showOverlay(k)", k); await page.wait_for_timeout(40)
            if await page.locator('#overlay .coins [data-act=maison]').count() != 1: rates.append(k + ' sans bouton'); continue
            await J(page, "() => { document.querySelector('#overlay .ov').scrollTop = 9999; }"); await page.tap('#overlay .coins [data-act=maison]'); await page.wait_for_timeout(40)
            if not await J(page, "() => __DB.G.mode === 'title' && document.getElementById('overlay').classList.contains('titre')"): rates.append(k)
        ok(not rates, f'quinze écrans du menu {rates}')
        rates = []
        for nom, js in [('pause', "D.act('menu', {})"), ('ravitaillement', "G.wave = 3; G.draftsDue = 1; D.makeDraft(false); D.showOverlay('draft')"), ('défaite', "G.wave = 4; G.mode = 'over'; D.showOverlay('over')"), ('victoire', "G.wave = 25; G.won = true; D.showOverlay('victory')"), ('réglages en jeu', "D.act('menu', {}); D.act('reglages', {})"),
                        ('bastion', "G.tab = 'bastion'; G.panelOpen = true; D.renderAll()"), ('bilan', "G.tab = 'report'; G.panelOpen = true; D.renderAll()"), ('arbre', "D.act('openTree', {})")]:
            await J(page, "js => { const D = __DB; D.newGame(null, 'normal'); const G = D.G; (0, eval)('(D, G) => { ' + js + ' }')(D, G); }", js); await page.wait_for_timeout(350)
            b = page.locator('[data-act=maison]:visible'); n = await b.count()
            if n < 1: rates.append(nom + ' sans bouton'); continue
            await b.first.tap(); await page.wait_for_timeout(120)
            if not await J(page, "() => __DB.G.mode === 'title'"): rates.append(nom)
        ok(not rates, f'huit fenêtres en partie {rates}')
        await J(page, "() => { const D = __DB; D.newGame(null, 'normal'); D.G.unlocked.mgnest = true; D.buildAt('mgnest', 4, 2); D.startWave(); D.G.tab = 'bastion'; D.G.panelOpen = true; D.renderAll(); }"); await page.wait_for_timeout(350)
        await page.tap('#panel [data-act=maison]'); await page.wait_for_timeout(80); a = await J(page, "() => __DB.G.mode"); await page.tap('#panel [data-act=maison]'); await page.wait_for_timeout(120); b = await J(page, "() => __DB.G.mode")
        ok([a, b] == ['wave', 'title'], f"en plein assaut : un second appui confirme {[a, b]}"); ok(await J(page, "() => { __DB.act('continue', { slot: 'libre' }); return [__DB.G.wave, __DB.G.defs.length].join(); }") == '0,1', 'partie gardée, à reprendre depuis l\'aube')
        await sans_erreur(err, 'menu')

async def t_accueil():
    """Accueil : un bandeau par mode, le bon écran derrière chacun, parties en cours signalées et reprises ; rien de coupé, du petit téléphone à la tablette."""
    async with page_jeu(w=390, h=700, tactile=True) as (page, err):
        r = await J(page, "() => [document.querySelector('#overlay .go').textContent.includes('Commencer'), [...document.querySelectorAll('.mode b')].map(e => e.textContent), document.querySelector('.mode.camp em').textContent, document.querySelectorAll('.mode em.vif').length]"); ok(r == [True, ['Campagne', 'Partie libre', 'Défi du jour', 'Bac à sable'], 'Pour débuter', 0], f'nouveau joueur : quatre modes, et par où commencer {r}')
        vus = []
        for k, titre in [('camp', 'Apocalypse'), ('libre', 'Partie libre'), ('jour', 'Défi du'), ('sable', 'Bac à sable')]:
            await page.tap('.mode.' + k); vus.append(titre in await J(page, "() => document.querySelector('#overlay h2').textContent")); await page.tap('#overlay [data-act=back]')
        for a, titre in [('top', 'Classement'), ('hq', 'Quartier général'), ('goals', 'Succès'), ('best', 'Bestiaire')]: await page.tap(f'.quai [data-act={a}]'); vus.append(titre in await J(page, "() => document.querySelector('#overlay h2').textContent")); await page.tap('#overlay [data-act=back]')
        await page.tap('.bas [data-act=proto]'); vus.append(await J(page, "() => [...document.querySelectorAll('a.proto')].map(a => a.getAttribute('href')).join()") == 'labo.html,vr.html'); ok(all(vus), f'chaque bandeau et chaque bouton ouvre le bon écran {vus}')
        await J(page, "() => { const D = __DB; D.META.guide = 1; D.newGame(null, 'normal', { sand: { or: 1 } }); D.G.wave = 9; D.saveGame(); D.newGame(null, 'facile', { map: 'poste' }); D.G.wave = 17; D.saveGame(); D.act('quit', {}); }")
        r = await J(page, "() => [document.querySelector('#overlay .go small').textContent, ...['camp', 'libre', 'jour', 'sable'].map(k => (document.querySelector('.mode.' + k + ' em') || {}).textContent || '')]"); ok('vague 18' in r[0] and r[2] == 'En cours, vague 18' and r[4] == 'En cours, vague 10' and not r[3], f'parties en cours signalées sur leur mode {r}')
        await page.tap('.mode.sable'); await page.tap('#overlay [data-act=continue]'); a = await J(page, "() => [__DB.G.wave, !!__DB.G.sand]"); await J(page, "() => __DB.act('quit', {})"); await page.tap('.mode.libre'); r = await J(page, "() => document.querySelector('#overlay .rec.warn').textContent"); await page.tap('#overlay [data-act=pickM][data-m=raffinerie]'); await page.tap('#overlay [data-act=continue]'); b = await J(page, "() => [__DB.G.wave, __DB.G.diff, __DB.G.map]"); ok(a == [9, True] and b == [17, 'facile', 'poste'] and 'remplacera' in r, f'reprendre depuis le mode {a} {b}')
        await J(page, "() => __DB.act('quit', {})"); await page.tap('.mode.sable'); await page.tap('#overlay [data-act=pickM][data-m=raffinerie]'); await page.tap('#overlay [data-act=sable]'); ok(await J(page, "() => __DB.G.map === 'raffinerie' && !!__DB.G.sand && __DB.G.wave === 0"), 'bac à sable neuf sur la carte choisie'); await sans_erreur(err, 'accueil')
    for w, h in [(320, 560), (340, 600), (375, 620), (390, 760), (430, 860), (740, 360), (820, 1100)]:
        async with page_jeu(w=w, h=h) as (page, err):
            r = await J(page, """() => { const D = __DB; D.META.guide = 1; D.META.ins = 99999; D.newGame(null, 'normal', { sand: { or: 1 } }); D.G.wave = 188; D.saveGame(); D.newGame(null, 'normal', { daily: new Date().toLocaleDateString('sv-SE') }); D.G.wave = 123; D.saveGame(); D.newGame(null, 'cauchemar', { map: '#WHISKEY-874' }); D.G.wave = 117; D.saveGame(); D.act('quit', {}); const o = document.getElementById('overlay'), c = [...o.querySelectorAll('.mode b, .mode small, .mode em, .quai b, .quai i, .bas button')].filter(e => e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline').map(e => e.textContent), b = [...o.querySelectorAll('.mode')].map(e => e.getBoundingClientRect()); const sous = [...o.querySelectorAll('.mode')].filter(m => { const e = m.querySelector('em'); if (!e) return false; const E = e.getBoundingClientRect(), g = document.createRange(); g.selectNodeContents(m.querySelector('small')); return [...g.getClientRects()].some(q => q.width > 2 && q.right > E.left + 1 && q.bottom > E.top + 2 && q.top < E.bottom - 2); }).map(m => m.className); return [o.scrollHeight - o.clientHeight, c, b.every(q => q.left >= 0 && q.right <= innerWidth), sous]; }"""); ok((r[0] <= 0 or h < 600) and not r[1] and r[2] and not r[3], f'{w} x {h} : tout tient {r}')

async def t_classement():
    """Classement : rien n'est envoyé sans pseudo ; saisie au doigt, place, insulte refusée, panne puis envoi différé, changement, retrait, gérant ; ni missions ni bac à sable."""
    srv = subprocess.Popen(['node', os.path.join(RACINE, 'tests', 'serveur_local.js'), '8811'], stdout=subprocess.PIPE); srv.stdout.readline(); U = 'http://127.0.0.1:8811/api/scores'
    lire = lambda q: json.loads(urllib.request.urlopen(U + '?' + q).read()); essai = lambda k: urllib.request.urlopen(U + '?essai=' + k).read()
    FIN = "(v) => { const D = __DB; D.META.guide = 1; D.META.nh = 1; D.META.svh = 1; D.newGame(null, 'normal'); const G = D.G; G.wave = v; G.tues = D.attendus(v) - 11; G.mode = 'wave'; G.hp = 1; D.bunkerHit(1e9, null); }"
    try:
        t = open(os.path.join(RACINE, 'index.html'), encoding='utf-8').read(); ok("const SC_URL = 'https://dernier-bastion-scores.vercel.app/api/scores';" in t, 'adresse du service dans le jeu publié')
        async with page_jeu(w=390, h=760, tactile=True, scores=U) as (page, err):
            vus = []; page.on('request', lambda q: vus.append(q.method) if q.url.startswith(U) else None);
            r = await J(page, """() => { const D = __DB, tous = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ._!?'-ÉÈÊËÀÂÄÇÎÏÔÖÙÛÜÑŒ"; const d = document.createElement('div'); d.innerHTML = D.pix('<img src=x onerror=alert(1)>') + D.pix('Ж<b>'); return [D.pix(tous).startsWith('<svg'), D.pix('É') !== D.pix('E'), D.pix('Ж').includes('pixt'), d.querySelectorAll('img, b').length, D.scPropre('  zoé<b> du 75 '), D.scPropre('***')]; }"""); ok(r == [True, True, True, 0, 'ZOÉB DU 75', ''], f'caractères à points, et aucun code dans un pseudo {r}')
            r = await J(page, "() => { const D = __DB, o = []; for (const q of [{ sand: { or: 1 } }, { mission: { id: 'm1' } }, {}, { daily: '2027-01-01' }]) { D.newGame(null, 'facile', q); o.push(D.scTab()); } return o; }"); ok(r == [None, None, 'facile', 'j-2027-01-01'], f'ni bac à sable, ni mission {r}')
            await J(page, "() => { const D = __DB; D.META.guide = 1; D.newGame(null, 'cauchemar'); const G = D.G; G.mode = 'wave'; G.hp = 1; D.bunkerHit(1e9, null); }"); await page.wait_for_timeout(1300); r = await J(page, "() => [document.querySelector('#overlay h2').textContent, document.querySelectorAll('#overlay .tube').length]"); ok(r == ['Le bastion est tombé', 0], f'perdu à la première vague : aucun score à inscrire {r}')
            # première fin de partie : rien ne part avant le pseudo
            await J(page, FIN, 12); await page.wait_for_timeout(1300); n0 = len(vus); vide = await J(page, "() => [!!document.getElementById('scTxt'), __DB.SC().l.normal[0].slice(0, 3)]"); ok(n0 == 0 and vide[0] and vide[1][1] == 12, f'sans pseudo, aucun envoi ; score gardé sur le téléphone {n0} {vide}')
            await page.tap('.tube .nom'); await page.keyboard.type('c0nnard'); await page.tap('[data-act=scOk]'); await page.wait_for_timeout(500); r = await J(page, "() => [__DB.SC().n, (document.getElementById('scMsg') || {}).textContent || '', !!document.getElementById('scTxt')]"); ok(r[0] == '' and "n'est pas accepté" in r[1] and r[2] and lire('b=normal')['n'] == 0, f'insulte refusée, avec la raison et de quoi corriger {r}')
            await page.tap('.tube .nom'); await page.keyboard.type('zoé'); a = await J(page, "() => document.querySelector('#scVue svg').getAttribute('aria-label')"); await page.keyboard.press('Enter'); await page.wait_for_timeout(700)
            r = await J(page, "() => [document.querySelector('.tube li.moi .ps svg').getAttribute('aria-label'), document.querySelector('.tube li.moi .ra svg').getAttribute('aria-label'), document.getElementById('scCorps').textContent.includes('premier')]"); d = lire('b=normal'); ok(a == 'ZOÉ_______' and r == ['ZOÉ', '1', True] and d['top'][0][:3] == [1, 'ZOÉ', 12], f'pseudo saisi au doigt, en tête du tableau {a} {r} {d}')
            await page.tap('#overlay [data-act=back]'); await page.wait_for_timeout(100); RG = "() => [document.querySelectorAll('#scRang li').length, ...['ra', 'ps', 'vg'].map(c => document.querySelector('#scRang li.moi .' + c + ' svg').getAttribute('aria-label'))]"; r = await J(page, RG); ok(r == [4, '1', 'ZOÉ', '12'], f'les premiers et sa ligne en fin de partie {r}')
            # plus bas : le meilleur reste ; plus haut pendant une panne : gardé, puis envoyé au retour du réseau
            await J(page, FIN, 8); await page.wait_for_timeout(1500); r = await J(page, RG); ok(r == [4, '1', 'ZOÉ', '12'] and lire('b=normal')['top'][0][2] == 12, f'un score plus bas ne change rien {r}')
            essai('panne'); await J(page, FIN, 15); await page.wait_for_timeout(1400); await page.tap('#overlay [data-act=top]'); await page.wait_for_timeout(500); r = await J(page, "() => [Object.keys(__DB.SC().q), document.getElementById('scCorps').textContent.includes('partira')]"); essai('ok'); await J(page, "() => window.dispatchEvent(new Event('online'))"); await page.wait_for_timeout(600); ok(r == [['normal|ZOÉ'], True] and lire('b=normal')['top'][0][2] == 15 and await J(page, "() => Object.keys(__DB.SC().q).length") == 0, f'panne : score gardé, puis envoyé {r}')
            # jeu fermé hors connexion, rouvert le lendemain : le score part à l'ouverture
            await J(page, "() => { const D = __DB; D.scFile('normal', 16, D.attendus(16)); D.newGame(null, 'normal'); D.G.wave = 1; D.scNoter(); }"); await page.reload(); await page.wait_for_timeout(900)
            ok(lire('b=normal')['top'][0][1:3] == ['ZOÉ', 16] and await J(page, "() => Object.keys(__DB.SC().q).length") == 0, "score en attente envoyé à l'ouverture du jeu")
            # partie quittée en route : le score de la dernière aube part en revenant à l'accueil
            await J(page, "() => { const D = __DB; D.newGame(null, 'cauchemar'); const G = D.G; G.wave = 5; G.tues = D.attendus(5); D.scNoter(); D.act('quit', {}); }"); await page.wait_for_timeout(500); ok(lire('b=cauchemar')['top'][0][1:3] == ['ZOÉ', 5], 'partie quittée : score envoyé au retour à l\'accueil')
            r = await J(page, "() => { const D = __DB; D.newGame(null, 'normal'); D.G.wave = 9; D.G.tues = 512; D.G.rid = 'abc'; D.saveGame(); const s = D.readSave('libre'); D.newGame(s); const a = [D.G.tues, D.G.rid]; delete s.tues; delete s.rid; D.newGame(s); return [...a, D.G.tues === D.attendus(9)]; }"); ok(r == [512, 'abc', True], f'compteur gardé dans la sauvegarde, estimé pour une ancienne {r}')
            # changer de pseudo, hier, se retirer
            await J(page, "() => { __DB.act('quit', {}); __DB.act('top', { b: 'normal' }); }"); await page.wait_for_timeout(500); await page.tap('#overlay [data-act=scNom]'); await page.fill('#scTxt', 'ZED 9'); await page.tap('[data-act=scOk]'); await page.wait_for_timeout(500); ok(await J(page, "() => __DB.SC().n") == 'ZED 9', 'pseudo changé')
            await page.tap('#overlay [data-act=topTab]:first-child'); await page.wait_for_timeout(300); await page.tap('.sct .lien'); await page.wait_for_timeout(400); ok(await J(page, "() => document.querySelector('.tube .cv svg').getAttribute('aria-label')") == 'AUCUN SCORE', 'tableau de la veille')
            await J(page, "() => { __DB.SC().n = 'ZOÉ'; __DB.act('topTab', { b: 'normal' }); }"); await page.wait_for_timeout(400); essai('panne'); await page.tap('#overlay [data-act=scRetrait]'); await page.tap('#overlay [data-act=scRetrait]'); await page.wait_for_timeout(600); p0 = await J(page, "() => __DB.SC().n"); essai('ok'); await J(page, "() => { Object.keys(__DB.SCR).forEach(k => delete __DB.SCR[k]); __DB.act('topTab', { b: 'normal' }); }"); await page.wait_for_timeout(400)
            await page.tap('#overlay [data-act=scRetrait]'); m = lire('b=normal')['n']; await page.tap('#overlay [data-act=scRetrait]'); await page.wait_for_timeout(700); ok(p0 == 'ZOÉ' and m == 1 and lire('b=normal')['n'] == 0 and lire('b=cauchemar')['n'] == 0 and await J(page, "() => __DB.SC().n") == '', 'retrait en deux appuis, sur tous les tableaux ; en panne, le pseudo reste')
            # plus loin que le dixième : ses voisins, avec des points seulement s'il manque quelqu'un entre les deux
            for i in range(13): urllib.request.urlopen(urllib.request.Request(U, data=json.dumps({'b': 'facile', 'n': f'J{i}', 'i': f'loin{1000 + i}', 'v': 30 - 2 * i, 'k': await J(page, "v => __DB.attendus(v)", 30 - 2 * i)}).encode(), headers={'x-forwarded-for': f'10.6.0.{i}'})).read()
            vu = []
            for n, v in [('PROCHE', 9), ('LOIN', 7)]:
                await J(page, "([n, v]) => { const D = __DB; Object.keys(D.SCR).forEach(k => delete D.SCR[k]); D.SC().n = n; D.scFile('facile', v, D.attendus(v)); D.act('top', { b: 'facile' }); }", [n, v]); await page.wait_for_timeout(700)
                vu.append(await J(page, "() => [document.querySelectorAll('#scCorps li:not(.te):not(.pts)').length, document.querySelectorAll('#scCorps li.pts').length, document.querySelector('#scCorps li.moi .ra svg').getAttribute('aria-label')]")); await J(page, "() => { const D = __DB; D.SC().n = ''; D.SC().q = {}; }")
            ok(vu == [[13, 0, '12'], [13, 1, '14']], f'au-delà du dixième : sa place et ses voisins {vu}')
            # gérant : cinq appuis sur le titre, la clé, une ligne effacée en deux appuis
            for i, n in enumerate(['ANNA', 'INTRUS', 'BOB']): urllib.request.urlopen(urllib.request.Request(U, data=json.dumps({'b': 'normal', 'n': n, 'i': f'autre{1000 + i}', 'v': 20 - i, 'k': await J(page, "v => __DB.attendus(v)", 20 - i)}).encode(), headers={'x-forwarded-for': f'10.5.0.{i}'})).read()
            await J(page, "() => __DB.act('topTab', { b: 'normal' })"); await page.wait_for_timeout(300)
            for _ in range(5): await page.tap('#overlay h2')
            await page.fill('#gerCle', 'fausse'); await page.tap('[data-act=gerOk]'); await page.wait_for_timeout(300); a = await J(page, "() => !!__DB.GERANT"); await page.fill('#gerCle', 'gerant-essai'); await page.tap('[data-act=gerOk]'); await page.wait_for_timeout(500); n = await page.locator('[data-act=scEffacer]').count()
            await page.locator('[data-act=scEffacer]').nth(1).tap(); await page.locator('[data-act=scEffacer]').nth(1).tap(); await page.wait_for_timeout(600); ok(not a and n == 3 and [x[1] for x in lire('b=normal')['top']] == ['ANNA', 'BOB'], f'gérant : mauvaise clé refusée, intrus effacé {a} {n}')
            await sans_erreur([e for e in err if 'status of 400' not in e and 'status of 403' not in e and 'status of 503' not in e], 'classement')
        # sans service : le tableau du téléphone suffit
        async with page_jeu(w=390, h=760, tactile=True) as (page, err):
            await J(page, FIN, 6); await page.wait_for_timeout(1300); await page.fill('#scTxt', 'solo'); await page.tap('[data-act=scOk]'); await page.wait_for_timeout(300)
            r = await J(page, "() => [__DB.scUrl(), document.querySelector('.tube li.moi .ps svg').getAttribute('aria-label')]"); ok(r == ['', 'SOLO'], f'sans service, scores du téléphone {r}'); await sans_erreur(err, 'classement local')
    finally: srv.terminate()

async def t_memoire():
    """Mémoire des images : plafond tenu sans compter sur le navigateur, images effacées repeintes, erreurs de dessin sans conséquence, menus toujours utilisables."""
    SUIVI = "(() => { const T = []; const o = Document.prototype.createElement; Document.prototype.createElement = function (n, ...a) { const e = o.call(this, n, ...a); if (String(n).toLowerCase() === 'canvas') T.push(e); return e; }; window.__T = T; window.__MO = () => { let s = 0; for (const c of T) s += c.width * c.height * 4; const v = document.getElementById('cv'); return Math.round((s + v.width * v.height * 4) / 1048576); }; window.__REFUS = false; const g = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (...a) { return window.__REFUS && !this.__ok ? null : (this.__ok = 1, g.apply(this, a)); }; })();"
    FRAMES = "(n) => { let t = performance.now(); for (let i = 0; i < n; i++) { t += 17; __DB.frame(t); } }"; FOND = "() => { const c = document.getElementById('cv'), g = document.createElement('canvas').getContext('2d'); g.canvas.width = 40; g.canvas.height = 70; g.drawImage(c, 0, 0, 40, 70); const d = g.getImageData(0, 0, 40, 70).data; let a = 0, q = 0; for (let i = 0; i < d.length; i += 4) { const l = d[i] + d[i + 1] + d[i + 2]; a += l; q += l * l; } const n = d.length / 4; return [Math.round(a / n), Math.round(Math.sqrt(q / n - (a / n) * (a / n)))]; }"
    async with page_jeu(w=393, h=700, dpr=3, tactile=True, avant=SUIVI) as (page, err):
        # aucune silhouette ne touche le bord de son image
        r = await J(page, """() => { const D = __DB, mal = []; window.requestAnimationFrame = () => 0; let n = 0; for (const t in D.ZLOOK) D.ZLOOK[t].forEach((_, v) => { for (let f = 0; f < 8; f++) { const s = D.zSprite(t, v, 1, f, 1), c = s.c, w = c.width, h = c.height, A = new Uint32Array(c.getContext('2d').getImageData(0, 0, w, h).data.buffer); n++; let b = 0; for (let x = 0; x < w; x++) b += (A[x] >>> 24 > 8) + (A[(h - 1) * w + x] >>> 24 > 8); for (let y = 0; y < h; y++) b += (A[y * w] >>> 24 > 8) + (A[y * w + w - 1] >>> 24 > 8); if (b) mal.push(t + v + '.' + f); } }); return [n, mal]; }"""); ok(r[0] > 150 and not r[1], f'{r[0]} silhouettes entières dans leur image {r[1][:4]}')
        # longue partie, zooms, cartes et styles : la somme des images jamais rendues reste sous le plafond
        pic = []
        for carte, z in [('carrefour', 1), ('carrefour', 2.3), ('raffinerie', 1.8), ('#TANGO-482', 2.5), ('poste', 1)]:
            await J(page, "([c, z]) => { const D = __DB; D.META.guide = 1; D.META.nh = 1; D.META.svh = 1; D.newGame(null, 'facile', { map: c }); const G = D.G; G.money = 99999; D.ops(false); ['mgnest', 'sniper', 'mortar', 'flamer', 'wire', 'mine', 'ditch', 'tesla'].forEach(k => { G.unlocked[k] = true; G.defTech[k] = 2; }); D.SLOTS.slice(0, 9).forEach((s, i) => D.addDef(['mgnest', 'sniper', 'mortar', 'flamer', 'tesla'][i % 5], s[0], s[1], i % 3)); D.TRAP_SLOTS.slice(0, 5).forEach((s, i) => D.addDef(['wire', 'mine', 'ditch'][i % 3], s[0], s[1], 1)); G.bunkerLv = 3; G.wave = 15; G.next = D.buildWave(16); D.startWave(); G.night = 1; D.setZoom(z, 150 + 90 * Math.random(), 300); }", [carte, z])
            for _ in range(7): await J(page, "(f) => { __DB.G.hp = 1e9; __DB.G.speed = 3; eval('(' + f + ')')(55); }", FRAMES); pic.append(await J(page, '() => __MO()'))
            await J(page, "() => __DB.icon('mgnest')")
        await J(page, "() => { __DB.choisirStyle('encre'); __DB.choisirStyle('realiste'); }"); await J(page, FRAMES, 40); pic.append(await J(page, '() => __MO()')); ok(max(pic) <= 150, f'mémoire au plus haut : {max(pic)} Mo (limite fixée à 150)')
        # le téléphone efface toutes les images : elles sont repeintes sans rien demander
        await J(page, "() => { __DB.setZoom(1, 0, 0); __DB.G.shake = 0; }"); await J(page, FRAMES, 30); a = await J(page, FOND); n0 = await J(page, '() => __DB.MEM.rep'); await J(page, "() => { __T.forEach(c => { if (c.width > 1) c.width = c.width; }); __DB.G.paused = true; }"); await J(page, '() => { __DB.TEM.t = 1e15; }'); await J(page, FRAMES, 2); b = await J(page, FOND); await J(page, '() => { __DB.TEM.t = 0; }'); await J(page, FRAMES, 90); c = await J(page, FOND); n1 = await J(page, '() => __DB.MEM.rep'); ok(b[1] < a[1] * 0.6 and n1 == n0 + 1 and abs(c[1] - a[1]) < a[1] * 0.25 and abs(c[0] - a[0]) < a[0] * 0.25, f'images effacées puis repeintes : relief {a[1]} -> {b[1]} -> {c[1]}')
        # le téléphone refuse toute nouvelle image : ni arrêt, ni menu bloqué
        await J(page, "() => { __DB.G.paused = false; __REFUS = true; }"); await J(page, FRAMES, 60); await J(page, "() => { __DB.setZoom(2.4, 200, 300); }"); await J(page, FRAMES, 60); t0 = await J(page, '() => __DB.G.time'); await J(page, FRAMES, 30); r = await J(page, "() => { const D = __DB; D.act('pauseMenu', {}); D.showOverlay('pause'); const o = [document.querySelectorAll('#overlay button').length]; D.showOverlay('hq'); o.push(document.querySelectorAll('#overlay button').length); D.showOverlay('title'); o.push(document.querySelectorAll('#overlay .mode').length); return o; }"); t1 = await J(page, '() => __DB.G.time'); ok(t1 > t0 and min(r) > 2, f'images refusées : la partie avance et les menus s\'ouvrent {r}')
        await J(page, "() => { __REFUS = false; __T.forEach(c => { c.__ok = 1; }); __DB.repeindre(); }"); await sans_erreur([e for e in err if 'Dernier Bastion, ' not in e], 'mémoire')
    async with page_jeu(w=393, h=700, tactile=True) as (page, err):
        # une erreur de dessin ou de calcul : signalée une fois, et le jeu continue
        r = await J(page, """async () => { const D = __DB; D.META.guide = 1; D.newGame(null, 'normal'); const G = D.G; G.wave = 6; G.next = D.buildWave(7); D.startWave(); let n = 0; const P = CanvasRenderingContext2D.prototype, v = P.drawImage, t0 = G.time; P.drawImage = function (...a) { if (++n % 9 === 0) throw new Error('essai'); return v.apply(this, a); }; await new Promise(f => setTimeout(f, 900)); const t1 = G.time; P.drawImage = v; await new Promise(f => setTimeout(f, 500)); return [t1 > t0, G.time > t1, D.PANNES.vu.size, n > 20]; }"""); ok(r[0] and r[1] and r[3] and len([e for e in err if 'essai' in e]) == r[2], f'erreurs de dessin : la partie continue, chaque erreur signalée une seule fois {r}')
        # doigt dont la fin de geste s'est perdue : le suivant repart de zéro
        r = await J(page, "() => { const D = __DB; D.act('quit', {}); D.newGame(null, 'normal'); D.G.unlocked.mgnest = true; const c = document.getElementById('cv'), R = c.getBoundingClientRect(), V = D.view(), s = D.SLOTS[3], x = R.left + V.bx + (s[0] * 40 + 20) * V.sc, y = R.top + V.by + D.PY(s[1] * 40 + 20) * V.sc, E = (t, id, p, x, y) => c.dispatchEvent(new PointerEvent(t, { pointerId: id, isPrimary: p, clientX: x, clientY: y, bubbles: true })); E('pointerdown', 1, true, 30, 300); E('pointerdown', 7, true, x, y); E('pointerup', 7, true, x, y); return !!D.G.slotMenu; }"); ok(r, 'un geste interrompu ne bloque plus les appuis suivants')
        r = await J(page, "() => { const D = __DB, c = document.getElementById('cv'), b = document.getElementById('btnSpeed'), v0 = D.G.speed, P = (e, n) => e.dispatchEvent(new PointerEvent(n, { pointerId: 3, isPrimary: true, clientX: 200, clientY: 300, bubbles: true })), K = () => b.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, detail: 1 })); P(c, 'pointerdown'); P(c, 'pointerup'); K(); const v1 = D.G.speed; P(b, 'pointerdown'); K(); const v2 = D.G.speed; P(c, 'pointerdown'); P(c, 'pointerup'); b.click(); return [v1 === v0, v2 !== v1, D.G.speed !== v2]; }"); ok(r == [True, True, True], f'clic fantôme après un appui sur la carte : ignoré {r}')
        # appareil lent : les effets lourds s'effacent, puis reviennent
        r = await J(page, "() => { const D = __DB; window.__QUALITE = 1; D.hideOverlay && D.hideOverlay(); D.FLU.q = 0; D.FLU.n = 0; for (let i = 0; i < 700; i++) D.fluidite(0.06); const a = [D.FLU.q, D.GFX.omb, D.GFX.fx]; D.G.mode = 'build'; for (let i = 0; i < 9000; i++) D.fluidite(0.0165); const b = [D.FLU.q, D.GFX.omb, D.GFX.fx]; window.__QUALITE = 0; return [a, b]; }"); ok(r == [[3, 0, 0], [0, 1, 1]], f'qualité ajustée à l\'appareil {r}')

async def t_defis():
    """Défis de campagne : tout ce qui n'est pas interdit peut s'acheter, la tour imposée est là dès la première nuit, et l'arbre d'une mission ne déteint pas sur la suivante."""
    TOUT = "([id, ch]) => { const D = __DB; D.META.guide = 1; D.newGame(null, 'normal', { mission: { id, ch } }); const G = D.G, M = D.MIS(id), or = G.money, pose = !ch || ch === 'genie' ? true : D.canPlace(M.arsenal, ...D.SLOTS[0]) && D.placeCost(M.arsenal) <= or, autres = ['mgnest', 'sniper', 'mortar', 'flamer'].filter(k => D.canPlace(k, ...D.SLOTS[0])); G.money = 1e9; let n; do { n = 0; D.TREE.forEach(x => { if (x.kind !== 'doct' && !D.hiddenNode(x) && D.nodeAvailable(x) && D.buyNode(x.id)) n++; }); } while (n); const reste = D.TREE.filter(x => x.kind !== 'doct' && !D.hiddenNode(x) && !G.ban.has(x.id) && !D.nodeLevel(x)).map(x => x.id); return [reste, pose, autres, D.TREE.filter(x => D.hiddenNode(x)).length, ['mgnest', 'sniper', 'mortar', 'flamer'].filter(k => D.canPlace(k, ...D.SLOTS[0]))]; }"
    vus = {}
    for id in ('m1', 'm2', 'm3'):
        for ch in (None, 'genie', 'arsenal'):
            async with page_jeu(w=390, h=760) as (page, err):
                r = await J(page, TOUT, [id, ch]); arme = {'m1': 'mgnest', 'm2': 'mortar', 'm3': 'sniper'}[id]; ok(not r[0] and r[1] and (not ch or (r[4] == ([] if ch == 'genie' else [arme]))) and (ch != 'arsenal' or r[2] == [arme]) and not err, f"{id} {ch or 'mission'} : rien d'impossible {r[:3]} {r[4]}"); vus[(id, ch)] = r[3]
    async with page_jeu(w=390, h=760) as (page, err):
        r = []
        for id in ('m1', 'm2', 'm3', 'm1'): r.append((await J(page, TOUT, [id, None]))[3])
        ok(r == [vus[('m1', None)], vus[('m2', None)], vus[('m3', None)], vus[('m1', None)]] and len(set(r)) == 3, f"missions enchaînées : chacune garde son propre arbre {r}")
        r = await J(page, """() => { const D = __DB, o = []; ['m1', 'm2', 'm3'].forEach(id => { D.act('quit', {}); D.newGame(null, 'normal', { mission: { id, ch: null } }); const G = D.G; G.money = 1e9; let n; do { n = 0; D.TREE.forEach(x => { if (x.kind !== 'doct' && D.nodeAvailable(x) && D.buyNode(x.id)) n++; }); } while (n); const a = D.TREE.filter(x => D.hiddenNode(x) && (x.kind === 'weapon' ? G.weapons[x.ref].owned : x.kind === 'def' ? G.unlocked[x.ref] : x.kind === 'bonus' ? G.bonus[x.ref] : x.kind === 'bunker' ? G.bunkerLv >= x.ref : x.kind === 'module' ? G.mods[x.ref] : 0)).length; o.push([a, G.bunkerLv]); }); return o; }"""); ok(r == [[0, 2], [0, 3], [0, 4]], f"ce qu'une mission cache ne s'achète nulle part {r}"); await sans_erreur(err, 'défis')

async def t_succes():
    """Succès : liste cohérente, parties passées reconnues sans avalanche de messages, chaque condition vérifiée, bac à sable exclu, cachés qui le restent, bulle qui ne bloque rien."""
    NEUF = "() => { const D = __DB, M = D.META; D.act('quit', {}); M.done = {}; M.stt = {}; M.ens = {}; M.kz = {}; M.sv = 0; M.camp = {}; M.cartes = {}; M.guide = 1; M.nh = 1; M.svh = 1; M.sc = null; }"
    async with page_jeu(w=390, h=760, tactile=True) as (page, err):
        r = await J(page, """() => { const D = __DB, G = D.GOALS, ids = G.map(g => g.id), vieux = { win_n: 10, win_c: 20, no_sniper: 12, no_repair: 12, boss_flame: 8, early10: 6, perfect8: 8, glock8: 6, menace3: 15, daily: 5, sv6: 8, sv25: 12 }; return [G.length, new Set(ids).size, new Set(G.map(g => g.n)).size, Object.keys(vieux).every(k => D.SUID[k] && D.SUID[k].ins === vieux[k]), G.filter(g => !g.n || !g.name || !(g.t > 0) || g.n.length > 26 || D.suMax(g) < 1 || D.suVal(g) < 0).map(g => g.id)]; }"""); ok(r == [58, 58, 58, True, []], f'58 succès, les douze anciens avec leur récompense {r}')
        # une progression ancienne : reconnue d'un coup, en un seul message
        await J(page, "() => { const D = __DB, M = D.META; M.guide = 1; M.done = { win_n: true, glock8: true }; M.camp = { m1: { stars: 3, genie: true }, m2: { stars: 1 }, m3: { stars: 2 } }; M.kz = { walker: 9000, runner: 900, crawler: 300, bloater: 200, armored: 200, spitter: 90, screamer: 20, brute: 9, boss: 12 }; M.sv = 26; M.ins = 40; localStorage.setItem('dernierBastion.meta.v1', JSON.stringify(M)); for (const k of Object.keys(localStorage)) if (/meta/i.test(k)) localStorage.setItem(k, JSON.stringify(M)); }"); await page.reload(); await page.wait_for_timeout(2400)
        r = await J(page, "() => { const M = __DB.META, e = document.getElementById('suBulle'); return [Object.keys(M.done).sort().join(' '), e.classList.contains('on'), e.textContent, __DB.BULLES.length, M.ins]; }"); att = 'boss10 camp1 camp3 especes genie1 glock8 morts1 morts2 sv1 sv25 win_n'; ok(r[0] == att and r[1] and '9 succès déjà obtenus' in r[2] and r[3] == 0 and r[4] == 40 + 1 + 3 + 3 + 1 + 1 + 3 + 3 + 1 + 12, f'progression ancienne reconnue en un seul message {r}')
        # conditions, une par une
        r = await J(page, "(neuf) => { eval('(' + neuf + ')')(); const D = __DB, M = D.META, o = {}; const J = (q, d) => { D.newGame(null, d || 'normal', q || {}); D.G.draft = null; return D.G; }, fait = id => !!M.done[id];" + """
          const tas = (G, n, pv) => { G.zombies = []; G.mode = 'wave'; G.queue = []; for (let i = 0; i < n; i++) { D.spawnZombie('walker', 0, 60); } const Z = G.zombies.filter(z => !z.dead); Z.forEach(z => { z.x = 200; z.y = 200; z.hp = pv || 1; z.armor = 0; }); return Z.length; };
          let G = J(); const n = tas(G, 24); D.explode(200, 200, 60, 999, 1, 0, true); o.domino24 = fait('domino'); G = J(); tas(G, 25); D.explode(200, 200, 60, 999, 1, 0, true); o.domino25 = fait('domino'); o.tas = n;
          G = J({ sand: { or: 1 } }); M.done = {}; tas(G, 40); D.explode(200, 200, 60, 999, 1, 0, true); D.succesAube(false); D.succesFin(); o.sable = Object.keys(M.done).length + Object.keys(M.stt).filter(k => M.stt[k]).length;
          G = J(); G.wave = 0; D.succesFin(); o.courte = fait('courte'); G = J(); G.wave = 24; D.succesFin(); o.aube25 = fait('aube25');
          G = J(); G.wave = 3; G.hp = D.bunkerMax() * 0.03; D.succesAube(false); o.fil = fait('fil');
          G = J(); G.wave = 25; G.won = true; G.chance = 1; D.addDef('mortar', ...D.SLOTS[0]); D.addDef('mortar', ...D.SLOTS[1]); D.succesAube(true); o.chance = fait('chance'); o.mono = fait('mono');
          M.done = {}; G = J(); G.wave = 25; G.won = true; D.addDef('mortar', ...D.SLOTS[0]); D.addDef('sniper', ...D.SLOTS[1]); D.succesAube(true); o.mono2 = fait('mono');
          M.done = {}; G = J(); D.SLOTS.slice(0, 8).forEach(s => D.addDef('mgnest', s[0], s[1], 2)); G.wave = 9; D.succesAube(false); o.niv3 = fait('niv3');
          ['realiste', 'encre', 'thermique'].forEach(s => { D.SET.style = s; D.succesAube(false); }); D.SET.style = 'realiste'; o.styles = fait('styles');
          G = J(); G.money = 1e9; G.unlocked.mgnest = true; let k; do { k = 0; D.TREE.forEach(x => { if (x.kind !== 'doct' && D.nodeAvailable(x) && D.buyNode(x.id)) k++; }); } while (k); o.arbre = fait('arbre') && fait('reac') && fait('armes12');
          G.money = 1e9; Object.keys(D.SPEC).forEach(t2 => Object.keys(D.SPEC[t2].v).forEach(k2 => { const d = { type: t2, lv: 2, c: 1, r: 1, x: 60, y: 60, spent: 0, no: 1 }; D.buySpec(d, k2); })); o.voies = fait('voies');
          const jobs = D.JOB_IDS; M.done = {}; G = J(); for (let i = 0; i < 25; i++) { G.sv = { s: 'abri', j: jobs[i % jobs.length], n: 'N' + i, x2: i === 3, j2: jobs[(i + 9) % jobs.length], n2: 'M' + i, q: {}, q2: {} }; G.wave = 5 + i; D.svArrive(true); } o.ange = fait('ange'); o.deux = fait('deux'); o.sv = M.sv; o.sv25 = fait('sv25'); jobs.forEach(j => D.ensPlus('metier', j)); D.succesVoir(); o.metiers = fait('metiers');
          for (let i = 1; i <= 10; i++) { G = J({ daily: '2027-02-' + String(i).padStart(2, '0') }); G.wave = 2; D.succesFin(); } o.daily10 = fait('daily10');
          return o; }""", NEUF); att = {'domino24': False, 'domino25': True, 'tas': 24, 'sable': 0, 'courte': True, 'aube25': True, 'fil': True, 'chance': True, 'mono': True, 'mono2': False, 'niv3': True, 'styles': True, 'arbre': True, 'voies': True, 'ange': True, 'deux': True, 'sv': 26, 'sv25': True, 'metiers': True, 'daily10': True}; ok(r == att, f'conditions vérifiées une par une {[(k, r.get(k), v) for k, v in att.items() if r.get(k) != v]}')
        r = await J(page, "() => { const D = __DB, M = D.META; M.done = {}; D.GOALS.filter(g => g.id !== 'tout').slice(1).forEach(g => { M.done[g.id] = 1; }); D.newGame(null, 'normal'); const a = !!M.done.tout; D.completeGoal('camp1'); return [a, !!M.done.tout, D.G.trk.suc]; }"); ok(r == [False, True, ['camp1', 'tout']], f'le dernier arrive quand tous les autres y sont {r}')
        await sans_erreur(err, 'succès')
    async with page_jeu(w=390, h=760, tactile=True) as (page, err):
        # bulle : visible par-dessus un menu, sans bloquer les appuis ; plusieurs d'un coup sont regroupées ; fin de partie ; sauvegarde
        await J(page, "() => { const D = __DB; D.META.guide = 1; D.META.nh = 1; D.META.svh = 1; D.newGame(null, 'normal'); ['domino', 'bombe', 'heros', 'arba', 'deux'].forEach(id => D.completeGoal(id)); D.saveGame(); }"); await page.wait_for_timeout(1000)
        r = await J(page, "() => { const e = document.getElementById('suBulle'), q = e.getBoundingClientRect(); return [e.classList.contains('on'), e.innerText.includes('Et 4 autres succès'), getComputedStyle(e).pointerEvents, q.left >= 0 && q.right <= innerWidth, (e.querySelector('img') || {}).src ? 1 : 0, __DB.readSave('libre').trk.suc.length]; }"); ok(r == [True, True, 'none', True, 1, 5], f'bulle regroupée, qui laisse passer les appuis {r}')
        await J(page, "() => { const D = __DB, G = D.G; G.wave = 12; G.mode = 'wave'; G.hp = 1; D.bunkerHit(1e9, null); }"); await page.wait_for_timeout(1300); ok(await J(page, "() => document.querySelectorAll('#overlay .su-p .su-m').length") >= 5, 'succès de la partie rappelés à la fin')
        r = [await J(page, "() => { const e = document.getElementById('suBulle'), a = e.classList.contains('haut'); __DB.newGame(null, 'normal'); return a; }")]; await page.wait_for_timeout(450)
        r += await J(page, "() => { const H = [...document.querySelectorAll('#hud, .hud, #top')].map(e => e.getBoundingClientRect().bottom).filter(v => v > 0 && v < 200); return [parseFloat(getComputedStyle(document.getElementById('suBulle')).top), Math.max(...H)]; }"); ok(r[0] is True and r[1] >= r[2] > 20, f'la bulle descend sous le bandeau quand la partie suivante commence {r}')
        # écran : cachés masqués, filtres, vignettes remplies
        await J(page, "() => { __DB.act('quit', {}); }"); await page.tap('.quai [data-act=goals]'); await page.wait_for_timeout(1500)
        r = await J(page, "() => { const o = document.getElementById('overlay'), T = o.innerText; return [__DB.GOALS.filter(g => g.cache && g.id !== 'tout' && !__DB.META.done[g.id] && T.includes(g.n)).length, /succès cachés/.test(T), o.querySelectorAll('.su-l').length, [...o.querySelectorAll('img[data-s]')].filter(i => !i.src.startsWith('data:image')).length]; }"); ok(r[0] == 0 and r[1] and r[2] > 50 and r[3] == 0, f'succès cachés masqués, toutes les vignettes dessinées {r}')
        r = []
        for k in ('ok', 'non', 'tous'): await J(page, "(k) => __DB.act('suFiltre', { k })", k); r.append(await J(page, "() => [...document.querySelectorAll('#overlay .su-l')].filter(e => e.classList.contains('ok')).length + '/' + document.querySelectorAll('#overlay .su-l').length"))
        n = await J(page, '() => Object.keys(__DB.META.done).length'); ok(r[0] == f'{n}/{n}' and r[1].startswith('0/') and r[2].startswith(f'{n}/'), f'filtres {r}'); await sans_erreur(err, 'bulle et écran')
    for w in (320, 340, 375, 430, 1366):
        async with page_jeu(w=w, h=720) as (page, err):
            await J(page, "() => { const D = __DB; D.GOALS.forEach((g, i) => { if (i % 2) D.META.done[g.id] = Date.now(); }); D.META.kz = { walker: 49999 }; D.showOverlay('goals'); }"); await page.wait_for_timeout(200)
            r = await J(page, "() => { const o = document.querySelector('#overlay .ov'); return [o.scrollWidth - o.clientWidth, [...o.querySelectorAll('.su-l b, .su-d, .su-r, .su-l small, .su-g span')].filter(e => e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline').map(e => e.textContent)]; }"); ok(r == [0, []], f'{w} px : tout tient {r}')

async def t_missions():
    async with page_jeu() as (page, err):
        await bot(page)
        for m in ['m1', 'm2', 'm3']:
            for ch in [None, 'genie', 'arsenal']:
                await J(page, "([m, ch]) => { __DB.newGame(null, 'normal', { mission: { id: m, ch } }); JOUEUR.acheter('equilibre'); JOUEUR.vague(); __DB.draw(); }", [m, ch])
        ok(await J(page, "() => __DB.G.mission.id === 'm3'"), 'trois missions et leurs défis démarrent')
        await J(page, "() => { __DB.newGame(null, 'normal', { mission: { id: 'm1', ch: null } }); const G = __DB.G; G.wave = 11; G.next = __DB.buildWave(12); __DB.startWave(); G.queue = []; G.zombies = []; __DB.update(1/60); }")
        await page.wait_for_timeout(1000)
        ok('Mission accomplie' in await J(page, "() => document.getElementById('overlay').innerText"), 'fin de mission affichée')
        await sans_erreur(err, 'missions')

async def t_carte_tactile():
    """Pincer, glisser, toucher une case une fois zoomé, revenir à la vue entière."""
    async with page_jeu(tactile=True) as (page, err):
        await J(page, "() => { __DB.newGame(null, 'normal'); __DB.G.money = 5000; __DB.renderAll(); }"); await page.wait_for_timeout(400)
        cdp = await page.ctx_jeu.new_cdp_session(page)
        async def t(k, pts): await cdp.send('Input.dispatchTouchEvent', {'type': k, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, (x, y) in enumerate(pts)]})
        await t('touchStart', [(170, 380), (230, 380)])
        for k in range(1, 9): await t('touchMove', [(170 - k * 7, 380), (230 + k * 7, 380)]); await page.wait_for_timeout(16)
        await t('touchEnd', []); await page.wait_for_timeout(150)
        z = await J(page, "() => __DB.zoom().z"); ok(z > 1.6, f'pincer : zoom x{z:.2f}')
        v1 = await J(page, "() => __DB.view()")
        await t('touchStart', [(200, 400)])
        for k in range(1, 9): await t('touchMove', [(200 + k * 6, 400 + k * 4)]); await page.wait_for_timeout(16)
        await t('touchEnd', []); v2 = await J(page, "() => __DB.view()")
        ok((v1['bx'], v1['by']) != (v2['bx'], v2['by']) and not await J(page, "() => !!__DB.G.slotMenu"), 'glisser déplace la carte sans ouvrir de menu')
        s = await J(page, "() => __DB.SLOTS.find(([c, r]) => { const v = __DB.view(), x = v.bx + (c*40+20)*v.sc, y = v.by + ((r*40+20)*0.8+50)*v.sc; return x > 60 && x < 330 && y > 150 && y < 520; })")
        x, y = await case(page, *s); await page.touchscreen.tap(x, y); await page.wait_for_timeout(200)
        ok(await J(page, "() => __DB.G.slotMenu && [__DB.G.slotMenu.c, __DB.G.slotMenu.r]") == s, 'appui juste une fois zoomé')
        await J(page, "() => { __DB.act('closeSlot', {}); }"); await page.tap('#zoomReset'); await page.wait_for_timeout(100)
        ok(await J(page, "() => __DB.zoom().z") == 1, 'vue entière')
        await sans_erreur(err, 'carte')

async def t_rescapes():
    """Rescapés : métiers et bonus réels, trajets sur vingt cartes, traversée au doigt, mort et retour, sauvegarde, missions sans rescapés."""
    async with page_jeu(w=390, h=760, tactile=True) as (page, err):
        await bot(page); await J(page, "() => { window.requestAnimationFrame = () => 0; __DB.META.guide = 1; __DB.META.nh = 1; __DB.newGame(null, 'normal'); }")
        r = await J(page, """() => { const D = __DB, G = D.G; const mauvais = []; D.JOB_IDS.forEach(j => { const J = D.JOBS[j]; const s = J.t(1); if (!s || /undefined|NaN/.test(s) || s.length > 92) mauvais.push(j + ' texte'); if (!J.r || !J.p || !J.q.kc) mauvais.push(j + ' fiche'); G.resc = []; D.majResc(); const a = JSON.stringify(D.RB); G.resc = [{ j, n: J.p, p: null }]; D.majResc(); if (JSON.stringify(D.RB) !== a) mauvais.push(j + ' agit sans poste'); G.resc[0].p = 'B'; D.majResc(); if ((JSON.stringify(D.RB) !== a) !== !D.SPE[j]) mauvais.push(j + ' au bastion'); });
          G.resc = []; D.majResc(); return [D.JOB_IDS.length, new Set(D.JOB_IDS.map(j => D.JOBS[j].p)).size, Object.keys(D.SPE).length, mauvais]; }"""); ok(r[0] == r[1] >= 28 and r[2] == 16 and not r[3], f"métiers : un bonus au bastion ou une spécialité sur une tour, jamais sans poste {r}")
        # au bastion, chaque métier d'appui change vraiment une règle du jeu
        r = await J(page, """() => { const D = __DB, G = D.G; G.unlocked = { mgnest: 1, sniper: 1, mortar: 1, flamer: 1, wire: 1, mine: 1, ditch: 1 }; G.bonus = { superTir: 1, arty: 1, repair: 1 }; G.mods.claymore = 1; G.hp = 1e9;
          const P = { armurier: () => D.ws('mp5').dmg, ferronnier: () => D.effL('wire', 0).slow, macon: () => D.bunkerMax(), architecte: () => D.RB.add.soin, pompier: () => D.RB.add.secours, carrossier: () => { G.hp = 1e6; D.bunkerHit(1000, null); return 1e6 - G.hp; }, electricienne: () => D.lampR(), radio: () => D.bonusCd('arty'), meteo: () => { G.projs = []; D.artyStrike(50, 50); const n = G.projs.length; G.projs = []; return n; }, comptable: () => D.RB.up.prime, ferrailleur: () => D.rewMult(10), epiciere: () => { G.money = 1000; D.spend(500); return G.money; }, instituteur: () => { D.makeDraft(false); const n = G.draft.length; G.draft = null; return n; }, facteur: () => D.RB.up.course, recycleuse: () => { G.mods.gene = 1; const q = D.enCap(); G.mods.gene = 0; return q; } };
          const L = D.JOB_IDS.filter(j => !D.SPE[j]), pareil = L.filter(j => { if (!P[j]) return true; G.resc = []; D.majResc(); const a = P[j](); G.resc = [{ j, n: 'X', p: 'B' }]; D.majResc(); return P[j]() === a; }); G.resc = []; D.majResc(); return [L.length, pareil]; }"""); ok(r == [15, []], f"chaque métier d'appui change une règle, une fois au bastion {r}")
        r = await J(page, """() => { const D = __DB, out = { cartes: 0, ko: [] }; const L = ['carrefour', 'poste', 'raffinerie']; for (let i = 0; i < 17; i++) L.push('#TEST-' + (100 + i * 37));
          L.forEach(c => { D.newGame(null, 'normal', { map: c }); const G = D.G; [2, 5, 11, 26].forEach(w => { const T = D.svDeux(w, D.seeded(c + w)); out.cartes++; if (!T.length) { out.ko.push([c, w, 'aucun']); return; } const bc = D.mapOf(c).bc, bx = bc[0] * 40 + 20, by = bc[1] * 40 + 20;
            T.forEach(t => { const f = t.pts[t.pts.length - 1]; if (f[0] !== bx || f[1] !== by + 24) out.ko.push([c, w, 'porte']); if (t.st.length < 1 || t.st.length > 5) out.ko.push([c, w, 'abris']); if (![1, 2, 3].includes(t.r)) out.ko.push([c, w, 'danger']);
              t.pts.slice(1).forEach(([x, y]) => { if (x < -1 || y < -1 || x > 361 || y > 521) out.ko.push([c, w, 'dehors']); }); t.st.forEach(i => { const [x, y] = t.pts[i]; if (D.SLOTS.some(([a, b]) => Math.abs(x - a * 40 - 20) < 17 && Math.abs(y - b * 40 - 20) < 17)) out.ko.push([c, w, 'abri sur une dalle']); if (D.openPaths(w).some(p => p.segs.some(s => { const q = Math.max(0, Math.min(s.len, (x - s.a.x) * s.dx + (y - s.a.y) * s.dy)); return Math.hypot(x - s.a.x - s.dx * q, y - s.a.y - s.dy * q) < 24; }))) out.ko.push([c, w, 'abri sur la route']); }); }); }); }); out.ko = out.ko.slice(0, 5); return out; }"""); ok(r['cartes'] == 80 and not r['ko'], f'trajets valables {r}')
        # l'appel du matin, le choix, puis la traversée au doigt
        r = await J(page, """() => { const D = __DB; D.newGame(null, 'normal', { map: 'carrefour' }); const G = D.G; G.money = 4000; JOUEUR.acheter('equilibre'); JOUEUR.guider('distrait'); JOUEUR.vague(); const N = G.svNext; D.renderAll(); const el = document.getElementById('radio'); return [G.wave, !!N, N && N.c.length, el.classList.contains('hide'), el.querySelectorAll('.svt').length, el.getBoundingClientRect().right <= 390]; }"""); ok(r == [1, True, 2, False, 2, True], f"appel radio à l'aube de la vague 1 {r}")
        await page.tap('#radio .svt:nth-child(2)'); await page.tap('#radio .svt:nth-child(2)'); r = await J(page, "() => [__DB.G.svNext.k, document.getElementById('radio').classList.contains('mini')]"); ok(r == [1, True], f'choisir puis réduire {r}')
        r = await J(page, """() => { const D = __DB, G = D.G, n = G.svNext.c[1].n; G.speed = 3; D.startWave(); for (let i = 0; i < 1200 && !(G.sv && G.sv.s === 'abri'); i++) { D.update(1 / 60); G.hp = 1e6; } G.zombies = []; D.svBouton(); const b = document.getElementById('svBtn').getBoundingClientRect(); return [G.sv.n === n, G.sv.s, b.width > 80, b.left >= 0 && b.right <= 390, document.getElementById('svBtn').textContent]; }"""); ok(r == [True, 'abri', True, True, 'COURS'], f'à couvert, bouton COURS {r}')
        await page.tap('#svBtn'); r = await J(page, "() => [__DB.G.sv.s, __DB.G.sv.i]"); ok(r == ['course', 1], f'le bouton la fait courir {r}')
        r = await J(page, """() => { const D = __DB, G = D.G, s = G.sv; for (let i = 0; i < 12; i++) D.update(1 / 60); D.spawnZombie('brute', 0); const z = G.zombies[G.zombies.length - 1]; z.x = s.x + 10; z.y = s.y; s.lib = 0; s.d = Math.max(s.d, 40); z.hp = z.maxHp = 1e7; let n = 0; while (s.s !== 'prise' && n++ < 30) { z.x = s.x + 8; z.y = s.y; z.lib = { fin: 0 }; D.update(1 / 60); } const a = s.s, pv = s.pv; for (let i = 0; i < 20; i++) D.update(1 / 60); const mordu = s.pv < pv, hp = z.hp; for (let k = 0; k < 3; k++) { D.svAgir(); G.time += 0.2; } return [a, mordu, z.hp < hp, z.dead || z.hp < 0.1 * z.maxHp, s.s]; }"""); ok(r == ['prise', True, True, True, 'course'], f'agrippée, trois tirs la libèrent {r}')
        r = await J(page, """() => { const D = __DB, G = D.G, n = G.sv.n, x0 = 2 + (G.sv.x2 ? 2 : 1); D.SLOTS.forEach(([c, r]) => { if (!G.defMap.has(c + ',' + r) && G.defs.length < 6) D.addDef('mgnest', c, r); }); D.equipages(); G.zombies = []; for (let i = 0; i < 60 * 90 && G.sv && G.mode === 'wave'; i++) { if (G.sv.s === 'abri') D.svAgir(); G.zombies = []; G.queue.length || (G.queue = [{ type: 'walker', path: 0, gap: 99 }]); G.spawnT = 9; D.update(1 / 60); } return [G.resc.length - x0, G.resc[2] && G.resc[2].n === n, G.sv, !!G.resc[2].p, D.META.sv]; }"""); ok(r[0] == 0 and r[1] and r[2] is None and r[3] and r[4] >= 1, f"à l'abri : un poste aussitôt {r}")
        r = await J(page, """() => { const D = __DB, G = D.G; while (G.mode === 'wave') { G.queue = []; G.zombies = []; D.update(1 / 60); } if (G.draft) D.pickCard(G.draft[0]); const a = [G.svW, JSON.stringify(G.resc)]; D.saveGame(); const s = D.readSave('libre'); D.newGame(s); return [a[0], D.G.svW === a[0], JSON.stringify(D.G.resc) === a[1], D.G.defs.filter(d => d.qui).length === D.G.resc.filter(r => r.p && r.p !== 'B').length]; }"""); ok(r[0] in (3, 4) and r[1:] == [True] * 3, f'sauvegarde et reprise : chacun à son poste {r}')
        # mort sans pénalité, puis retour dans la horde deux nuits plus tard
        r = await J(page, """() => { const D = __DB; let G = D.G; G.wave = 4; D.svPrevoir(true); const n = G.svNext.c[0].n, rb = JSON.stringify(D.RB); G.next = D.buildWave(5); D.startWave(); G.sv.s = 'prise'; G.sv.pv = 0.01; D.spawnZombie('walker', 0); const z = G.zombies[0]; z.x = G.sv.x; z.y = G.sv.y; const hp = G.hp; D.svTick(1 / 60); const mort = [G.sv, G.svMorts.map(m => m.n), G.hp === hp, rb === JSON.stringify(D.RB)]; const fin = () => { while (G.mode === 'wave') { G.queue = []; G.zombies = []; D.update(1 / 60); } if (G.draft) D.pickCard(G.draft[0]); }; fin(); D.startWave(); const n1 = G.queue.filter(q => q.rev).length; fin(); D.startWave(); const n2 = G.queue.filter(q => q.rev).length; fin(); D.startWave(); const n3 = G.queue.filter(q => q.rev).length; fin(); return [mort[0], mort[1][0] === n, mort[2], mort[3], n1, n2 === mort[1].length, n3]; }"""); ok(r == [None, True, True, True, 0, True, 0], f'mort sans pénalité, revenant une seule fois {r}')
        r = await J(page, """() => { const D = __DB, G = D.G; G.resc = [{ j: 'epiciere', n: 'Mireille', p: 'B' }]; D.majResc(); G.unlocked.mgnest = true; G.money = 1000; const [c, r] = D.SLOTS.find(([c, r]) => D.canPlace('mgnest', c, r)); D.buildAt('mgnest', c, r); const d = G.defMap.get(c + ',' + r); const a = [G.money > 800, G.money + D.sellValue(d)]; G.resc[0].p = null; D.equipages(); return [...a, G.money + D.sellValue(d)]; }"""); ok(r == [True, 1000, 1000], f"poser puis annuler ne rapporte rien, même en changeant l'épicière de poste {r}")
        r = await J(page, """() => { const D = __DB; D.newGame(null, 'normal', { mission: { id: 'm1', ch: null } }); const G = D.G; for (let i = 0; i < 3; i++) { JOUEUR.acheter('equilibre'); JOUEUR.vague(); } D.newGame(JSON.parse('{"v":6,"wave":9,"money":500,"bunkerLv":1,"hp":300,"mods":{},"weapons":{"glock":{"owned":true,"up":[0,0,0]}},"equipped":"glock","unlocked":{"mgnest":true},"defs":[],"diff":"normal","seed":5}')); return [G.svNext, G.resc.length, D.G.wave, D.G.resc.length, D.G.svW, D.G.weapons.arba.owned, D.G.equipped]; }"""); ok(r == [None, 0, 9, 2, 11, True, 'glock'], f'rien en mission, ancienne sauvegarde acceptée, avec deux volontaires {r}')
        await sans_erreur(err, 'rescapés')

async def t_operateurs():
    """Opérateurs : deux volontaires, tour vide muette, poste pris tout seul, échange au doigt, spécialités, postes du bastion, second, trajet à deux, anciennes sauvegardes, missions, bac à sable."""
    async with page_jeu(w=390, h=760, tactile=True) as (page, err):
        PREP = """(o) => { const D = __DB; window.requestAnimationFrame = () => 0; D.META.guide = 1; D.META.nh = 1; D.META.svh = 1; D.newGame(null, 'normal', o || {}); const G = D.G; G.svW = 99; G.svNext = null; G.money = 1e6; G.nextDraft = 99; for (let i = 0; i < 40; i++) G.nplan[i] = {}; ['mgnest', 'sniper', 'mortar', 'flamer', 'tesla', 'laser'].forEach(k => { G.unlocked[k] = true; });
          window.fausse = (w) => { G.wave = w - 1; G.next = D.buildWave(w); D.startWave(); G.queue = [{ type: 'walker', path: 0, gap: 9 }]; G.spawnT = 1e6; G.zombies = []; }; window.zed = (t, x, y, hp) => { D.spawnZombie(t, 0); const z = G.zombies[G.zombies.length - 1]; z.x = x; z.y = y; z.hp = z.maxHp = hp || 1e6; z.stun = 1e5; z.speed = 0; return z; }; window.pas = s => { for (let i = 0; i < s * 60; i++) { D.update(1 / 60); G.hp = D.bunkerMax(); } };
          window.pose = (t, i) => { const s = D.SLOTS[i]; D.buildAt(t, s[0], s[1]); return G.defMap.get(s[0] + ',' + s[1]); }; window.gens = (...L) => { G.resc = L.map(([j, p], i) => ({ j, n: 'P' + i, w: 1, p: p || null })); D.equipages(); }; }"""
        await J(page, PREP)
        r = await J(page, """() => { const D = __DB, G = D.G, v = G.resc.map(r => r.n + r.j), rb = JSON.stringify(D.RB); D.premiers(); const memes = G.resc.map(r => r.n + r.j).join() === v.join(); G.resc = G.resc.map(r => r); const T = [pose('mgnest', 0), pose('mgnest', 3), pose('mgnest', 6)]; return [v.length, new Set(v).size, memes, rb === JSON.stringify(D.RB), T.map(d => !!d.qui), D.sansOps().length, document.getElementById('toast').textContent.includes('personne pour la tenir')]; }""")
        ok(r == [2, 2, True, True, [True, True, False], 1, True], f'deux volontaires au départ, la troisième tour reste vide {r}')
        # vide : ni tir, ni raté, ni fatigue ; servie : elle tire
        r = await J(page, """() => { const D = __DB, G = D.G, T = G.defs; fausse(3); T.forEach(d => { zed('walker', d.x + 22, d.y); }); pas(6); window.VIDE = T.find(d => !d.qui); return [T.map(d => d.st.wd > 0), VIDE.cd <= 0, VIDE.fat || 0]; }"""); ok(r == [[True, True, False], True, 0], f'une tour sans personne ne tire pas {r}')
        # quelqu'un arrive en pleine nuit : il prend le poste vide, trois secondes de relève, puis il tire
        r = await J(page, """() => { const D = __DB, G = D.G, d = VIDE; G.sv = { j: 'mecano', n: 'Gaël', s: 'course', x: d.x, y: d.y, i: 0, q: {}, d: 0, tot: 10, t: 0 }; D.svArrive ? D.svArrive() : 0; if (!G.resc.some(q => q.n === 'Gaël')) { G.sv = null; G.resc.push({ j: 'mecano', n: 'Gaël', w: 3, p: null }); D.equipages(); } G.sv = null; const a = d.arr > 2.5; pas(2); const b = d.st.wd; pas(6); return [d.qui.n, a, b, d.st.wd > 0, D.sansOps().length]; }"""); ok(r == ['Gaël', True, 0, True, 0], f'la personne sauvée prend le poste vide, puis tire {r}')
        r = await J(page, """() => { const D = __DB, G = D.G; G.queue = []; G.zombies = []; pas(0.1); G.draft = null; const [a, b, c] = G.defs, x = a.qui, y = b.qui; D.posterA(x, b.c + ',' + b.r); const ech = a.qui === y && b.qui === x && x.m === 1; G.selected = a; D.sellSelected(); return [G.mode, ech, G.resc.every(q => !q.p || G.defs.some(d => D.cleD(d) === q.p)), G.resc.filter(q => !q.p).length, G.defs.some(d => d.aide === y)]; }"""); ok(r == ['build', True, True, 1, True], f'échange de postes ; tour vendue, son opérateur seconde une autre tour {r}')
        # les seize spécialités, chacune sur sa tour ; un volontaire n'apporte rien
        r = await J(page, """() => { const D = __DB, G = D.G; G.defs.slice().forEach(d => { G.selected = d; D.sellSelected(); }); gens(); const on = { mgnest: 0, sniper: 2, mortar: 4, flamer: 7, tesla: 9 }, T = {}; for (const t in on) T[t] = pose(t, on[t]); const E = k => d => D.effD(d)[k];
          const F = { mecano: ['mgnest', E('rate')], biathlete: ['sniper', E('dmg')], chasseur: ['sniper', E('ap')], artilleur: ['mortar', E('dmg')], artificier: ['mortar', E('r')], soudeuse: ['flamer', E('dps')], physicienne: ['tesla', E('dmg')], cordiste: ['tesla', E('en')], instructrice: ['mgnest', d => { d.stress = 1; return D.crewPrec(d); }], infirmiere: ['mgnest', d => D.calmeOp(d)], magasinier: ['mgnest', d => D.gunDown(d)], geometre: ['mortar', E('range')], contremaitre: ['mgnest', E('dmg')] };
          const mal = []; for (const j in F) { const [t, f] = F[j], d = T[t], k = D.cleD(d); gens(['volh', k]); const a = f(d); if (D.effD(d) !== D.effL(t, 0, null)) mal.push('volontaire ' + t); gens([j, k]); const b = f(d); if (a === b || b == null) mal.push([j, a, b]); const au = Object.keys(T).find(q => D.SPE[j].to && !D.SPE[j].to.includes(q)); if (au) { gens([j, D.cleD(T[au])]); if (D.effD(T[au]) !== D.effL(au, 0, null)) mal.push(j + ' ailleurs'); } }
          const d = T.mgnest, k = D.cleD(d); window.DT = T; gens(['gendarme', k]); fausse(6); const z = zed('walker', d.x + 22, d.y); pas(4); const lent = z.slowT > 0 || z.slowK > 0; gens(['pilote', k]); pas(5); const dr = !!G.drone && z.markT > 0; gens(['lanceur', k]); let n = 0; for (let i = 0; i < 60 * 14; i++) { D.update(1 / 60); G.hp = D.bunkerMax(); n = Math.max(n, G.projs.filter(p => p.type === 'gren').length); } return [Object.keys(F).length + 3, mal, lent, dr, n, G.drone]; }"""); ok(r == [16, [], True, True, 1, None], f'seize spécialités, seulement sur la bonne tour {r}')
        # bastion : deux postes, les métiers d'appui y vont seuls ; une tour vide passe avant
        r = await J(page, """() => { const D = __DB, G = D.G; G.queue = []; G.zombies = []; pas(0.1); G.draft = null; const nb = Object.keys(DT).length; gens(['macon'], ['ferrailleur'], ['comptable'], ['volf'], ['volh'], ['mecano']); const a = [D.auBastion().length, D.sansOps().length]; gens(['macon'], ['ferrailleur'], ['comptable'], ['volf'], ['volh'], ['mecano'], ['biathlete'], ['artilleur']); const b = [D.auBastion().length, D.sansOps().length, DT.mgnest.qui.j, DT.sniper.qui.j, DT.mortar.qui.j, D.RB.up.pv > 1 || D.bunkerMax() > 0]; const h = G.hp / D.bunkerMax(); const m = G.resc.find(q => q.j === 'macon'); const mx = D.bunkerMax(); D.posterA(G.resc.find(q => q.j === 'biathlete'), 'B', m); return [nb, a, b, D.bunkerMax() < mx || !D.auBastion().includes(m), Math.abs(G.hp / D.bunkerMax() - h) < 0.01]; }"""); ok(r[0] == 5 and r[1] == [1, 0] and r[2] == [2, 0, 'mecano', 'biathlete', 'artilleur', True] and r[3] and r[4], f'bastion : deux postes, et les tours servies d\'abord {r}')
        r = await J(page, """() => { const D = __DB, G = D.G; const ids = Object.values(DT).map(D.cleD); G.resc = ids.map((p, i) => ({ j: 'volh', n: 'V' + i, w: 1, p })); D.equipages(); const a = Object.values(DT).filter(d => d.aide).length, v = D.effD(DT.mgnest).rate, chere = Object.values(DT).sort((x, y) => D.placeCost(y.type) - D.placeCost(x.type))[0]; G.resc.push({ j: 'volf', n: 'Second', w: 1, p: null }); D.equipages(); const d = G.defs.find(q => q.aide); return [a, d === chere, Math.round(D.effD(d).rate / D.effL(d.type, 0, null).rate * 100)]; }"""); ok(r == [0, True, 112], f'une personne de trop seconde la tour la plus chère {r}')
        # au doigt : menu d'une tour vide, fiche de poste, choix
        await J(page, PREP, {'map': 'carrefour'}); await J(page, "() => { const D = __DB, G = D.G; pose('mgnest', 1); pose('sniper', 4); D.renderAll(); }")
        r = await J(page, "() => { const D = __DB, G = D.G; G.resc = [{ j: 'volh', n: 'Basile', w: 0, p: D.cleD(G.defs[0]), m: 1 }, { j: 'macon', n: 'Lucas', w: 2, p: 'B', m: 1 }]; D.equipages(); const d = G.defs[1]; D.openDefMenu(d, null); const e = document.querySelector('#slotMenu .smo'); return [e.classList.contains('vide'), e.textContent.includes('ne tire pas'), !!e.querySelector('[data-act=opChoix]')]; }"); ok(r == [True, True, True], f'menu : sans opérateur, bouton pour affecter {r}')
        await page.tap('#slotMenu [data-act=opChoix]'); r = await J(page, "() => [__DB.G.tab, __DB.G.panelOpen, document.querySelectorAll('#panel [data-act=opSet]').length, document.querySelector('#panel .opr.bon') === null]"); ok(r == ['poste', True, 2, True], f'fiche de poste {r}')
        await page.wait_for_timeout(350); await page.tap('#panel [data-act=opSet]:nth-of-type(2)'); r = await J(page, "() => { const G = __DB.G; return [G.panelOpen, !!G.defs[1].qui, G.defs.filter(d => d.qui).length]; }"); ok(r[0] is False and r[1], f'un appui met quelqu\'un au poste {r}')
        # appels plus rapprochés tant qu'il manque du monde
        r = await J(page, """() => { const D = __DB, G = D.G, f = (n, w) => { G.resc = Array.from({ length: n }, (_, i) => ({ j: 'volh', n: 'V' + i, w: 0, p: null })); G.wave = w - 1; G.svNext = null; G.svW = 0; D.svPrevoir(true); G.svNext.c.forEach(c => { c.x2 = false; }); G.next = D.buildWave(w); D.startWave(); const a = G.svW - G.wave; G.sv = null; G.queue = []; G.zombies = []; pas(0.1); G.draft = null; return a; }; return [f(2, 12), f(12, 12), [1, 5, 10, 20, 40].map(w => D.besoinOps(w)).every((v, i, L) => !i || v > L[i - 1] || v === 20)]; }"""); ok(r == [1, 2, True], f'en retard, la radio appelle dès la nuit suivante {r}')
        # trajet à deux : deux personnes arrivent, ou deux tombent
        r = await J(page, """() => { const D = __DB, o = []; for (const mort of [0, 1]) { D.newGame(null, 'normal', { map: 'carrefour' }); const G = D.G; for (let i = 0; i < 40; i++) G.nplan[i] = {}; G.wave = 9; G.nextDraft = 99; let N = null; for (let s = 1; s < 80 && !N; s++) { G.seed = s * 13; G.svNext = null; D.svPrevoir(true); if (G.svNext.c.some(c => c.x2)) N = G.svNext; } N.k = N.c.findIndex(c => c.x2); const c = N.c[N.k], noms = [c.n, c.n2], carte = document.getElementById('radio'); G.radio = 1; D.renderAll(); const txt = carte.textContent.includes('à deux') && carte.textContent.includes(c.n + ' et ' + c.n2); G.next = D.buildWave(10); D.startWave(); const v = G.sv.vit; if (mort) { D.svTick(1); G.sv.s = 'prise'; G.sv.pv = 0.01; D.spawnZombie('walker', 0); const z = G.zombies[0]; z.x = G.sv.x; z.y = G.sv.y; D.svTick(1 / 60); } else for (let i = 0; i < 60 * 120 && G.sv; i++) { if (G.sv.s === 'abri') D.svAgir(); G.zombies = []; G.queue = [{ type: 'walker', path: 0, gap: 99 }]; G.spawnT = 9; D.update(1 / 60); G.hp = D.bunkerMax(); }
            o.push([txt, c.n !== c.n2, mort ? G.svMorts.map(m => m.n).join() === noms.join() && G.resc.length === 2 : noms.every(n => G.resc.some(q => q.n === n)) && G.resc.length === 4, D.JOBS[c.j2].vol === 1]); G.queue = []; G.zombies = []; for (let i = 0; i < 30; i++) D.update(1 / 60); D.renderAll(); o.push(document.getElementById('recap').textContent.includes(noms.join(' et ') + (mort ? " n'ont pas survécu" : ' ont rejoint le bastion'))); } return o; }"""); ok(r == [[True, True, True, True], True] * 2, f'trajet dangereux : deux personnes sauvées, ou perdues {r}')
        # partie d'avant les opérateurs : aucune tour déjà posée ne s'arrête
        r = await J(page, """() => { const D = __DB; D.newGame(null, 'normal', { map: 'carrefour' }); let G = D.G; G.wave = 14; G.unlocked.mgnest = true; for (let i = 0; i < 9; i++) D.addDef('mgnest', D.SLOTS[i][0], D.SLOTS[i][1]); G.resc = [{ j: 'mecano', n: 'Gaël', w: 3, x2: true }, { j: 'macon', n: 'Lucas', w: 6 }]; D.saveGame(); const s = D.readSave('libre'); delete s.ops; D.newGame(s); G = D.G; const a = [G.defs.length, D.sansOps().length, G.resc.length, new Set(G.resc.map(q => q.n)).size, G.resc.some(q => q.n === 'Gaël' && q.p)]; D.saveGame(); D.newGame(D.readSave('libre')); return [...a, D.G.resc.length]; }"""); ok(r == [9, 0, 9, 9, True, 9], f'ancienne sauvegarde : chaque tour trouve quelqu\'un {r}')
        # missions et bac à sable
        r = await J(page, """() => { const D = __DB, o = []; for (const id of ['m1', 'm2', 'm3']) { D.newGame(null, 'normal', { mission: { id } }); const G = D.G; D.addDef('mgnest', D.SLOTS[0][0], D.SLOTS[0][1]); D.equipages(); o.push([D.opsOn(), G.resc.length, D.sansOps().length, D.servie(G.defs[0])]); } return o; }"""); ok(r == [[False, 0, 0, True]] * 3, f'missions : toutes les tours tirent {r}')
        r = await J(page, """() => { const D = __DB, o = []; for (const eq of [0, 1]) { D.newGame(null, 'normal', { sand: { or: 1, eq } }); const G = D.G; G.unlocked.mgnest = true; for (let i = 0; i < 4; i++) D.addDef('mgnest', D.SLOTS[i][0], D.SLOTS[i][1]); D.equipages(); o.push([D.opsOn(), D.sansOps().length, D.sheetBastion().includes('Équipes complètes')]); } return o; }"""); ok(r == [[True, 2, False], [False, 0, True]], f'bac à sable : au choix {r}')
        await sans_erreur(err, 'opérateurs')

async def t_arbalete():
    """Arbalète : en main au départ, cloue sa cible, cadence et rechargement utiles, silencieuse."""
    async with page_jeu(w=390, h=760) as (page, err):
        r = await J(page, """() => { window.requestAnimationFrame = () => 0; const D = __DB; D.META.guide = 1; D.newGame(null, 'normal'); const G = D.G, a = G.equipped; D.startWave(); G.queue = []; D.spawnZombie('walker', 0); const z = G.zombies[0]; const bc = D.mapOf(G.map).bc; z.d = z.path.total - 70; z.hp = z.maxHp = 1e5; z.stun = 99; const p = [bc[0] * 40 + 20, bc[1] * 40 + 20]; z.x = p[0]; z.y = p[1] - 60; let tirs = 0, n0 = z.hp, flash = 0; for (let i = 0; i < 60 * 12; i++) { D.update(1 / 60); if (z.hp < n0) { tirs++; n0 = z.hp; } flash = Math.max(flash, G.flash); }
          const c0 = D.ws('arba').reload; G.weapons.arba.up[0] = 1; const c1 = D.ws('arba').reload; G.weapons.arba.up[3] = 1; const c2 = D.ws('arba').reload; return [a, tirs, z.slowK > 0.5, flash <= 0, c1 < c0 * 0.7, c2 < c1 * 0.7]; }"""); ok(r[0] == 'arba' and 6 <= r[1] <= 11 and r[2:] == [True] * 4, f'arbalète {r}')
        await sans_erreur(err, 'arbalète')

async def t_apres():
    """Après l'arbre : renforts de nuit (les huit), prix qui montent, doctrines sans fin, cartes d'élite, sauvegarde, et rien de tout cela avant."""
    async with page_jeu(w=390, h=760, tactile=True) as (page, err):
        await bot(page); await J(page, "() => { window.requestAnimationFrame = () => 0; __DB.META.guide = 1; __DB.META.nh = 1; __DB.META.svh = 1; __DB.newGame(null, 'normal'); }")
        r = await J(page, """() => { const D = __DB, G = D.G; G.wave = 9; G.money = 1e6; G.next = D.buildWave(10); D.startWave(); const a = [D.apres(), D.acheterRenf('mercs'), G.money, D.renfNon('repare')]; G.hp = D.bunkerMax() * 0.4; const h = G.hp, m = G.money, p1 = D.prixRenf('repare'); D.act('repair', {}); const p2 = D.prixRenf('repare'); return [...a, G.hp > h, G.money === m - p1, p2 > p1 * 1.3, D.buyDoct('dTir')]; }"""); ok(r[0] is False and r[1] is False and r[2] == 1e6 and 'pleins' in r[3] and r[4] and r[5] and r[6] and r[7] is False, f"avant l'arbre complet : seule la réparation de nuit, de plus en plus chère {r}")
        r = await J(page, """() => { const D = __DB; D.newGame(null, 'normal'); const G = D.G; G.wave = 15; const p0 = D.arbrePct(); for (let k = 0; k < 12; k++) D.TREE.forEach(n => { if (n.kind !== 'doct' && D.nodeAvailable(n)) { G.money = 1e6; D.buyNode(n.id); } }); const plein = [D.arbrePct(), D.apres()]; G.money = 1e6; const c1 = D.doctCost('dAppui'), e0 = (D.addDef('mgnest', D.SLOTS[0][0], D.SLOTS[0][1], 0), D.effL('mgnest', 0).dmg); D.buyDoct('dAppui'); const e1 = D.effL('mgnest', 0).dmg, c2 = D.doctCost('dAppui'); for (let i = 0; i < 9; i++) { G.money = 1e9; D.buyDoct('dAppui'); } const h0 = D.bunkerMax(); D.buyDoct('dFort'); G.hp = D.bunkerMax(); D.saveGame(); D.newGame(D.readSave('libre')); return [p0 < 5, plein, e1 > e0 * 1.05, c2 > c1 * 1.2, D.doctN('dAppui'), D.G.doct.dFort, D.bunkerMax() > h0, D.apres()]; }"""); ok(r == [True, [100, True], True, True, 10, 1, True, True], f'arbre complet, doctrines sans fin et gardées {r}')
        # les huit renforts, un par un
        r = await J(page, """() => { const D = __DB, G = D.G; G.money = 1e9; G.wave = 27; G.next = D.buildWave(28); G.nextDraft = 99; G.svW = 99; D.startWave(); for (let i = 0; i < 60 * 12; i++) { D.update(1 / 60); G.hp = D.bunkerMax() * 0.5; } const o = {}, n = () => G.zombies.filter(z => !z.dead).length;
          o.prix = D.RENF_IDS.every(id => D.prixRenf(id) > 100 && D.prixRenf(id) < 1e6); let a = D.prixRenf('fusees'); D.acheterRenf('fusees'); o.fusees = [D.prixRenf('fusees') > a, D.lightAt(5, 5) === 1];
          D.acheterRenf('mercs'); for (let i = 0; i < 400; i++) D.update(1 / 60); o.mercs = [G.mercs.length, G.mercs.filter(m => m.s === 'poste').length]; D.acheterRenf('mercs'); D.acheterRenf('mercs'); o.max = [D.acheterRenf('mercs'), G.mercs.length];
          G.defs.forEach(d => { d.oh = 3; }); D.acheterRenf('fouet'); o.fouet = [G.fouet > 19, G.defs.every(d => !d.oh)]; G.bcd.arty = 90; D.acheterRenf('obus'); o.obus = G.bcd.arty; G.hp = 100; D.acheterRenf('repare'); o.repare = G.hp > D.bunkerMax() * 0.25;
          D.acheterRenf('helico'); for (let i = 0; i < 60 * 12; i++) { D.update(1 / 60); G.hp = D.bunkerMax(); } o.helico = [!!G.heli, G.st.helico.dmg > 0]; for (let i = 0; i < 60 * 17; i++) { D.update(1 / 60); G.hp = D.bunkerMax(); } o.parti = G.heli;
          const f0 = G.feux.length; D.acheterRenf('napalm'); for (let i = 0; i < 200; i++) { D.update(1 / 60); G.hp = D.bunkerMax(); } o.napalm = [G.feux.length > f0 + 8, G.st.napalm.dmg > 0]; o.mode = G.mode; return o; }""")
        ok(r['prix'] and r['fusees'] == [True, True] and r['mercs'] == [3, 3] and r['max'] == [False, 9] and r['fouet'] == [True, True] and r['obus'] == 0 and r['repare'] and r['helico'] == [True, True] and r['parti'] is None and r['napalm'] == [True, True] and r['mode'] == 'wave', f'renforts {r}')
        r = await J(page, """() => { const D = __DB, G = D.G; G.bombe = null; while (!G.queue.length) G.queue.push({ type: 'walker', path: 0, gap: 30 }, { type: 'walker', path: 0, gap: 30 }); G.spawnT = 20; D.spawnZombie('boss', 0); D.spawnZombie('bloater', 0); D.spawnZombie('walker', 0); G.zombies.forEach(z => { z.hp = z.maxHp = 1e7; }); const n = G.zombies.filter(z => !z.dead).length, q = G.queue.length, m = G.money; D.acheterRenf('bombe'); const paye = m - G.money > 1000, hp = G.hp; for (let i = 0; i < 60 * 3.4; i++) D.update(1 / 60); return [n >= 3, G.zombies.filter(z => !z.dead).length, G.queue.length === q, G.mode, paye, G.hp === hp || G.hp > 0]; }"""); ok(r == [True, 0, True, 'wave', True, True], f'bombe : tous les zombies présents, la vague continue {r}')
        r = await J(page, """() => { const D = __DB, G = D.G; G.queue = []; G.zombies = []; for (let i = 0; i < 400 && G.mode === 'wave'; i++) D.update(1 / 60); return [G.mode, G.mercs.length, G.heli, G.bombe, G.napalm.length]; }"""); ok(r == ['build', 0, None, None, 0], f'à l\'aube, tout est rangé {r}')
        # un second rang de la même doctrine le même jour coûte le double ; le lendemain, le prix normal revient
        r = await J(page, """() => { const D = __DB, G = D.G, m = G.mode; G.mode = 'build'; G.money = 1e9; G.doctJ = null; const a = D.doctCost('dGenie'); D.buyDoct('dGenie'); const b = D.doctCost('dGenie'), c = D.doctCost('dLog'), c0 = c; D.buyDoct('dGenie'); const d = D.doctCost('dGenie'), j = D.doctJour('dGenie'); G.wave++; const e = D.doctCost('dGenie'); G.wave--; G.mode = m; return [Math.abs(b / a - 2.5) < 0.12, Math.abs(d / b - 2.5) < 0.12, Math.abs(d / e - 4) < 0.2, j, D.doctCost('dLog') === c0]; }"""); ok(r == [True, True, True, 2, True], f'doctrine : le second rang du jour coûte le double {r}')
        # cartes d'élite : jamais avant la victoire, toujours une ensuite, et une carte toutes les trois vagues
        r = await J(page, """() => { const D = __DB, G = D.G; const el = id => D.CARDS[id].elite; G.won = false; G.cards = {}; G.resc = []; D.majResc(); let avant = 0, apres = 0, max = 0; for (let i = 0; i < 60; i++) { D.makeDraft(false); if (G.draft.some(el)) avant++; } G.won = true; Object.keys(D.CARDS).forEach(k => { G.cards[k] = k === 'ravit' || el(k) ? 0 : D.CARDS[k].max > 50 ? 3 : D.CARDS[k].max; }); for (let i = 0; i < 60; i++) { D.makeDraft(false); if (G.draft.some(el)) apres++; max = Math.max(max, G.draft.length); } G.draft = null; G.cards = {}; D.majResc(); const t0 = D.effL('mgnest', 0).dmg; G.draft = ['elTours']; G.draftsDue = 1; D.pickCard('elTours'); return [avant, apres, max, D.effL('mgnest', 0).dmg > t0 * 1.05, Object.keys(D.CARDS).filter(el).every(k => D.CARDS[k].max <= 4)]; }"""); ok(r == [0, 60, 3, True, True], f"cartes d'élite, toutes plafonnées {r}")
        r = await J(page, """() => { const D = __DB; D.newGame(null, 'facile'); const G = D.G; G.won = true; G.wave = 26; G.nextDraft = 27; G.svW = 99; const L = []; for (let i = 0; i < 6; i++) { G.next = D.buildWave(G.wave + 1); D.startWave(); while (G.mode === 'wave') { G.queue = []; G.zombies = []; D.update(1 / 60); } if (G.draft) { L.push(G.wave); D.pickCard(G.draft[0]); } } return L; }"""); ok(r == [27, 30], f'une carte toutes les trois vagues, après la victoire aussi {r}')
        r = await J(page, """() => { const D = __DB, G = D.G; G.cards = { elSouffle: 1 }; G.soufN = 0; D.majResc(); G.next = D.buildWave(G.wave + 1); D.startWave(); G.hp = 5; D.bunkerHit(1e6, null); const a = [G.mode, Math.round(G.hp / D.bunkerMax() * 100), G.soufN]; D.bunkerHit(1e9, null); return [...a, G.mode]; }"""); ok(r == ['wave', 50, 1, 'over'], f'dernier souffle : une seule fois {r}')
        # plateau au doigt : bombe à confirmer, le reste d'un appui, temps ralenti
        await J(page, "() => { const D = __DB; D.newGame(null, 'normal'); const G = D.G; G.won = true; G.wave = 27; G.svW = 99; G.money = 5e6; G.next = D.buildWave(28); D.startWave(); for (let i = 0; i < 400; i++) { D.update(1 / 60); G.hp = D.bunkerMax(); } G.queue = [{ type: 'walker', path: 0, gap: 1 }]; G.spawnT = 1e6; G.zombies.forEach(z => { z.speed = 0; }); D.renderAll(); }")
        await page.tap('.bbtn.rn'); r = await J(page, "() => { const e = document.getElementById('renf'), b = e.getBoundingClientRect(); return [e.classList.contains('hide'), e.querySelectorAll('.rnt').length, b.left >= 0 && b.right <= 390, __DB.G.renfOpen]; }"); ok(r == [False, 8, True, True], f'plateau des renforts {r}')
        await page.tap('.rnt[data-id=bombe]'); a = await J(page, "() => [__DB.G.bombe, __DB.G.renfSur]"); await page.tap('.rnt[data-id=bombe]'); b = await J(page, "() => [!!__DB.G.bombe, __DB.G.renfOpen]"); ok(a == [None, 'bombe'] and b == [True, False], f'bombe confirmée en deux appuis {a} {b}')
        await page.tap('.bbtn.rn'); await page.tap('.rnt[data-id=mercs]'); r = await J(page, "() => [__DB.G.mercs.length, __DB.G.renfOpen]"); ok(r == [3, False], f'mercenaires en un appui {r}')
        await sans_erreur(err, 'après 25')

async def t_energie():
    """Énergie : achat et livraison, aube, partage du courant, quatre armes, réacteur, météo, sauvegarde, missions, bac à sable."""
    async with page_jeu(w=390, h=760, tactile=True) as (page, err):
        await bot(page)
        PREP = """(o) => { const D = __DB; window.requestAnimationFrame = () => 0; D.META.guide = 1; D.META.nh = 1; D.META.svh = 1; D.META.enh = 1; D.newGame(null, 'normal', o && o.sand ? { sand: o.sand } : {}); const G = D.G; D.ops(false); G.resc = []; D.equipages(); G.svW = 99; G.money = 1e6; G.wave = 15; G.nextDraft = 99; for (let i = 0; i < 40; i++) G.nplan[i] = {}; ['mgnest', 'muret', 'hesco', 'casemate', 'blinde', 'wire'].forEach(D.buyNode);
          window.fausse = (w) => { G.wave = w - 1; G.next = D.buildWave(w); D.startWave(); G.queue = [{ type: 'walker', path: 0, gap: 9 }]; G.spawnT = 1e6; G.zombies = []; }; window.zed = (t, x, y, hp) => { D.spawnZombie(t, 0); const z = G.zombies[G.zombies.length - 1]; z.x = x; z.y = y; z.hp = z.maxHp = hp || 1e6; z.stun = 1e5; return z; }; window.pas = (s) => { for (let i = 0; i < s * 60; i++) { D.update(1 / 60); } };
          window.aube = () => { G.queue = []; G.zombies = []; G.sv = null; D.update(1 / 60); }; }"""
        await J(page, PREP)
        r = await J(page, """() => { const D = __DB, G = D.G, bar = () => { D.renderAll(); return document.getElementById('enBar').classList.contains('on'); }; const a = [D.enOn(), bar(), D.nodeAvailable(D.NODE.gene), D.nodeAvailable(D.NODE.tesla), D.nodeAvailable(D.NODE.reac)]; D.buyNode('gene'); a.push(G.en.q, D.enCap(), bar(), D.nodeAvailable(D.NODE.tesla)); D.buyNode('batt'); a.push(G.en.q, D.enCap()); G.en.q = 0; D.buyNode('solar'); a.push(G.en.q); D.act('modUp', { id: 'solar' }); a.push(G.en.q, D.nodeAvailable(D.NODE.reac)); return a; }""")
        ok(r == [False, False, True, False, False, 120, 120, True, True, 370, 370, 220, 370, True], f'achats : réserve livrée pleine, panneaux qui donnent leur charge, jauge affichée {r}')
        r = await J(page, """() => { const D = __DB, G = D.G, f = m => { G.nplan[17] = m ? { meteo: m } : {}; fausse(16); G.en.q = 0; aube(); return Math.round(G.en.q); }; const a = [f(), f('pluie')]; G.mods.batt = 3; a.push(f(), f('brume')); D.buyNode('eol'); G.nplan[17] = { meteo: 'orage' }; fausse(17); const v = Math.round(D.enSources().eol * 10) / 10; G.en.q = 0; D.lightning(); a.push(v, Math.round(G.en.q)); aube(); return a; }""")
        ok(r == [370, 360, 600, 408, 10, 50], f'aube : plein du groupe et soleil selon les nuages ; orage : éolienne et foudre {r}')
        # partage : deux bobines sur un courant trop faible, aucune ne reste muette
        r = await J(page, """() => { const D = __DB, G = D.G; Object.assign(G.mods, { batt: 0, solar: 0, eol: 0 }); D.buyNode('tesla'); const L = D.SLOTS.slice(0, 2); L.forEach(([c, r]) => D.buildAt('tesla', c, r)); const T2 = G.defs.filter(d => d.type === 'tesla'); fausse(18); T2.forEach(d => { for (let i = 0; i < 4; i++) zed('walker', d.x + 20 + i * 9, d.y); }); G.en.q = 0; T2.forEach(d => { d.acc = 0; d.st.wd = 0; }); pas(20); const s = T2.map(d => d.st.wd / (32 * 2.71)); window.T2 = T2; return [s.map(Math.round), s.every(v => v > 4 && v < 12), G.en.q < 8, G.en.pan]; }""")
        ok(r[1] and r[2] and r[3] == 1, f'courant partagé : chaque bobine tire, au ralenti {r}')
        r = await J(page, """() => { const D = __DB, G = D.G, d = T2[0]; G.zombies = []; G.en.q = 120; for (let i = 0; i < 9; i++) zed('walker', d.x + 30 + i * 22, d.y); d.acc = 7; d.cd = 0; T2[1].cd = 99; D.update(1 / 60); const n = G.zombies.filter(z => z.hp < z.maxHp).length; G.zombies.forEach(z => { z.hp = z.maxHp; z.figT = -9; }); const mod = G.nt.mod; G.nt.mod = Object.assign({}, mod, { arc: 3 }); d.acc = 7; d.cd = 0; G.arcs = []; D.update(1 / 60); const m = G.zombies.filter(z => z.hp < z.maxHp).length, p = G.arcs[0].P.length; G.nt.mod = mod; return [n, m, p, G.zombies[0].figT === G.time]; }"""); ok(r == [3, 6, 7, True], f"décharge : trois zombies, six sous l'orage {r}")
        r = await J(page, """() => { const D = __DB, G = D.G; aube(); ['impul', 'laser', 'plasma'].forEach(id => { G.money = 1e6; D.buyNode(id); }); G.defs.slice().forEach(d => { G.selected = d; D.sellSelected(); }); G.mods.gene = 3; G.mods.reac = 1; const s = D.SLOTS[0], X = s[0] * 40 + 20, Y = s[1] * 40 + 20; D.buildAt('laser', s[0], s[1]); const d = G.defs[0]; fausse(19); const z = zed('boss', X + 60, Y, 1e6), m0 = G.missW; pas(0.5); const a = z.maxHp - z.hp; z.hp = z.maxHp; pas(3); z.hp = z.maxHp; pas(0.5); const b = z.maxHp - z.hp; const v = [Math.round(a / 0.5), Math.round(b / 0.5), d.ch, G.missW === m0]; G.zombies = []; d.vise = null; zed('walker', X + 60, Y); G.mods.reac = G.mods.gene = 0; G.mods.gene = 1; G.en.q = 0; d.acc = 0; d.ch = 0; const w = G.zombies[0]; pas(4); return [...v, Math.round((w.maxHp - w.hp) / 4)]; }""")
        ok(95 < r[0] < 160 and 240 < r[1] < 290 and r[2] == 1 and r[3] and 40 < r[4] < 200, f'laser : chauffe, ne rate pas, faiblit sans courant {r}')
        r = await J(page, """() => { const D = __DB, G = D.G; aube(); G.selected = G.defs[0]; D.sellSelected(); G.mods.gene = 3; G.mods.reac = 1; const s = D.SLOTS[0], X = s[0] * 40 + 20, Y = s[1] * 40 + 20; D.buildAt('plasma', s[0], s[1]); const d = G.defs[0]; fausse(20); const L = [30, 55, 80, 105].map(k => zed('armored', X + k, Y)); L.forEach(z => { z.atBase = true; }); d.acc = 99; d.cd = 0; D.update(1 / 60); d.cd = 99; pas(1.6); return [L.map(z => Math.round(z.maxHp - z.hp)), L.every(z => z.armor === 2), G.plas.length]; }"""); ok(len([v for v in r[0] if 40 < v < 76]) == 4 and r[1] and r[2] == 0, f'plasma : traverse quatre zombies, une fois chacun, et fond leur armure {r}')
        r = await J(page, """() => { const D = __DB, G = D.G; aube(); G.selected = G.defs[0]; D.sellSelected(); const s = D.SLOTS[0]; D.buildAt('impul', s[0], s[1]); const d = G.defs[0]; fausse(21); const p = D.PATHS[0]; let k = 0; for (let e = 60; e < p.total; e += 4) { const q = D.pathPos(p, e, 0); if (Math.hypot(q.x - d.x, q.y - d.y) < 45) { k = e; break; } } const mk = t => { D.spawnZombie(t, 0); const z = G.zombies[G.zombies.length - 1]; z.d = k; z.hp = z.maxHp = 1e6; z.speed = 0; z.off = 0; const q = D.pathPos(p, k, 0); z.x = q.x; z.y = q.y; return z; }; const A = [mk('walker'), mk('walker'), mk('walker'), mk('walker'), mk('brute'), mk('boss')]; d.acc = 99; d.cd = 0; pas(1); const v = A.map(z => Math.round(k - z.d)); d.acc = 99; d.cd = 0; A.forEach(z => { z.d = k; z.stun = 0; }); pas(1); return [v, Math.round(k - A[0].d)]; }"""); ok(r == [[30, 30, 30, 30, 15, 6], 8], f"impulsion : la horde recule, l'Abomination à peine, et deux ondes de suite ne s'ajoutent pas {r}")
        r = await J(page, """() => { const D = __DB, G = D.G; aube(); G.mods.gene = 1; G.mods.reac = 1; const a = [Math.round(D.enProd())]; fausse(22); G.hp = D.bunkerMax() * 0.3; D.update(1 / 60); a.push(G.en.scram, Math.round(D.enProd())); G.hp = D.bunkerMax() * 0.45; D.update(1 / 60); a.push(G.en.scram); G.hp = D.bunkerMax() * 0.6; D.update(1 / 60); a.push(G.en.scram); G.en.q = 1; aube(); a.push(G.en.q === D.enCap()); return a; }"""); ok(r == [50, 1, 5, 1, 0, True], f"réacteur : arrêt d'urgence, reprise, plein à l'aube {r}")
        r = await J(page, """() => { const D = __DB, G = D.G; G.won = true; G.money = 1e7; fausse(28); G.en.q = 5; const a = [D.renfNon('courant') === '', D.acheterRenf('courant'), G.en.q === D.enCap(), D.renfNon('courant') !== '']; aube(); D.ops(true); G.resc = [{ j: 'recycleuse', n: 'Fanny', p: 'B' }]; D.majResc(); const c1 = D.enCap(); G.resc = []; D.majResc(); const c0 = D.enCap(); D.ops(false); const e0 = D.effL('tesla', 0).en; G.cards.supra = 1; D.majResc(); return [...a, Math.round(c1 / c0 * 100), Math.round(D.effL('tesla', 0).en / e0 * 100)]; }"""); ok(r == [True, True, True, True, 135, 85], f'renfort, recycleuse et carte du courant {r}')
        # sauvegarde, puis une partie d'avant l'énergie
        r = await J(page, """() => { const D = __DB, G = D.G; G.draft = null; G.draftsDue = 0; G.en.q = 77; D.saveGame(); const s = D.readSave('libre'); D.newGame(s); const a = [D.G.en.q, D.G.mods.reac, D.G.unlocked.plasma, D.G.defs.filter(d => d.type === 'impul').length]; delete s.en; delete s.dalles; ['gene', 'batt', 'solar', 'eol', 'reac'].forEach(k => delete s.mods[k]); s.defs = []; D.newGame(s); return [...a, D.G.en.q, D.enOn(), D.G.dalles.length]; }"""); ok(r == [77, 1, True, 1, 0, False, 0], f"sauvegarde, et partie d'avant l'énergie {r}")
        r = await J(page, """() => { const D = __DB, out = []; for (const id of ['m1', 'm2', 'm3']) { D.newGame(null, 'normal', { mission: { id } }); out.push(['gene', 'tesla', 'reac', 'plasma3'].every(k => D.hiddenNode(D.NODE[k])), D.sheetBastion().includes('Énergie'), D.sheetBastion().includes('Dalle')); } return out; }"""); ok(r == [True, False, False] * 3, f'missions : ni énergie ni dalles {r}')
        await J(page, PREP, {'sand': {'or': 1}}); r = await J(page, """() => { const D = __DB, G = D.G; D.act('sTree', {}); const s = D.SLOTS[0]; D.buildAt('tesla', s[0], s[1]); const d = G.defs[0]; G.mods.reac = 0; G.mods.batt = 0; fausse(10); zed('walker', d.x + 20, d.y); G.en.q = 0; d.acc = 0; pas(5); return [D.EN_IDS.every(k => k === 'reac' || k === 'batt' || G.mods[k] > 0), Math.round(d.st.wd / D.DEF.tesla.levels[0].dmg), G.en.q === D.enCap()]; }"""); ok(r == [True, 5, True], f'bac à sable : courant illimité avec argent illimité {r}')
        await sans_erreur(err, 'énergie')

async def t_dalles():
    """Dalles supplémentaires : places permises, prix, limite, décor déblayé, sauvegarde, pose au doigt, cartes inchangées."""
    async with page_jeu(w=390, h=760, tactile=True) as (page, err):
        r = await J(page, """() => { const D = __DB, out = []; D.META.guide = 1; D.META.nh = 1; D.META.svh = 1; for (const map of ['poste', 'raffinerie', 'carrefour', '#TANGO-482', '#ALPHA-100', '#ZULU-999']) { D.newGame(null, 'normal', { map }); const G = D.G, n0 = D.SLOTS.length, d0 = D.DECOR.length; G.bunkerLv = 2; G.money = 1e7; const L = D.dallesLibres(), prix = []; let k = 0; while (k < 9) { const L2 = D.dallesLibres(); if (!L2.length) break; const q = L2[(k * 7) % L2.length], m = G.money; if (!D.poserDalle(q[0], q[1])) break; prix.push(m - G.money); if (!D.canPlace('mgnest', q[0], q[1])) out.push('refus ' + q); k++; } const mal = L.filter(([c, r]) => D.PATH_CELLS.has(c + ',' + r) || (r < 2 && (c < 2 || c > 4)) || (Math.abs(c - D.BC.c) < 2 && Math.abs(r - D.BC.r) < 2)).length; D.saveGame(); D.newGame(D.readSave('libre')); out.push([map, L.length >= 6, k, mal, D.SLOTS.length - n0, D.DECOR.length <= d0, prix[0], prix[1] > prix[0] * 1.4]); D.newGame(null, 'normal', { map }); if (D.SLOTS.length !== n0) out.push('reste ' + map); } return out; }""")
        ok(all(isinstance(x, list) and x[1] and x[2] == 6 and x[3] == 0 and x[4] == 6 and x[5] and x[6] == 3000 and x[7] for x in r) and len(r) == 6, f'six dalles par carte, gardées en mémoire, jamais sur une route {r}')
        r = await J(page, """() => { const D = __DB; D.newGame(null, 'normal', { map: 'carrefour' }); const G = D.G; G.money = 9000; const a = [D.sheetBastion().includes('Dalle de béton')]; G.bunkerLv = 2; G.unlocked.mgnest = true; D.act('dalle', {}); const L = D.dallesLibres(), V = D.view(), st = document.getElementById('cv').getBoundingClientRect(); const q = L.find(([c, r]) => { const y = st.top + V.by + D.PY(r * 40 + 20) * V.sc; return y > st.top + 120 && y < st.bottom - 130; }); return [...a, G.placing, document.getElementById('placeBar').classList.contains('show'), [st.left + V.bx + (q[0] * 40 + 20) * V.sc, st.top + V.by + D.PY(q[1] * 40 + 20) * V.sc], D.SLOTS.length]; }"""); ok(r[0] is False and r[1] == 'dalle' and r[2], f'pas de dalle avant le bastion HESCO, puis mode pose {r}')
        await page.touchscreen.tap(r[3][0], r[3][1]); await page.wait_for_timeout(250); q = await J(page, "() => { const G = __DB.G, m = document.getElementById('slotMenu').getBoundingClientRect(); return [G.dalles.length, G.placing, !!G.slotMenu, __DB.SLOTS.length, G.money, m.left >= 0 && m.right <= 390]; }"); ok(q == [1, None, True, r[4] + 1, 6000, True], f'un appui coule la dalle et propose les tours {q}')
        for larg in (390, 340):
            await page.set_viewport_size({'width': larg, 'height': 700}); await page.wait_for_timeout(200)
            z = await J(page, """() => { const D = __DB, G = D.G; D.DEF_ORDER.forEach(t => { G.unlocked[t] = true; }); const s = D.SLOTS.find(([c, r]) => !G.defMap.has(c + ',' + r)); G.slotMenu = null; D.openSlotMenu(s[0], s[1], null); const m = document.getElementById('slotMenu'), b = m.getBoundingClientRect(), st = document.getElementById('stage').getBoundingClientRect(); return [m.querySelectorAll('button[data-type]').length, b.left >= 0 && b.right <= innerWidth, b.top >= st.top && b.bottom <= st.bottom, [...m.querySelectorAll('button')].every(e => e.scrollWidth <= e.clientWidth + 1)]; }"""); ok(z == [8, True, True, True], f'huit tours au menu, {larg} px : rien ne dépasse {z}')
        await sans_erreur(err, 'dalles')

async def t_depart():
    """L'arbalète seule au départ ; les autres armes s'ouvrent l'une après l'autre ; une ancienne partie garde son pistolet."""
    async with page_jeu() as (page, err):
        r = await J(page, """() => { const D = __DB; D.META.guide = 1; D.newGame(null, 'normal'); const G = D.G, a = () => Object.keys(G.weapons).filter(k => G.weapons[k].owned).join(); const o = [a(), G.equipped]; G.money = 1000; D.buyNode('mgnest'); o.push(D.nodeAvailable(D.NODE.mp5), D.nodeAvailable(D.NODE.glock), D.nodeAvailable(D.NODE.superTir)); const m = G.money; D.buyNode('glock'); o.push(m - G.money, a(), G.equipped, D.nodeAvailable(D.NODE.mp5)); D.buyNode('mp5'); o.push(G.equipped); return o; }""")
        ok(r == ['arba', 'arba', False, True, True, 120, 'arba,glock', 'glock', True, 'mp5'], f'arbalète seule au départ, pistolet puis PM {r}')
        r = await J(page, "() => ['m1', 'm2', 'm3', 'm4', 'm5'].map(id => { const D = __DB; if (!D.MISSIONS.some(m => m.id === id)) return 'arba'; D.newGame(null, null, { mission: { id } }); return Object.keys(D.G.weapons).filter(k => D.G.weapons[k].owned).join(); })")
        ok(all(x == 'arba' for x in r), f'missions : arbalète seule aussi {r}')
        r = await J(page, "() => { const D = __DB; D.newGame(null, 'normal'); D.G.weapons.glock.owned = true; D.G.equipped = 'glock'; D.G.wave = 3; D.saveGame(); D.newGame(null, 'normal'); D.act('continue', { slot: 'libre' }); return [D.G.weapons.glock.owned, D.G.equipped]; }")
        ok(r == [True, 'glock'], f'ancienne partie : le pistolet reste {r}')
        await sans_erreur(err, 'départ')

CHEV = r"""() => { const L = [], s = __DB.G.tv.s, q = b => [b.left / s, b.top / s, b.right / s, b.bottom / s];
  document.querySelectorAll('#treeNodes .gnode').forEach(n => { const id = n.dataset.id; L.push([id, 'case', ...q(n.getBoundingClientRect())]); n.querySelectorAll(':scope > .gcost').forEach(e => L.push([id, 'prix', ...q(e.getBoundingClientRect())])); n.querySelectorAll(':scope > .glab').forEach(e => { const g = document.createRange(); g.selectNodeContents(e); L.push([id, 'nom', ...q(g.getBoundingClientRect())]); }); });
  const o = []; for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) { const a = L[i], b = L[j]; if (a[0] !== b[0] && Math.min(a[4], b[4]) - Math.max(a[2], b[2]) > 1.5 && Math.min(a[5], b[5]) - Math.max(a[3], b[3]) > 1.5) o.push(a[0] + ' ' + a[1] + ' / ' + b[0] + ' ' + b[1]); } return o; }"""

async def t_arbre():
    """Arbre en fleur : aucun nom, prix ou case ne se chevauche, à chaque étape et à cinq zooms ; branches, achat au doigt, cadrage."""
    async with page_jeu(w=390, h=700, tactile=True) as (page, err):
        await J(page, "() => { const D = __DB; D.META.guide = 1; D.newGame(null, 'normal'); D.openTree(null); }"); await page.wait_for_timeout(300); mal = set(); tot = 0
        for n in (0, 1, 3, 6, 10, 15, 22, 30, 40, 99):
            await J(page, """n => { const D = __DB, G = D.G; for (let k = 0; k < n; k++) { const L = D.TREE.filter(x => D.nodeAvailable(x) && x.kind !== 'doct' && !D.nodeLevel(x)); if (!L.length) break; G.money = 1e6; D.buyNode(L[(k * 7) % L.length].id); } if (n > 90) G.wave = 30; D.renderAll(); }""", n)
            for z in (0.6, 0.74, 0.9, 1.1, 1.5):
                await J(page, "z => { __DB.G.tv.s = z; __DB.treeViewApply(); }", z); mal |= set(await J(page, CHEV)); tot += 1
        ok(not mal, f'aucun chevauchement sur {tot} vues {sorted(mal)[:6]}')
        r = await J(page, "() => { const D = __DB; return [D.TREE.filter(x => x.kind !== 'tech' && !D.GP[x.id]).map(x => x.id), document.querySelectorAll('#treeBr button').length, document.querySelectorAll('.gbud').length]; }")
        ok(r == [[], 5, 0], f'chaque élément a sa place, cinq branches, plus de bourgeon quand tout est découvert {r}')
        await J(page, "() => { const D = __DB; D.newGame(null, 'normal'); D.G.money = 5000; D.openTree(null); }"); await page.wait_for_timeout(400)
        await page.tap('.gnode[data-id=mgnest]'); await page.wait_for_timeout(200); await page.tap('#treeSheet [data-act=node]'); await page.wait_for_timeout(700)
        r = await J(page, "() => { const v = document.getElementById('treeView').getBoundingClientRect(), D = __DB; return [!!D.G.unlocked.mgnest, document.querySelectorAll('.gbud').length > 20, D.TREE.filter(x => x.kind !== 'tech' && x.parent === 'mgnest').filter(x => { const e = document.querySelector('.gnode[data-id=' + x.id + ']'); if (!e) return true; const b = e.getBoundingClientRect(); return b.left < v.left || b.right > v.right || b.top < v.top || b.bottom > v.bottom; }).map(x => x.id), document.querySelector('.gnode[data-id=gene] .gcost').textContent]; }")
        ok(r[0] and r[1] and r[2] == [] and 'HESCO' in r[3], f"achat au doigt, ce qui s'ouvre reste à l'écran, l'élément bloqué dit ce qui lui manque {r}")
        await J(page, "() => { const D = __DB, G = D.G; G.money = 1e6; ['sniper', 'mortar', 'muret', 'hesco', 'gene', 'tesla', 'batt'].forEach(D.buyNode); D.act('treeSel', { id: D.G.treeSel }); }"); await page.wait_for_timeout(600); await page.tap('#treeBr [data-b=ener]'); await page.wait_for_timeout(700)
        r = await J(page, "() => { const v = document.getElementById('treeView').getBoundingClientRect(); return ['mgnest', 'gene', 'tesla', 'batt', 'solar', 'impul'].map(i => { const b = document.querySelector('.gnode[data-id=' + i + ']').getBoundingClientRect(); return b.left > v.left - 2 && b.right < v.right + 2 && b.top > v.top - 2 && b.bottom < v.bottom + 2; }); }")
        ok(all(r), f'bouton de branche : toute la branche à l\'écran {r}')
        await J(page, "() => { const D = __DB; D.newGame(null, null, { mission: { id: 'm1' } }); D.G.money = 3000; D.buyNode('mgnest'); D.openTree(null); }"); await page.wait_for_timeout(300)
        r = await J(page, "() => [...document.querySelectorAll('#treeBr button')].map(b => b.dataset.b).join()"); ok(r == 'tir,appui,genie,fort', f'mission : pas de branche énergie {r}')
        await sans_erreur(err, 'arbre')

async def t_claymore():
    """Claymore : nombre selon le rang, coup dans l'axe seulement, mine tirée puis remplacée, effets dessinés, son."""
    async with page_jeu() as (page, err):
        r = await J(page, """() => { const D = __DB, o = []; D.META.guide = 1; window.requestAnimationFrame = () => 0; D.newGame(null, 'normal', { map: 'carrefour' }); const G = D.G; G.unlocked.mgnest = true; G.bunkerLv = 3; G.hp = D.bunkerMax(); [1, 2, 3].forEach(n => { G.mods.claymore = n; o.push(D.clayL().length); });
          G.mods.claymore = 2; G.wave = 9; D.startWave(); G.queue = [{ type: 'walker', path: 0, gap: 1 }]; G.spawnT = 1e6; G.zombies = []; const bc = D.mapOf('carrefour').bc, BX = bc[0] * 40 + 20, BY = bc[1] * 40 + 20; for (let i = 0; i < 12; i++) D.spawnZombie('walker', 0, 50); G.zombies.forEach((z, i) => { const a = i / 12 * 6.283; z.x = BX + Math.cos(a) * 62; z.y = BY + Math.sin(a) * 62; z.stun = 1e5; z.atBase = true; z.hp = z.maxHp = 5000; });
          const L = D.DEF && G.zombies.slice(); D.clayTir(L[0], { dmg: 300, r: 85, cd: 8 }); o.push(L.map((z, i) => z.hp < 5000 ? i : -1).filter(i => i >= 0).join(), G.ms.clayCd, D.CLAYS.length, L[0].sec === G.time, G.ms.clayI >= 0);
          L.forEach(z => { z.hp = 10; }); D.clayTir(L[6], { dmg: 300, r: 85, cd: 8 }); o.push(L.filter(z => z.dead).length, G.texts.some(q => / fauchés$/.test(q.s || ''))); for (let i = 0; i < 12; i++) { D.updateFx(1 / 30); D.draw(); } for (let i = 0; i < 60; i++) D.updateFx(1 / 30); o.push(D.CLAYS.length); return o; }""")
        ok(r[:3] == [4, 6, 8], f'quatre, six puis huit mines {r[:3]}'); ok(r[3] == '0,1,11' and r[4] == 8 and r[5] == 1 and r[6] and r[7], f'seuls les zombies dans l\'axe sont touchés {r[3:8]}'); ok(r[8] == 3 and r[9] and r[10] == 0, f'trois fauchés, annoncés, et l\'effet s\'éteint {r[8:]}')
        await sans_erreur(err, 'claymore')

async def t_points():
    """Trajet des rescapés : points entiers, jamais sous le portrait ni collés ; la carte glisse pour montrer tout le trajet au-dessus de l'appel."""
    async with page_jeu(w=390, h=690) as (page, err):
        r = await J(page, """() => { const D = __DB, o = { n: 0, bord: 0, portrait: 0, colles: 0 }; D.META.guide = 1; for (const m of ['carrefour', 'poste', 'raffinerie', '#TEST-1', '#TEST-2', '#TEST-3', '#TEST-4', '#TEST-5', '#TEST-6']) { D.newGame(null, 'normal', { map: m }); for (const w of [3, 9, 16, 26]) for (let s = 0; s < 4; s++) D.svDeux(w, D.seeded(m + w + s)).forEach(q => { const P = q.pts, x = Math.max(13, Math.min(347, P[1][0])), y = Math.max(D.PY(0) + 13, Math.min(D.PY(520) - 13, D.PY(P[1][1]))); q.st.forEach((i, k) => { const [a, b] = P[i]; o.n++; if (a < 14 || a > 346 || b < 14 || b > 506) o.bord++; if (Math.hypot(a - x, D.PY(b) - y) < 20) o.portrait++; if (k && Math.hypot(a - P[q.st[k - 1]][0], D.PY(b) - D.PY(P[q.st[k - 1]][1])) < 15) o.colles++; }); }); } return o; }""")
        ok(r['n'] > 300 and not (r['bord'] or r['portrait'] or r['colles']), f'points toujours lisibles {r}')
        r = await J(page, """async () => { const D = __DB, o = [], pause = t => new Promise(f => setTimeout(f, t)); D.newGame(null, 'normal', { map: 'raffinerie' }); const G = D.G; G.unlocked.mgnest = true; for (let s = 0; s < 5; s++) { G.wave = 7; G.seed = 900 + s; G.svNext = null; D.svPrevoir(true); D.renderAll(); for (const k of [0, 1]) { if (!G.svNext.c[k]) continue; G.svNext.k = k; G.radio = 1; D.renderAll(); await pause(900); const v = D.view(), h = document.getElementById('radio').getBoundingClientRect().top - document.getElementById('cv').getBoundingClientRect().top; o.push(Math.round(h - Math.max(...G.svNext.c[k].rt.st.map(i => v.by + D.PY(G.svNext.c[k].rt.pts[i][1]) * v.sc)))); } } const a = D.view().by; G.radio = 0; D.renderAll(); await pause(900); o.push(Math.abs(D.view().by - D.view0().by) < 0.5); return o; }""")
        ok(all(x is True or x > 6 for x in r), f'trajet entier au-dessus du panneau, carte remise en place ensuite {r}')
        await sans_erreur(err, 'points')

async def t_ecrans():
    """Tous les écrans s'affichent, y compris sur un petit téléphone, sans débordement horizontal."""
    for w, h in [(390, 760), (340, 600)]:
        async with page_jeu(w=w, h=h) as (page, err):
            for k in ['title', 'diff', 'camp', 'daily', 'hq', 'goals', 'reglages', 'aide', 'best']:
                r = await J(page, "(k) => { __DB.showOverlay(k); const o = document.querySelector('#overlay .ov'); return o.scrollWidth - o.clientWidth; }", k)
                if r > 1: ok(False, f'{k} déborde de {r} px en {w} px')
            await J(page, "() => { __DB.newGame(null, 'normal'); __DB.G.money = 9999; }")
            await J(page, "() => { __DB.openTree(); }"); await page.wait_for_timeout(100); await J(page, "() => { __DB.closeTree(); }")
            await sans_erreur(err, f'écrans en {w} px')

async def main():
    noms = sys.argv[1:] or [k[2:] for k in globals() if k.startswith('t_')]
    t0 = time.time()
    for n in noms:
        print('==', n, flush=True)
        try: await globals()['t_' + n]()
        except Exception as e: ok(False, f'{n} : arrêt sur {type(e).__name__} {str(e)[:300]}')
    rates = [q for c, q in BILAN if not c]
    print(f"\n{len(BILAN) - len(rates)}/{len(BILAN)} vérifications réussies en {time.time() - t0:.0f} s" + (' | RATÉS : ' + ' ; '.join(rates) if rates else ''))
    sys.exit(1 if rates else 0)
if __name__ == '__main__':
    asyncio.run(main())
