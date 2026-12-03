# Renders the pictures for posts from kit.html with a headless Chrome: python3 render.py
import asyncio, subprocess, time, os
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
JOBS = [('front-page', 'edition=3'), ('front-page-with-the-governments-words', 'edition=3&quotes=1'), ('front-page-nuclear', 'edition=8'), ('teaser-1', 'tease=1'), ('teaser-2', 'tease=2'), ('teaser-3', 'tease=3')]
async def main():
    srv = subprocess.Popen(['python3', '-m', 'http.server', '8767', '--directory', HERE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
            for shape, (w, h) in (('square', (1080, 1080)), ('upright', (1080, 1350))):
                pg = await b.new_page(viewport={'width': w, 'height': h})
                for name, query in JOBS:
                    await pg.goto('http://localhost:8767/kit.html?' + query); await pg.wait_for_timeout(500)
                    await pg.screenshot(path=os.path.join(HERE, 'out', f'{name}-{shape}.png'))
            await b.close()
    finally: srv.terminate()
asyncio.run(main())
