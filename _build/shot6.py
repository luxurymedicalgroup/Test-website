import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1440,'height':900}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        for path,n in [('learn/index.html','l'),('learn/glp-1-and-peptides-research/index.html','a1'),('learn/exercise-and-nutrition-on-glp-1/index.html','a2')]:
            await pg.goto('file:///home/claude/build/out/'+path); await pg.wait_for_timeout(800)
            await pg.evaluate("document.querySelectorAll('.reveal').forEach(e=>e.classList.add('in'))")
            await pg.screenshot(path=f'{n}.png', full_page=True)
        print(errs); await b.close()
asyncio.run(main())
