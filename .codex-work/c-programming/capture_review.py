from pathlib import Path
from playwright.sync_api import sync_playwright

work=Path(__file__).resolve().parent
uri=(work.parents[1]/'C_Language'/'Programming.html').as_uri()
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    page=browser.new_page(viewport={'width':390,'height':844},reduced_motion='reduce')
    page.goto(uri)
    page.wait_for_function('document.querySelector("#int-result").textContent.length > 0')
    page.evaluate('window.scrollTo(0,0)')
    page.screenshot(path=str(work/'mobile-top.png'))
    print('Mobile:',page.evaluate('({scroll:scrollY,width:innerWidth,overflow:document.documentElement.scrollWidth})'))
    page.goto(uri+'#pointers')
    page.screenshot(path=str(work/'mobile-topic.png'))
    page.set_viewport_size({'width':1440,'height':1050})
    page.goto(uri+'#q074')
    page.screenshot(path=str(work/'desktop-question.png'))
    browser.close()
