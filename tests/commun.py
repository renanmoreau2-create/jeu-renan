"""Outils communs des tests de Dernier Bastion (Playwright, Chrome sans affichage).
   Lancer depuis n'importe où : python3 tests/regression.py"""
import os
from contextlib import asynccontextmanager
from playwright.async_api import async_playwright

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JEU = os.environ.get('JEU', 'file://' + os.path.join(RACINE, 'index.html'))
CHROME = os.environ.get('CHROME', '/usr/bin/google-chrome')
ARGS = ['--no-sandbox', '--disable-background-networking', '--disable-component-update', '--disable-sync',
        '--no-first-run', '--disable-default-apps', '--disable-extensions', '--autoplay-policy=no-user-gesture-required']
SORTIE = os.environ.get('SORTIE', '/home/claude/out')


@asynccontextmanager
async def page_jeu(w=390, h=760, dpr=2, tactile=False, url=None, garder=False, scores='', avant=''):
    """Ouvre le jeu dans une page neuve (stockage vidé). Rend (page, erreurs).
       scores : adresse du service de classement ; vide par défaut, pour qu'un essai n'écrive jamais dans le vrai.
       avant : code à exécuter avant celui du jeu."""
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=ARGS)
        ctx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dpr, has_touch=tactile, is_mobile=tactile)
        page = await ctx.new_page()
        await page.add_init_script(f"window.__SCORES = '{scores}'; window.__QUALITE = 0;" + avant)
        err = []
        page.on('pageerror', lambda e: err.append(str(e)))
        page.on('console', lambda m: err.append('console : ' + m.text) if m.type == 'error' and 'net::' not in m.text else None)
        await page.goto(url or JEU)
        await page.wait_for_timeout(250)
        if not garder:
            await page.evaluate('() => localStorage.clear()')
            await page.reload()
            await page.wait_for_timeout(350)
        page.ctx_jeu = ctx
        try:
            yield page, err
        finally:
            await b.close()
