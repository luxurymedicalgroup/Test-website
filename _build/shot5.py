import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        m=await b.new_page(viewport={'width':390,'height':844}); errs=[]; m.on('pageerror',lambda e:errs.append(str(e)))
        await m.goto('file:///home/claude/build/out/index.html'); await m.wait_for_timeout(1200); await m.screenshot(path='p_mob.png')
        await m.click('.menu-btn'); await m.wait_for_timeout(300); await m.screenshot(path='p_mob_open.png'); print(errs)
        await b.close()
asyncio.run(main())
