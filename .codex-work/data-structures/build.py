from pathlib import Path
from html import escape as E
import json,re
import content
import content_65_80,content_81_96,content_97_112,content_113_131

WORK=Path(__file__).resolve().parent
ROOT=WORK.parents[1]
OUT=ROOT/'C_Language'/'DS.html'
pages,examples=content.pages,content.examples
assert [p['page'] for p in pages]==list(range(1,132))
assert len(examples)==217
chapters=[
 (1,3,'Tree traversal and reconstruction'),(4,7,'Hash functions'),(8,15,'Collisions, clustering and perfect hashing'),
 (16,19,'Array layouts and address calculations'),(20,21,'Packed triangular matrices'),(22,23,'Static and dynamic scope'),
 (24,26,'Static variables and recursion'),(27,28,'Extern and combined scope'),(29,30,'Switch and short-circuiting'),
 (31,33,'Pointers and recursive arrays'),(34,36,'Strings and I/O'),(37,40,'Pointer arrays and arithmetic'),
 (41,41,'Triple pointers and string arrays'),(42,45,'Multidimensional and jagged arrays'),(46,47,'Structures'),
 (48,50,'Conversions, casts and byte views'),(51,53,'Linked-list representation and search'),(54,58,'List insertion and deletion'),
 (59,64,'Reversal, middle, sorting and cycles'),(65,66,'List intersection and polynomials'),(67,68,'Circular singly linked lists'),
 (69,72,'Doubly linked lists and set operations'),(73,77,'Binary-tree algorithms'),(78,80,'BST search and inorder neighbors'),
 (81,84,'BST deletion and counting'),(85,89,'AVL rotations'),(90,94,'AVL examples, deletion and height'),(95,95,'B-trees'),
 (96,99,'Stack and queue implementations'),(100,103,'Lifetimes and shared stack storage'),(104,108,'Recursion patterns'),
 (109,113,'Expression notation and evaluation'),(114,116,'Tower of Hanoi'),(117,118,'Fibonacci'),(119,121,'Linear and circular queues'),
 (122,124,'Deques and priority queues'),(125,127,'Parameter-passing traces'),(128,129,'Tree counts and C precedence'),(130,131,'Function pointers and array parameters')]
assert [p for a,b,_ in chapters for p in range(a,b+1)]==list(range(1,132))

def svg_tree(t):
    positions=[];edges=[];counter=[0]
    def place(node,depth=0):
        if node is None:return None
        left=place(node[1],depth+1)
        i=len(positions);x=counter[0]*48+32;counter[0]+=1
        positions.append((x,depth*72+30,node[0]))
        right=place(node[2],depth+1)
        if left is not None:edges.append((i,left))
        if right is not None:edges.append((i,right))
        return i
    place(t)
    width=max(240,counter[0]*48+16);height=max(y for x,y,label in positions)+35
    links=''.join(f'<line x1="{positions[a][0]}" y1="{positions[a][1]}" x2="{positions[b][0]}" y2="{positions[b][1]}"/>' for a,b in edges)
    nodes=''.join(f'<g><circle cx="{x}" cy="{y}" r="19"/><text x="{x}" y="{y+4}">{E(str(label))}</text></g>' for x,y,label in positions)
    desc='; '.join(f'{n[0]}: left {n[1][0] if n[1] else "none"}, right {n[2][0] if n[2] else "none"}' for n in flatten_tree(t))
    return f'<figure class="tree-figure"><div class="tree-scroll"><svg viewBox="0 0 {width} {height}" style="min-width:{min(width,720)}px;max-height:{height}px" role="img" aria-label="{E(desc,quote=True)}"><g class="tree-edges">{links}</g>{nodes}</svg></div><details class="diagram-text"><summary>Read the tree links</summary><p>{E(desc)}</p></details></figure>'

def flatten_tree(t):
    return [] if t is None else [t]+flatten_tree(t[1])+flatten_tree(t[2])

def example(x):
    ident=x['id'];number=ident[2:]
    check=bool(re.fullmatch(r'[-+−\d.,;\s]+',x['answer']))
    return f'''<details class="question" id="{ident}" data-page="{x['page']}"><summary><span class="q-number">Q{number}</span>{E(x['title'])}</summary><div class="q-body"><div class="q-meta"><span>Source sequence · p. {x['page']}</span><a href="#{ident}" aria-label="Link to Q{number}">Link</a></div><p class="prompt">{E(x['prompt']).replace(chr(10),'<br>')}</p>{content.code(x['code']) if x['code'] else ''}{svg_tree(x['diagram']) if x['diagram'] else ''}<form class="answer-form"><label for="answer-{ident}">Your prediction / explanation<textarea id="answer-{ident}" rows="2" class="answer-input" placeholder="Predict first, then compare with the worked solution"></textarea></label>{'<button type="submit">Check answer</button>' if check else ''}</form><p class="answer-feedback" aria-live="polite"></p><details class="solution"><summary>Reveal answer and worked explanation</summary><div class="answer-value">{E(x['answer'])}</div><p>{E(x['why'])}</p></details><div class="q-actions"><button type="button" class="mastery" aria-pressed="false">Mark as mastered</button><button type="button" class="bookmark" aria-pressed="false">Bookmark</button></div></div></details>'''

example_map={x['id']:x for x in examples}
sections=[]
for p in pages:
    n=p['page'];blocks=[]
    for b in p['blocks']:
        blocks.append('<div class="theory">'+b['html']+'</div>' if 'html'in b else example(example_map[b['example']]))
    sections.append(f'<section id="p{n:03}" class="rule source-section" data-page="{n}"><div class="section-heading"><span class="section-number">{n:03}</span><h2>{E(p["title"])}</h2><span class="source-link">p. {n}</span></div>'+''.join(blocks)+'</section>')
nav=''.join(f'<a href="#p{a:03}"><span class="nav-num">{i:02}</span>{E(title)}<small>{a}–{b}</small></a>' for i,(a,b,title) in enumerate(chapters,1))
fullindex=''.join(f'<a href="#p{p["page"]:03}"><span>{p["page"]:03}</span> {E(p["title"])}</a>' for p in pages)
qindex=''.join(f'<li data-example="{x["id"]}"><a href="#{x["id"]}"><span class="q-number">Q{x["id"][2:]}</span><span>{E(x["title"])}</span><small>p. {x["page"]}</small></a></li>' for x in examples)
existing=(ROOT/'C_Language'/'Programming.html').read_text(encoding='utf-8')
base=re.search(r'<style>(.*?)</style>',existing,re.S)[1]
extra=(WORK/'ds.css').read_text(encoding='utf-8') if (WORK/'ds.css').exists() else ''
js=(WORK/'ds.js').read_text(encoding='utf-8') if (WORK/'ds.js').exists() else ''
labs=(WORK/'labs.js').read_text(encoding='utf-8') if (WORK/'labs.js').exists() else ''
labdata={'tree':content.t1,'bst':content_65_80.bst78,'mirror':['A',['B',['D',None,None],None],['C',['E',None,None],['F',None,None]]]}
metadata=[{k:v for k,v in x.items() if k not in ['code','diagram','choices']} for x in examples]
jsonsafe=lambda obj:json.dumps(obj,ensure_ascii=False).replace('</','<\\/')
html=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><script src="../assets/theme.js"></script><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="Detailed interactive C programming and data structures notes, in the exact sequence of 131 handwritten pages, with every worked question and example."><title>Data Structures — GATE Notes</title><style>{base}\n{extra}</style><link rel="stylesheet" href="../assets/theme.css"></head><body data-mode="all"><a class="skip-link" href="#main-content">Skip to notes</a><header class="topbar" id="top"><div class="brand"><a href="../index.html">GATE Notes</a> / Data Structures</div><div class="topbar-actions"><a href="Programming.html" class="course-tag">C Programming</a><button type="button" id="print-notes">Print / Save PDF</button></div></header><div class="layout"><aside class="sidebar"><p class="sidebar-title">Index · in PDF order</p><div class="nav-tools"><a href="#full-index">All 131 page topics</a><a href="#question-index">All {len(examples)} questions and examples</a><a href="#study-help">How to use these notes</a></div><nav aria-label="Chapter index">{nav}</nav></aside><main id="main-content"><div class="page-heading"><p class="eyebrow">Programming and data structures · GATE</p><h1>Data Structures</h1><p class="lead">Understand the structure. Trace the change.<br>Detailed notes and worked examples, following your PDF from the first page to the last.</p></div><div class="stats"><span><strong>131</strong> pages covered</span><span><strong>{len(examples)}</strong> questions and examples</span><span><strong>26</strong> interactive labs</span><span><strong>{len(chapters)}</strong> indexed topic groups</span></div><div class="toolbar"><label class="search-label" for="notes-search"><span>Search notes, code, questions and solutions</span><input type="search" id="notes-search" placeholder="Try: AVL, circular queue, pointer, Hanoi…"></label><div class="mode-tabs" role="group" aria-label="Study mode"><button type="button" data-mode="all" aria-pressed="true">All</button><button type="button" data-mode="notes" aria-pressed="false">Notes</button><button type="button" data-mode="questions" aria-pressed="false">Practice</button></div></div><div class="study-controls"><label for="practice-filter">Practice</label><select id="practice-filter"><option value="all">All examples</option><option value="remaining">Not mastered</option><option value="bookmarks">Bookmarked</option><option value="mastered">Mastered</option></select><progress id="mastery-progress" max="{len(examples)}" value="0" aria-label="Questions mastered"></progress><span id="mastery-count" class="small-note">0 / {len(examples)} mastered</span><button type="button" id="clear-filters">Clear filters</button></div><p id="search-status" class="small-note" role="status">Read in order, or jump to a topic.</p><details id="study-help"><summary>How to use these notes</summary><p>Read the explanation, operate a lab, then predict an example’s answer before revealing its solution. Bookmarks and mastery save in this browser. Source page numbers preserve the original sequence; the handwritten PDF is not needed to use this page.</p><p>Code uses explicit C types and repairs obvious transcription mistakes. Where the source’s arithmetic, machine assumptions or C validity affect an answer, the worked explanation says so. Model addresses are illustrations, not real pointers to dereference.</p></details><details id="full-index"><summary>Complete index · all 131 page topics</summary><div class="index-grid">{fullindex}</div></details><details id="question-index"><summary>Question and example index · {len(examples)} entries in source order</summary><ul class="q-index-list">{qindex}</ul></details><div class="study-controls"><button type="button" id="expand-questions">Expand prompts</button><button type="button" id="collapse-questions">Collapse prompts</button><span class="small-note" id="save-note">Practice saves in this browser.</span></div><p id="no-results" class="key-concept" hidden>No matches. Clear the filters or try another term.</p>{''.join(sections)}<footer class="page-footer"><p>All 131 source pages are represented above in their original order, including repeat topics and final appendices. Every diagram is redrawn as readable HTML/SVG; no scanned pages or source-PDF dependency is embedded.</p><button type="button" id="reset-practice">Reset saved practice</button></footer></main></div><a class="back-top" href="#top">↑ Top</a><script type="application/json" id="example-data">{jsonsafe(metadata)}</script><script type="application/json" id="lab-data">{jsonsafe(labdata)}</script><script>{js}</script><script>{labs}</script></body></html>'''
OUT.write_text(html,encoding='utf-8')
manifest={'pages':len(pages),'examples':len(examples),'labs':26,'chapters':chapters,'page_order':[p['page'] for p in pages],'example_order':[x['id'] for x in examples]}
(WORK/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps({'output':str(OUT),'bytes':OUT.stat().st_size,'pages':len(pages),'examples':len(examples)}))
