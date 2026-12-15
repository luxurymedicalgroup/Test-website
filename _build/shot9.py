import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w in (1440,1280):
            pg=await b.new_page(viewport={'width':w,'height':300}); await pg.goto('file:///home/claude/build/out/index.html'); await pg.wait_for_timeout(600)
            h=await pg.evaluate("document.querySelector('header').getBoundingClientRect().height"); print(w,h)
            await pg.screenshot(path=f'hdr{w}.png')
        await b.close()
asyncio.run(main())
