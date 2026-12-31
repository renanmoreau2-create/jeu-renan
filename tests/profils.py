"""Difficulté vue par cinq profils de joueurs automatiques.
   python3 tests/profils.py <parties> <difficultés> <profils> ['réglages d'alerte en JSON'] [dernière vague]
   ex. : python3 tests/profils.py 10 normal,cauchemar moyen,applique,confirme,aguerri
   CARTES=poste,#TANGO-482 devant la commande : autres cartes que le carrefour.
   nul : achète une vague sur trois ; moyen : une sur deux ; applique : à chaque vague ;
   confirme : choisit ses cartes et achète pendant l'assaut ; aguerri : en plus, cible et tous les bonus du Quartier général."""
import asyncio, json, sys
from commun import *
P={'moyen':({},2),'applique':({},1),'confirme':({'cartes':1,'pendant':1},1),'aguerri':({'cartes':1,'cible':1,'qg':3,'pendant':1},1),'nul':({},3)}
async def partie(diff,nom,al,fin,extra='',plan='equilibre',carte=None):
    o,ch=P[nom]; o=dict(o,carte=carte) if carte else o
    async with page_jeu(url=os.environ.get('URLJEU')) as (page, err):
        for f in ['joueur.js','expert.js']: await page.add_script_tag(path=os.path.join(RACINE,'tests',f))
        await page.evaluate("([al, x]) => { window.requestAnimationFrame = () => 0; if (al) Object.keys(al).forEach(k => Object.assign(__DB.AL[k], al[k])); if (x) (0, eval)(x); }", [al, extra])
        await page.evaluate("([d, o]) => EXPERT.commencer(d, o)", [diff,o]); out=[]
        for i in range(fin):
            out.append(await page.evaluate("([p, a]) => { if (a) JOUEUR.acheter(p); const r = EXPERT.vague(p); r.al = __DB.alLv ? __DB.alLv() : 0; return r; }", [plan, i%ch==0]))
            if out[-1]['mort']: break
        return out, err
async def groupe(n,diff,nom,al=None,fin=25,extra='',plan='equilibre',detail=True,carte=None):
    sem=asyncio.Semaphore(3)
    async def une():
        async with sem: return await partie(diff,nom,al,fin,extra,plan,carte)
    L=await asyncio.gather(*[une() for _ in range(n)]); E=[e for _,e in L if e]; X=[x for x,_ in L]
    if E: print('ERREURS',E[0][:2])
    v=sum(1 for x in X if not x[-1]['mort']); m=sorted(x[-1]['w'] for x in X if x[-1]['mort']); w={}
    for x in X:
        for q in x: w.setdefault(q['w'],[]).append(q)
    me=lambda a: sum(a)/len(a); tot=sum(sum(min(100,q['lost']) for q in x) for x in X)/n
    print(f"{(carte or 'carrefour'):12s} {diff:9s} {nom:9s} victoires {v:2d}/{n}  morts {m or '-'}  pertes cumulees {tot:4.0f} %")
    if detail:
        print('     pertes  ',' '.join(f"{k}:{me([min(100,q['lost']) for q in a]):.0f}" for k,a in sorted(w.items()) if me([min(100,q['lost']) for q in a])>=1))
        print('     alerte  ',' '.join(f"{me([q['al'] for q in a]):.0f}" for k,a in sorted(w.items())),flush=True)
    return X
async def main():
    n=int(sys.argv[1]); al=json.loads(sys.argv[4]) if len(sys.argv)>4 and sys.argv[4] else None; fin=int(sys.argv[5]) if len(sys.argv)>5 else 25
    for c in (os.environ.get('CARTES') or 'carrefour').split(','):
        for d in sys.argv[2].split(','):
            for nom in sys.argv[3].split(','): await groupe(n,d,nom,al,fin,carte=c)
if __name__=='__main__': asyncio.run(main())
