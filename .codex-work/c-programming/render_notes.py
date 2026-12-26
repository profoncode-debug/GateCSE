from pathlib import Path
from html import escape as E
import json, re, runpy, shutil
from pdf_order import arrange

WORK=Path(__file__).resolve().parent
data=runpy.run_path(str(WORK/'build_notes.py'))
sections,questions,original_index,page_topics=arrange(data)
ROOT=data['ROOT']; OUT=data['OUT']; table=data['table']
titles={s['id']:s['title'] for s in sections}
pages=json.loads((WORK/'pages.json').read_text(encoding='utf-8'))
assert len(pages)==53 and set(page_topics)==set(range(1,54))
assert len(original_index)==34
assert all(q['section'] in titles and 1<=q['page']<=53 for q in questions)

def question(q):
    ident=q['id']; human=q['number']
    simple=q['id']!='q159' and len(q['answer'])<=65 and not q['title'].startswith('Translate') and not q['answer'].startswith(('The allocated','36 combinations'))
    correction='<div class="key-concept correction"><strong>Source correction / assumption.</strong> '+E(q['correction'])+'</div>' if q['correction'] else ''
    return f'''<details class="question" id="{ident}" data-page="{q['page']}">
<summary><span class="q-number">{human}</span>{E(q['title'])}</summary>
<div class="q-body"><div class="q-meta"><span>{E(q['tag'])}</span><a href="assets/c-programming-source.pdf#page={q['page']}" target="_blank" rel="noopener">PDF p. {q['page']} ↗</a><a href="#{ident}" aria-label="Permanent link to {human}">Link</a></div>
<p>{E(q['prompt'])}</p>{data['code'](q['code'])}
<form class="answer-form"><label for="answer-{ident}">{'Your prediction' if simple else 'Your explanation (compare with the solution)'}<input id="answer-{ident}" class="answer-input" type="text" autocomplete="off" placeholder="{'Use the requested order; commas or spaces are fine' if simple else 'Write your reasoning before revealing'}"></label>{'<button type="submit">Check answer</button>' if simple else ''}</form>
<p class="answer-feedback" aria-live="polite"></p>
<details class="solution"><summary>Reveal answer &amp; explanation</summary><div class="answer-value">{E(q['answer'])}</div><p>{E(q['why'])}</p>{correction}</details>
<div class="q-actions"><button type="button" class="mark-mastered" aria-pressed="false">Mark as mastered</button><button type="button" class="bookmark" aria-pressed="false">Bookmark</button></div>
</div></details>'''

def section_html(s,i):
    own=[q for q in questions if q['section']==s['id']]
    content=[]
    first_question=True
    for block in s['blocks']:
        if 'html' in block:
            content.append(f'<div class="theory" data-source-page="{block["page"]}">{block["html"]}</div>')
        else:
            if first_question:
                content.append(f'<p class="practice-title">Practice · {len(own)} exercise'+('s' if len(own)!=1 else '')+'</p>')
                first_question=False
            content.append(question(next(q for q in own if q['id']==block['qid'])))
    return f'''<section class="rule topic" id="{s['id']}"><div class="section-heading"><span class="section-number">{i:02}</span><h2>{E(s['title'])}</h2><a class="source-link" href="assets/c-programming-source.pdf#page={int(re.search(r'\d+',s['pages'])[0])}" target="_blank" rel="noopener">PDF pp. {E(s['pages'])} ↗</a></div>{''.join(content)}</section>'''

base=(ROOT/'dbms'/'Relational_algebra.html').read_text(encoding='utf-8')
base_css=re.search(r'<style>(.*?)</style>',base,re.S)[1].split('  .step-list')[0]
css=base_css+'\n'+(WORK/'notes.css').read_text(encoding='utf-8')
js=(WORK/'notes.js').read_text(encoding='utf-8')
nav=''.join(f'<a href="#{s["id"]}"><span class="nav-num">{i:02}</span>{E(s["title"])}</a>' for i,s in enumerate(sections,1))
lecture_plan=''.join(f'<a href="#{ident}">{i:02}. {E(title)}<small>p. {page}</small></a>' for i,(title,page,ident) in enumerate(original_index,1))
question_index=''.join(f'<li id="qi-{q["id"]}"><a href="#{q["id"]}"><span class="q-number">{q["number"]}</span><span>{E(q["title"])}</span><small>p. {q["page"]}</small></a></li>' for q in questions)
topics=''.join(section_html(s,i) for i,s in enumerate(sections,1))
page_buttons=''.join(f'<button type="button" data-page="{p}" aria-pressed="false" aria-label="Show source PDF page {p}">{p:02}</button>' for p in range(1,54))
page_options=''.join(f'<option value="{p}">PDF page {p}</option>' for p in range(1,54))
coverage={str(p):[(id,titles[id]) for id in ids] for p,ids in page_topics.items()}
quick_table=table(['Exam check','Remember'],[
 ['Expression type first','Assignment does not change how a division was evaluated.'],['Signed / unsigned','Use promotions and representability, not a single oversimplified rank ladder.'],['Grouping versus order','Precedence parses; sequencing determines which evaluation comes first.'],['Logical operators','Return 0 or 1, and may skip the right operand.'],['Static local','One shared object, including across recursive calls.'],['Array versus pointer','Same start can have different types, strides, and sizeof results.'],['2D array parameter','Pointer to row; inner dimension required.'],['Lifetime','A pointer value does not extend the lifetime of its target.'],['String','Find the null terminator; never modify a literal.'],['Macro','Expand tokens first, then apply operator precedence.']])

html=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="Complete interactive GATE C programming revision notes from a 53-page PDF: all original topics, indexed questions, worked solutions, pointer exercises, and eight visual explorers."><title>C Programming — GATE Notes</title><style>{css}</style></head>
<body data-mode="all"><a class="skip-link" href="#main-content">Skip to notes</a>
<header class="topbar" id="top"><div class="brand"><a href="#top">C Programming</a></div><div class="topbar-actions"><span class="author-credit">By <strong>ProFonCoDe</strong></span><span class="course-tag">GATE · C LANGUAGE</span><button type="button" id="print-notes">Print / Save PDF</button></div></header>
<div class="layout"><aside class="sidebar" aria-label="Notes index"><p class="sidebar-title">Programming index</p><div class="nav-tools"><a href="#lecture-index">34-topic PDF index</a><a href="#question-index">All {len(questions)} questions</a><a href="#pointer-check">36-cell pointer exercise</a><a href="#quick-revision">Last-minute revision</a><a href="#source-pages">53-page source map</a></div><nav aria-label="Topic sections">{nav}</nav></aside>
<main id="main-content"><div class="page-heading"><p class="eyebrow">Programming &amp; data structures · GATE revision</p><h1>C Programming</h1><p class="lead">Clear rules. Small traces. Every question from your PDF.<br>Read a topic, predict a result, then reveal why it works.</p><p class="source-credit">Source notes: <strong>Priyam Garg</strong> · Faculty: <strong>Sachin Mittal Sir</strong> · References named in the source: <em>The C Programming Language</em> and <em>Computer Systems: A Programmer's Perspective</em>.</p></div>
<div class="stats"><span><strong>53</strong> PDF pages</span><span><strong>34</strong> original topics</span><span><strong>{len(questions)}</strong> indexed exercises</span><span><strong>8</strong> interactive explorers</span><span><strong>36</strong> pointer combinations</span></div>
<div class="toolbar"><label class="search-label" for="notes-search"><span>Search topics, code, questions, and explanations</span><input id="notes-search" type="search" placeholder="Try: static, GATE 2008, sizeof, dangling…"></label><div class="mode-tabs" role="group" aria-label="Study mode"><button type="button" data-set-mode="all" aria-pressed="true">All</button><button type="button" data-set-mode="notes" aria-pressed="false">Notes</button><button type="button" data-set-mode="questions" aria-pressed="false">Questions</button></div></div>
<div class="study-controls"><label for="practice-filter" class="small-note">Practice filter</label><select id="practice-filter"><option value="all">All exercises</option><option value="remaining">Not mastered</option><option value="bookmarks">Bookmarked</option><option value="mastered">Mastered</option><option value="gate">GATE-labeled questions</option><option value="corrections">Source corrections</option></select><progress id="mastery-progress" max="{len(questions)}" value="0" aria-label="Questions mastered"></progress><span id="mastery-count" class="small-note">0 / {len(questions)} mastered</span><button type="button" id="clear-filters">Clear filters</button></div>
<p id="search-status" class="small-note" role="status">{len(questions)} questions · choose a topic or try a question</p><p id="save-note" class="small-note">Answers, bookmarks, and mastery save in this browser.</p><noscript><div class="key-concept">The notes, index, questions, solutions, and source PDF links work without JavaScript. Enable JavaScript for search, answer checking, saved progress, and explorers.</div></noscript>
<details id="lecture-index"><summary>Complete index · all 34 topics from the original PDF</summary><p class="small-note">Notes and questions follow the PDF's original sequence. Each index link goes to that topic's position in the notes. Page numbers refer to PDF pages, not browser print pages.</p><div class="index-grid">{lecture_plan}</div></details>
<details id="question-index"><summary>Question index · all {len(questions)} exercises, in PDF page order</summary><div class="controls"><label for="question-page">Source page</label><select id="question-page"><option value="">All 53 pages</option>{page_options}</select><span id="question-count" class="small-note">{len(questions)} / {len(questions)} questions</span></div><p class="small-note">Includes numbered questions, homework, GATE-labeled exercises, example programs, and the screenshot questions. GATE years / institution labels are retained from the PDF; they have not been independently authenticated.</p><ul class="q-index-list">{question_index}</ul><p id="question-index-empty" hidden>No questions match these filters.</p></details>
<div class="study-controls"><button type="button" id="expand-questions">Expand question prompts</button><button type="button" id="collapse-questions">Collapse question prompts</button><span class="small-note">Solutions stay hidden until you reveal them.</span></div>
<p id="no-results" class="key-concept" hidden>No topics or questions match. Clear the filters or try another term.</p>
{topics}
<section class="rule" id="quick-revision"><div class="section-heading"><span class="section-number">↻</span><h2>Last-minute revision</h2></div>{quick_table}<p class="small-note">For a suspicious output question: first check whether it is valid C, then check types, sequencing, bounds, lifetime, and format strings. Only then calculate a number.</p></section>
<section class="rule no-print" id="source-pages"><div class="section-heading"><span class="section-number">PDF</span><h2>53-page source map</h2></div><p>Every PDF page has been reviewed and mapped to the sections above. Choose a page to see its topics, exercises that start there, and the original extracted text.</p><p class="small-note">The original text below is an archive, not the corrected notes. PDF extraction can flatten diagrams and lose punctuation; use the original PDF for exact appearance. Corrections are explained in the notes and worked solutions.</p><div class="page-map" aria-label="Choose a source PDF page">{page_buttons}</div><div class="source-panel"><h3 id="source-page-title">PDF page 1 of 53</h3><p id="source-topic-links"></p><p id="source-question-links" class="small-note"></p><p><a id="source-open" href="assets/c-programming-source.pdf#page=1" target="_blank" rel="noopener">Open original PDF at page 1 ↗</a></p><details><summary>Read the original extracted page text</summary><pre id="source-excerpt" class="source-excerpt"></pre></details></div><p class="small-note">The PDF is bundled in <code>assets/c-programming-source.pdf</code> so the page links do not depend on the Downloads folder.</p></section>
<footer class="page-footer"><p>Prepared from all 53 pages of the supplied notes. Obvious transcription mistakes are repaired; consequential corrections and machine assumptions are marked. Additional practice entries split compound examples into independently reviewable exercises.</p><p>For the C11/C17 distinctions used in the corrections, consult the <a href="https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf" target="_blank" rel="noopener">WG14 N1570 C11 committee draft</a>: §6.2.4 (lifetime), §6.3.1 (conversions), §6.5 (sequencing), §6.5.6 (pointer arithmetic), §6.7 (declarations), and §7.21.6.1 (formatted output).</p><button type="button" id="reset-practice">Reset saved practice</button></footer>
</main></div><a class="back-top" href="#top" aria-label="Back to top">↑ Top</a>
<script type="application/json" id="question-data">{json.dumps(questions,ensure_ascii=False).replace('</','<\\/')}</script>
<script type="application/json" id="source-data">{json.dumps(pages,ensure_ascii=False).replace('</','<\\/')}</script>
<script type="application/json" id="coverage-data">{json.dumps(coverage,ensure_ascii=False)}</script>
<script type="application/json" id="declaration-data">{json.dumps(data['decls'],ensure_ascii=False)}</script>
<script>{js}</script></body></html>'''

OUT.parent.mkdir(exist_ok=True)
asset=OUT.parent/'assets'/'c-programming-source.pdf'
asset.parent.mkdir(exist_ok=True)
shutil.copyfile(Path('C:/Users/ARIJEET/Downloads/¬euler C Programming markdown notes.pdf'),asset)
OUT.write_text(html,encoding='utf-8')
manifest={'pages':53,'original_topics':34,'sections':len(sections),'questions':len(questions),'pointer_cells':36,'question_starts':{str(p):[q['id'] for q in questions if q['page']==p] for p in range(1,54)},'section_ids':list(titles)}
manifest['reading_order']=[{'section':s['id'],'page':block['page'],'question_id':block.get('qid')} for s in sections for block in s['blocks']]
(WORK/'coverage-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps({'output':str(OUT),'bytes':OUT.stat().st_size,'questions':len(questions),'sections':len(sections),'source_pages':len(pages)}))
