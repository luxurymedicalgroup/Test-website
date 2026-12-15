import sys, asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width':1440,'height':900})
        errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        for path,name,full in [('index.html','home',False),('learn/retatrutide-fda-approval-status/index.html','reta',False),('patient-tools/dosing-calculator/index.html','calc',False),('partners/index.html','partners',False)]:
            await pg.goto('file:///home/claude/build/out/'+path)
            await pg.wait_for_timeout(600)
            await pg.screenshot(path=f'/home/claude/build/{name}.png', full_page=full)
        m = await b.new_page(viewport={'width':390,'height':844})
        await m.goto('file:///home/claude/build/out/index.html'); await m.wait_for_timeout(500)
        await m.screenshot(path='/home/claude/build/mobile.png')
        await pg.goto('file:///home/claude/build/out/patient-tools/dosing-calculator/index.html')
        print('units', await pg.text_content('#calc-units'), errs)
        await b.close()
asyncio.run(main())
