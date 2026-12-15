import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1440,'height':900})
        await pg.goto('file:///home/claude/build/out/index.html'); await pg.wait_for_timeout(2500)
        await pg.screenshot(path='hero.png')
        print(await pg.evaluate("Array.from(document.querySelectorAll('video')).map(v=>[v.currentSrc.split('/').pop(), v.muted, v.paused, v.currentTime.toFixed(1)])"))
        m=await b.new_page(viewport={'width':390,'height':844}); await m.goto('file:///home/claude/build/out/index.html'); await m.wait_for_timeout(800)
        await m.screenshot(path='hero_m.png', full_page=False)
        await b.close()
asyncio.run(main())
