import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1440,'height':900}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        out={}
        for path,n in [('index.html','home'),('learn/index.html','learn'),('faq/index.html','faq'),('performance/index.html','perf'),('first-responders/index.html','fr'),('learn/semaglutide-vs-tirzepatide/index.html','svt')]:
            await pg.goto('file:///home/claude/build/out/'+path); await pg.wait_for_timeout(500)
            await pg.evaluate("document.querySelectorAll('.reveal').forEach(e=>{e.classList.add('in');e.style.transition='none'})"); await pg.wait_for_timeout(150)
            out[n]=await pg.evaluate("[document.querySelector('header').getBoundingClientRect().height, document.querySelectorAll('a[data-topic]').length, document.querySelectorAll('details').length]")
            await pg.screenshot(path='z_'+n+'.png', full_page=True)
        print(out, errs); await b.close()
asyncio.run(main())
