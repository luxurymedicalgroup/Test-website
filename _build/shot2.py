import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1440,'height':900})
        await pg.goto('file:///home/claude/build/out/about/index.html'); await pg.wait_for_timeout(500)
        await pg.screenshot(path='about.png', full_page=True)
        await pg.goto('file:///home/claude/build/out/index.html'); await pg.wait_for_timeout(500)
        el=await pg.query_selector('section[aria-label="Our story"]'); await el.screenshot(path='video.png')
        await b.close()
asyncio.run(main())
