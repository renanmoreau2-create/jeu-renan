"""Tableau de difficulté : taux de victoire et relief des pertes, par profil de joueur automatique.
   python3 tests/bilan.py <parties> <cas ...>   cas = cible/plan/achats   ex. normal/equilibre/2 m1/equilibre/1 m2:genie/genie/1"""
import asyncio, sys
from commun import *
from calibrage import partie

async def main():
    n = int(sys.argv[1]); cas = sys.argv[2:]
    sem = asyncio.Semaphore(2)
    async def une(c):
        cible, plan, a = c.split('/')
        fin = {'m1': 12, 'm2': 14, 'm3': 15}.get(cible.split(':')[0], 25)
        async with sem:
            out, et, err = await partie(cible, plan, int(a), fin)
            if err: print('ERREURS', c, err[:2])
            return out, et, fin
    for c in cas:
        L = await asyncio.gather(*[une(c) for _ in range(n)])
        fin = L[0][2]
        gagne = [x for x in L if not x[0][-1]['mort'] and x[0][-1]['w'] >= fin]
        morts = sorted(x[0][-1]['w'] for x in L if x[0][-1]['mort'])
        p5 = sum(sum(1 for r in x[0] if r['lost'] >= 5) for x in L) / n
        p20 = sum(sum(1 for r in x[0] if r['lost'] >= 20) for x in L) / n
        tot = sum(sum(min(100, r['lost']) for r in x[0]) for x in L) / n
        et = [x[1] for x in L if x[1]]
        print(f"{c:28s} victoires {len(gagne):2d}/{n}  morts {morts or '-'}  vagues a 5 %+ : {p5:.1f}  a 20 %+ : {p20:.1f}  pertes cumulees {tot:.0f} %" + (f"  etoiles {sorted(et)}" if et else ''), flush=True)
asyncio.run(main())
