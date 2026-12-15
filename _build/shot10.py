import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1440,'height':900}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file:///home/claude/build/out/locations/index.html'); await pg.wait_for_timeout(800)
        await pg.evaluate("document.querySelectorAll('.reveal').forEach(e=>{e.classList.add('in');e.style.transition='none'})"); await pg.wait_for_timeout(300)
        await pg.screenshot(path='loc.png', full_page=True); print(errs); await b.close()
asyncio.run(main())
