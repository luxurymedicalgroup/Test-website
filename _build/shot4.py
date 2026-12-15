import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1440,'height':900})
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file:///home/claude/build/out/index.html'); await pg.wait_for_timeout(2500)
        await pg.screenshot(path='p_home.png')
        await pg.evaluate("window.scrollTo(0,1900)"); await pg.wait_for_timeout(1500); await pg.screenshot(path='p_home2.png')
        await pg.goto('file:///home/claude/build/out/memberships-pricing/index.html'); await pg.wait_for_timeout(1500); await pg.screenshot(path='p_mem.png')
        m=await b.new_page(viewport={'width':390,'height':844}); await m.goto('file:///home/claude/build/out/index.html'); await m.wait_for_timeout(1200); await m.screenshot(path='p_mob.png')
        print(errs)
        await b.close()
asyncio.run(main())
