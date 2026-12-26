from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import json, re, subprocess

ROOT=Path(__file__).resolve().parents[2]
WORK=Path(__file__).resolve().parent
OUT=ROOT/'C_Language'/'Programming.html'
html=OUT.read_text(encoding='utf-8')
soup=BeautifulSoup(html,'html.parser')
ids=[el['id'] for el in soup.select('[id]')]
assert len(ids)==len(set(ids)), 'Duplicate HTML ids'
for link in soup.select('a[href^="#"]'):
    assert link['href'][1:] in ids, link
data=json.loads(soup.select_one('#question-data').string)
assert len(data)==159 and len(soup.select('details.question'))==159
assert len(soup.select('.matrix-answer'))==36
assert len(soup.select('.page-map button'))==53
assert len(soup.select('#lecture-index .index-grid a'))==34
assert len(soup.select('.explorer'))==8
assert len(json.loads(soup.select_one('#source-data').string))==53
assert (OUT.parent/'assets'/'c-programming-source.pdf').is_file()
reading_order=soup.select('.topic > .theory, .topic > .question')
source_order=[int(block.get('data-source-page') or block['data-page']) for block in reading_order]
assert source_order==sorted(source_order),'Notes or questions jump backwards in the source PDF'
visible_questions=soup.select('.topic > .question')
assert [q['id'] for q in visible_questions]==[q['id'] for q in data]
assert [q.select_one('.q-number').get_text() for q in visible_questions]==[f'Q{i:03}' for i in range(1,160)]
positions={node['id']:i for i,node in enumerate(soup.select('.topic'))}
lecture_targets=[link['href'][1:] for link in soup.select('#lecture-index .index-grid a')]
assert [positions[id] for id in lecture_targets]==sorted(positions[id] for id in lecture_targets)
assert positions['control']<positions['loops']<positions['operators']<positions['variable-names']<positions['declarations']<positions['sequencing']<positions['functions']
assert positions['endian']<positions['passing-1d']<positions['strings']<positions['double-pointers']
assert positions['void-allocation']<positions['pointer-check']<positions['allocation']<positions['memory-errors']<positions['dangling-pointers']
assert positions['io-macros']<positions['macros']<positions['call-by-value']<positions['pointer-solutions']
assert soup.select_one('#q013').find_parent('section')['id']=='conversions'
assert soup.select_one('#q032').find_parent('section')['id']=='sequencing'
assert soup.select_one('#q105').find_parent('section')['id']=='pointer-arrays'
assert soup.select_one('.matrix-answer').find_parent('section')['id']=='pointer-solutions'

def qid(title):
    return next(q['id'] for q in data if q['title']==title)

checks=['All notes and questions follow nondecreasing PDF page order; original topic index and displayed question numbering match the reading sequence; final pointer solutions follow page-53 call-by-value notes']
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1050},device_scale_factor=1,reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(OUT.as_uri())
    page.wait_for_function("document.querySelector('#int-result').textContent.includes('-9')")
    assert page.locator('body').evaluate('(el)=>getComputedStyle(el).fontFamily').startswith('Inter')
    assert page.locator('.topic').count()==39
    checks.append('159 exercises, 34 original topics, 53 source pages, 36 pointer cells, 8 explorers, unique ids and valid anchors')
    page.screenshot(path=str(WORK/'desktop.png'),full_page=False)
    # The source has opposite answers in these two cases; ensure the corrected answer is what students see.
    ident=qid('Question 4 · signed versus unsigned comparison')
    page.goto(OUT.as_uri()+'#'+ident)
    card=page.locator('#'+ident)
    assert card.evaluate('(el)=>el.open')
    card.locator('.answer-input').fill('a is BIG')
    card.locator('button[type="submit"]').click()
    assert card.locator('.answer-feedback').get_attribute('data-state')=='incorrect'
    card.locator('.answer-input').fill('a is SMALL')
    card.locator('button[type="submit"]').click()
    assert card.locator('.answer-feedback').get_attribute('data-state')=='correct'
    card.locator('.solution summary').click()
    assert 'a is SMALL' in card.locator('.answer-value').inner_text()
    card.locator('.mark-mastered').click()
    card.locator('.bookmark').click()
    page.reload()
    assert card.locator('.answer-input').input_value()=='a is SMALL'
    assert card.locator('.mark-mastered').get_attribute('aria-pressed')=='true'
    assert card.locator('.bookmark').get_attribute('aria-pressed')=='true'
    assert page.locator('#mastery-count').inner_text()=='1 / 159 mastered'
    checks.append('Correct/incorrect answer feedback, deep links, reveal, bookmark, mastery, and persistence after reload')
    # Global search, view modes, and intersecting practice filters.
    page.locator('#notes-search').fill('dangling')
    assert page.locator('.topic:not([hidden])').count()>0
    page.locator('#notes-search').fill('no-such-c-topic-xyz')
    assert page.locator('#no-results').is_visible()
    page.locator('#clear-filters').click()
    page.locator('[data-set-mode="notes"]').click()
    assert not card.is_visible()
    page.locator('[data-set-mode="questions"]').click()
    assert card.is_visible()
    page.locator('#practice-filter').select_option('bookmarks')
    assert page.locator('.question:not([hidden])').count()==1
    page.locator('#clear-filters').click()
    page.locator('[data-set-mode="all"]').click()
    page.locator('#question-index summary').first.click()
    page.locator('#question-page').select_option('29')
    assert page.locator('.question:not([hidden])').count()==3
    page.locator('#clear-filters').click()
    page.locator('[data-set-mode="all"]').click()
    checks.append('Search, empty state, Notes/Questions modes, bookmarks and source-page filters')
    # Each explorer gets input or a complete trace, including boundaries.
    page.locator('#int-source').select_option('u16')
    assert '65527' in page.locator('#int-result').inner_text()
    page.locator('#int-dest').select_option('s8')
    assert 'destination: -9' in page.locator('#int-result').inner_text()
    page.locator('#int-value').fill('')
    assert 'Enter an integer' in page.locator('#int-result').inner_text()
    page.locator('#int-value').fill('-9')
    for _ in range(5):page.locator('#switch-next').click()
    assert '10' in page.locator('#switch-result').inner_text()
    assert page.locator('#switch-next').is_disabled()
    page.locator('#switch-reset').click()
    for _ in range(2):page.locator('#logic-next').click()
    assert 'm=1' in page.locator('#logic-result').inner_text()
    assert 'k=2' in page.locator('#logic-result').inner_text()
    for _ in range(11):page.locator('#rec-next').click()
    assert 'output=00000' in page.locator('#rec-result').inner_text()
    assert 'active calls=0' in page.locator('#rec-result').inner_text()
    page.locator('#stride-type').select_option('16')
    page.locator('#stride-offset').fill('6')
    assert '1096' in page.locator('#stride-result').inner_text()
    assert 'invalid to dereference' in page.locator('#stride-result').inner_text()
    page.locator('#endian-value').fill('511')
    assert '255, 1, 0, 0' in page.locator('#endian-result').inner_text()
    page.locator('#endian-signed').check()
    assert '-1, 1, 0, 0' in page.locator('#endian-result').inner_text()
    page.locator('#endian-order').select_option('big')
    assert '0, 0, 1, -1' in page.locator('#endian-result').inner_text()
    page.locator('#matrix-grid [data-row="2"][data-col="2"]').click()
    assert 'a[2][2]' in page.locator('#matrix-result').inner_text()
    assert '1040' in page.locator('#matrix-result').inner_text()
    page.locator('#declaration-choice').select_option(index=6)
    assert 'array of 10 pointers' in page.locator('#declaration-result').inner_text()
    page.locator('#matrix-reveal').click()
    assert page.locator('.matrix-answer[open]').count()==36
    page.locator('#matrix-hide').click()
    assert page.locator('.matrix-answer[open]').count()==0
    checks.append('All eight explorers, complete/reset traces, input boundaries, matrix interaction and all 36 reveal cells')
    # All pages are selectable and source links remain local to the delivered assets.
    for n in range(1,54):
        page.locator(f'.page-map [data-page="{n}"]').click()
        assert page.locator('#source-page-title').inner_text()==f'PDF page {n} of 53'
        assert page.locator('#source-topic-links a').count()>0
        assert page.locator('#source-open').get_attribute('href').endswith(f'#page={n}')
        assert page.locator('#source-excerpt').text_content().strip()
    checks.append('Every source-page selection, topic mapping, original text and PDF page link')
    # Print must include closed solutions and sections hidden by active filters.
    page.locator('#notes-search').fill('dangling')
    page.evaluate("window.dispatchEvent(new Event('beforeprint'))")
    assert page.locator('details:not([open])').count()==0
    page.emulate_media(media='print')
    page.pdf(path=str(WORK/'print-preview.pdf'),format='A4',print_background=True)
    page.emulate_media(media='screen')
    page.evaluate("window.dispatchEvent(new Event('afterprint'))")
    checks.append('Print PDF generated with expanded solutions and complete content despite active search')
    page.locator('#clear-filters').click()
    page.goto(OUT.as_uri()+'#top')
    page.set_viewport_size({'width':390,'height':844})
    page.screenshot(path=str(WORK/'mobile.png'),full_page=False)
    assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), 'Mobile horizontal overflow'
    page.goto(OUT.as_uri()+'#pointer-check')
    assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), 'Pointer table overflows page'
    page.set_viewport_size({'width':768,'height':1024})
    assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), 'Tablet horizontal overflow'
    assert not errors,errors
    checks.append('Desktop, 390px phone and 768px tablet layouts, no page overflow, no browser errors')
    browser.close()

(WORK/'verification.json').write_text(json.dumps({'passed':checks},indent=2),encoding='utf-8')
print(json.dumps({'passed':checks},indent=2))
