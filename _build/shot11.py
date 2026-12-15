import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1440,'height':900})
        await pg.goto('file:///home/claude/build/out/index.html'); await pg.wait_for_timeout(600)
        await pg.evaluate("document.querySelectorAll('.reveal').forEach(e=>{e.classList.add('in');e.style.transition='none'})")
        el=await pg.query_selector('h3:text("Injury recovery")'); sec=await el.evaluate_handle("e=>e.closest('section')")
        await sec.as_element().screenshot(path='cards.png'); await b.close()
asyncio.run(main())
