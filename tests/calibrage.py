"""Parties jouées par le joueur automatique.
   python3 tests/calibrage.py <diff|m1|m2|m3> <plan> <achats toutes les N vagues> <jusqu'à la vague> <parties>"""
import asyncio, json, sys
from commun import *

async def partie(cible, plan, chaque, fin, url=None):
    async with page_jeu(url=url) as (page, err):
        await page.add_script_tag(path=os.path.join(RACINE, 'tests', 'joueur.js'))
        await page.evaluate("""() => { window.requestAnimationFrame = () => 0; }""")
        if cible.startswith('m'):
            m, _, ch = cible.partition(':')
            await page.evaluate("([m, ch]) => __DB.newGame(null, 'normal', { mission: { id: m, ch: ch || null } })", [m, ch])
        else:
            await page.evaluate("(d) => __DB.newGame(null, d)", cible)
        out = []
        for i in range(fin):
            r = await page.evaluate("""([plan, buy]) => { if (buy) JOUEUR.acheter(plan); return JOUEUR.vague(); }""", [plan, i % chaque == 0])
            out.append(r)
            if r['mort'] or await page.evaluate("() => __DB.G.mission && __DB.G.won"):
                break
        etoiles = await page.evaluate("() => __DB.G.mission && __DB.G.won ? __DB.G.stars : null")
        return out, etoiles, err

def resume(out, etoiles):
    der = out[-1]
    durs = [f"{x['w']}:{x['lost']}" for x in out if x['lost'] >= 5]
    return f"{'MORT v' + str(der['w']) if der['mort'] else 'tient ' + str(der['w'])}{' ' + str(etoiles) + ' etoiles' if etoiles else ''} | pertes {' '.join(durs) or 'aucune'} | duree {sum(x['t'] for x in out) // 60} min | rates {sum(x['miss'] for x in out) // max(1, len(out))} % | argent {der['m']}"

async def main():
    cible = sys.argv[1] if len(sys.argv) > 1 else 'normal'
    plan = sys.argv[2] if len(sys.argv) > 2 else 'equilibre'
    chaque = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    fin = int(sys.argv[4]) if len(sys.argv) > 4 else 28
    n = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    for k in range(n):
        out, et, err = await partie(cible, plan, chaque, fin)
        print(cible, plan, f'achats/{chaque}', resume(out, et), 'ERREURS ' + str(err[:3]) if err else '', flush=True)
if __name__ == '__main__':
    asyncio.run(main())
