from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import json,re,sys

W=Path(__file__).resolve().parent
R=W.parents[1]
path=R/'C_Language'/'DS.html'
s=BeautifulSoup(path.read_text(encoding='utf-8'),'html.parser')
ids=[e['id'] for e in s.select('[id]')]
assert len(ids)==len(set(ids))
assert [int(e['data-page']) for e in s.select('.source-section')]==list(range(1,132))
assert len(s.select('.question'))==217
assert [e['id'] for e in s.select('.question')]==[f'ex{i:03}' for i in range(1,218)]
assert len(s.select('.lab-mount'))==26
for a in s.select('a[href^="#"]'):assert a['href'][1:] in ids,a
assert not s.select('iframe,embed,object,img')
assert not [a for a in s.select('a[href]') if '.pdf' in a['href'].lower()]
result=[]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1050},reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(path.as_uri())
    assert page.locator('.lab-mount[data-ready="true"]').count()==26
    assert page.locator('.lab-mount[data-ready="error"]').count()==0
    assert not errors,errors
    result.append('131 page topics in exact order; 217 ordered examples; all links and 26 labs initialized; no PDF/image dependency')
    page.screenshot(path=str(W/'desktop.png'))
    # Every next-step lab must be able to complete and restart.
    for host in page.locator('.lab-mount').all():
        end=host.get_by_role('button',name='Show final state',exact=True)
        if end.count():
            end.click()
            assert 'Step' in host.locator('.lab-result').inner_text()
            host.get_by_role('button',name='Reset',exact=True).click()
    result.append('All step-by-step labs complete and reset')
    def lab(name):return page.locator(f'[data-lab="{name}"]')
    # Independently expected terminal outcomes.
    for method,expected in [('linear','18'),('quadratic','17'),('double','26')]:
        host=lab('hash');host.locator('select').first.select_option(method);host.get_by_role('button',name='Show final state',exact=True).click()
        assert f'collisions so far: {expected}' in host.locator('.lab-result').inner_text()
    lab('logic').get_by_role('button',name='Show final state',exact=True).click()
    assert 'l=2' in lab('logic').locator('.lab-canvas').inner_text()
    for variant,expected in [('k','l=3'),('i','j=-1')]:
        lab('logic').locator('select').select_option(variant)
        lab('logic').get_by_role('button',name='Show final state',exact=True).click()
        assert expected in lab('logic').locator('.lab-canvas').inner_text()
    lab('postfix').get_by_role('button',name='Show final state',exact=True).click()
    assert 'Final result: 19' in lab('postfix').locator('.lab-result').inner_text()
    lab('fib').get_by_role('button',name='Show final state',exact=True).click()
    assert 'Total calls: 25' in lab('fib').locator('.lab-result').inner_text()
    assert 'Total additions: 12' in lab('fib').locator('.lab-result').inner_text()
    assert 'Maximum edge-height for 20 nodes: 5' in lab('avl-height').locator('.lab-result').inner_text()
    for variant in ['LL','RR','LR','RL']:
        lab('avl').locator('select').select_option(variant)
        lab('avl').get_by_role('button',name='Show final state',exact=True).click()
        assert 'rotation' in lab('avl').locator('.lab-result').inner_text().lower()
    for expr,expected in [('a+b*c','a b c * +'),('d^((a-c)*(b+f))^(e/g)','d a c - b f + * e g / ^ ^')]:
        lab('expression').locator('input').fill(expr)
        lab('expression').get_by_role('button',name='Convert / restart',exact=True).click()
        lab('expression').get_by_role('button',name='Show final state',exact=True).click()
        assert expected in lab('expression').locator('.lab-result').inner_text()
    result.append('Hash collisions 18/17/26, short-circuit variants, postfix 19, Fibonacci 25 calls/12 adds, AVL rotations/height and exponent associativity verified')
    # Circular wrap and overflow.
    host=lab('queue')
    for item in ['g','h','i']:
        host.locator('input').fill(item);host.get_by_role('button',name='Enqueue',exact=True).click()
    assert 'R=2' in host.locator('.lab-result').inner_text()
    host.get_by_role('button',name='Enqueue',exact=True).click()
    assert 'Overflow' in host.locator('.lab-result').inner_text()
    host.get_by_role('button',name='Dequeue',exact=True).click()
    assert 'Removed d' in host.locator('.lab-result').inner_text()
    host=lab('two-stacks')
    for item in ['a','b','c']:
        host.locator('input').fill(item);host.get_by_role('button',name='Enqueue',exact=True).click()
    host.get_by_role('button',name='Dequeue',exact=True).click()
    assert 'dequeue a' in host.locator('.lab-result').inner_text()
    host=lab('heap')
    for _ in range(7):host.get_by_role('button',name='Insert next source key',exact=True).click()
    assert 'Minimum: 10' in host.locator('.lab-result').inner_text()
    host.get_by_role('button',name='Extract minimum',exact=True).click()
    assert 'Minimum: 15' in host.locator('.lab-result').inner_text()
    result.append('Circular queue wrap/overflow, two-stack FIFO and min-heap insertion/removal')
    # Practice, ordering, storage, filtering and deep links.
    page.goto(path.as_uri()+'#ex001')
    assert page.locator('#ex001').evaluate('(el)=>el.open')
    card=page.locator('#ex001')
    card.locator('.answer-input').fill('My traversal prediction')
    card.locator('.mastery').click();card.locator('.bookmark').click()
    page.reload()
    assert card.locator('.answer-input').input_value()=='My traversal prediction'
    assert card.locator('.mastery').get_attribute('aria-pressed')=='true'
    assert card.locator('.bookmark').get_attribute('aria-pressed')=='true'
    page.locator('#practice-filter').select_option('bookmarks')
    assert page.locator('.question:not([hidden])').count()==1
    page.locator('#clear-filters').click()
    page.locator('#notes-search').fill('nonexistent-topic-xyz')
    assert page.locator('#no-results').is_visible()
    page.locator('#clear-filters').click()
    page.locator('button[data-mode="notes"]').click();assert not card.is_visible()
    page.locator('button[data-mode="all"]').click()
    page.goto(path.as_uri()+'#p131')
    assert page.locator('#p131').is_visible()
    result.append('Predictions, bookmarks, mastery and persistence; filters, view modes and final-page deep link')
    for width,height in [(390,844),(768,1024),(1440,1050)]:
        page.set_viewport_size({'width':width,'height':height})
        for anchor in ['top','p001','p041','p090','p124']:
            page.goto(path.as_uri()+'#'+anchor)
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,anchor)
        if width==390:page.screenshot(path=str(W/'mobile.png'))
    # Theme must continue to work with the shared site assets.
    page.locator('[data-theme-toggle]').click()
    assert page.locator('html').get_attribute('data-theme')=='dark'
    page.screenshot(path=str(W/'dark.png'))
    assert not errors,errors
    result.append('390px phone, tablet and desktop layouts; shared dark mode; no browser errors')
    page.evaluate("window.dispatchEvent(new Event('beforeprint'))")
    assert page.locator('.question:not([open])').count()==0
    page.emulate_media(media='print')
    page.pdf(path=str(W/'print-preview.pdf'),format='A4',print_background=True)
    result.append('Printable complete notes with revealed solutions')
    browser.close()
(W/'verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
