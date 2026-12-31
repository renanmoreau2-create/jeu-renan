"""Tests de non-régression : parcours réels à la souris et au doigt, sauvegardes, menus, vagues.
   python3 tests/regression.py [nom ...]   (sans nom : tous)"""
import asyncio, sys, time
from commun import *

BILAN = []
def ok(cond, quoi):
    BILAN.append((bool(cond), quoi)); print(('  ok   ' if cond else '  RATE ') + quoi, flush=True)

J = lambda page, js, *a: page.evaluate(js, *a)
async def bot(page): await page.add_script_tag(path=os.path.join(RACINE, 'tests', 'joueur.js'))
async def case(page, c, r):
    """Position à l'écran du centre d'une case de la carte."""
    return await J(page, "([c, r]) => { const v = __DB.view(), b = document.getElementById('cv').getBoundingClientRect(); return [b.left + v.bx + (c * 40 + 20) * v.sc, b.top + v.by + ((r * 40 + 20) * 0.8 + 50) * v.sc]; }", [c, r])
async def sans_erreur(err, quoi): ok(not err, quoi + ' sans erreur' + (' : ' + str(err[:2]) if err else ''))

async def t_premiere_partie():
    """De l'accueil à la fin de la première vague, uniquement avec des appuis."""
    async with page_jeu(tactile=True) as (page, err):
        await page.tap('#overlay [data-act=new]'); await page.tap('#overlay [data-d=normal]'); await page.wait_for_timeout(300)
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

async def t_ecrans():
    """Tous les écrans s'affichent, y compris sur un petit téléphone, sans débordement horizontal."""
    for w, h in [(390, 760), (340, 600)]:
        async with page_jeu(w=w, h=h) as (page, err):
            for k in ['title', 'diff', 'camp', 'daily', 'hq', 'goals', 'reglages']:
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
