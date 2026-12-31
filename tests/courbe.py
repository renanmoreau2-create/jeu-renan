"""Courbe de tension : moyenne par vague sur N parties (pertes, profondeur atteinte, argent en banque, puissance / repère).
   python3 tests/courbe.py <diff|m1..> <plan> <achats toutes les N vagues> <jusqu'à la vague> <parties>"""
import asyncio, sys, json
from commun import *

async def une(cible, plan, chaque, fin):
    async with page_jeu() as (page, err):
        await page.add_script_tag(path=os.path.join(RACINE, 'tests', 'joueur.js'))
        await page.evaluate("() => { window.requestAnimationFrame = () => 0; }")
        if cible.startswith('m'):
            m, _, ch = cible.partition(':')
            await page.evaluate("([m, ch]) => __DB.newGame(null, 'normal', { mission: { id: m, ch: ch || null } })", [m, ch])
        else:
            await page.evaluate("(d) => __DB.newGame(null, d)", cible)
        out = []
        for i in range(fin):
            r = await page.evaluate("""([plan, buy]) => { const G = __DB.G, m0 = G.money; if (buy) JOUEUR.acheter(plan); const bank = G.money, p = __DB.firepower() / __DB.advisedPower(G.wave + 1);
              const r = JOUEUR.vague(); r.bank = Math.round(bank); r.gagne = Math.round(__DB.G.money - bank); r.p = p; r.depth = __DB.G.lastDepth; return r; }""", [plan, i % chaque == 0])
            out.append(r)
            if r['mort'] or await page.evaluate("() => __DB.G.mission && __DB.G.won"): break
        return out, err

async def main():
    cible, plan, chaque, fin, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    W = {}
    for k in range(n):
        out, err = await une(cible, plan, chaque, fin)
        if err: print('ERREURS', err[:3])
        for r in out: W.setdefault(r['w'], []).append(r)
    print(f'{cible} {plan} achats/{chaque} : {n} parties')
    print('vague parties mort%  perte moy  max  profondeur  banque  gagne  puiss/repere duree')
    moy = lambda L, k: sum(x[k] for x in L) / len(L)
    for w in sorted(W):
        L = W[w]
        print(f"{w:4d} {len(L):5d} {100*sum(x['mort'] for x in L)/n:6.0f} {moy(L,'lost'):8.1f} {max(x['lost'] for x in L):6.0f} {moy(L,'depth'):9.2f} {moy(L,'bank'):10.0f} {moy(L,'gagne'):8.0f} {moy(L,'p'):8.2f} {moy(L,'t'):7.0f}s")
asyncio.run(main())
