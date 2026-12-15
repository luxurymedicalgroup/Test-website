import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1440,'height':900}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file:///home/claude/build/out/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("window.scrollTo(0,700)"); await pg.wait_for_timeout(2200)
        await pg.mouse.move(400,700); await pg.wait_for_timeout(300)
        await pg.screenshot(path='q1.png')
        await pg.evaluate("window.scrollTo(0,1500)"); await pg.wait_for_timeout(1500); await pg.mouse.move(700,500); await pg.wait_for_timeout(500); await pg.screenshot(path='q2.png')
        await pg.goto('file:///home/claude/build/out/memberships-pricing/index.html'); await pg.wait_for_timeout(1200); await pg.evaluate("window.scrollTo(0,350)"); await pg.wait_for_timeout(1000); await pg.screenshot(path='q3.png')
        print(errs); await b.close()
asyncio.run(main())
