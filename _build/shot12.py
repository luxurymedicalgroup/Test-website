import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1440,'height':900}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        for path,n in [('peptide-library/index.html','lib'),('peptide-library/bpc-157/index.html','bpc')]:
            await pg.goto('file:///home/claude/build/out/'+path); await pg.wait_for_timeout(700)
            await pg.evaluate("document.querySelectorAll('.reveal').forEach(e=>{e.classList.add('in');e.style.transition='none'})"); await pg.wait_for_timeout(200)
            await pg.screenshot(path=n+'.png', full_page=True)
        # check related link resolves
        href=await pg.evaluate("Array.from(document.querySelectorAll('a')).filter(a=>a.textContent.trim()==='TB-500').map(a=>a.href)[0]")
        print(errs, href); await b.close()
asyncio.run(main())
