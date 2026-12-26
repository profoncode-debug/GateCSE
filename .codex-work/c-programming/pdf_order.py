"""Arrange the existing notes and stable question IDs in the PDF's reading order."""
from bs4 import BeautifulSoup
from copy import deepcopy


def arrange(data):
    source={s['id']:s for s in data['sections']}
    question_by_id={q['id']:deepcopy(q) for q in data['questions']}
    sections=[]
    assigned=[]
    code, table, note=data['code'],data['table'],data['note']

    def nodes(id):
        return BeautifulSoup(source[id]['html'],'html.parser').find_all(recursive=False)

    def node(id,i):
        return str(nodes(id)[i])

    def items(id,node_index,indices):
        element=nodes(id)[node_index]
        lis=element.find_all('li',recursive=False)
        return '<'+element.name+'>'+''.join(str(lis[i]) for i in indices)+'</'+element.name+'>'

    def theory(html,page):
        return {'html':html,'page':page}

    def existing(id,page):
        return theory(source[id]['html'],page)

    def add(id,title,pages,*blocks):
        section={'id':id,'title':title,'pages':pages,'blocks':[]}
        for block in blocks:
            if isinstance(block,str):
                q=question_by_id[block]
                assert block not in assigned,block
                q['section']=id
                assigned.append(block)
                section['blocks'].append({'qid':block,'page':q['page']})
            else:
                section['blocks'].append(block)
        section['html']=''.join(block['html'] for block in section['blocks'] if 'html' in block)
        sections.append(section)

    # A combined bitwise example spans p. 9 (AND) and p. 10 (XOR).
    question_by_id['q027']['page']=10
    # The first worked declaration is introduced before the page-44 continuation.
    question_by_id['q124']['page']=43

    add('foundations','Important points','1',theory(node('foundations',0)+items('foundations',2,[0,1])+node('foundations',3),1))
    add('integers','Unsigned and signed integers','1–4',
        theory(node('integers',0)+node('integers',2),1),'q001','q002',
        theory('<h3>Extension and truncation</h3>'+node('integers',1)+node('integers',3),2),
        'q003','q004','q005','q006','q007',
        theory(note('Signed widening preserves the value; unsigned widening fills high bits with zero. Narrowing to unsigned is modulo its range. Out-of-range signed narrowing uses the implementation-defined rule described above.'),4))
    add('promotions','Integer promotion','4–5',existing('promotions',4),'q008','q009','q010','q011','q012')
    add('conversions','Data types and type conversions','5–7',existing('conversions',5),
        'q017','q018','q019','q020','q013','q014','q015','q016')
    add('control','Conditional programming · switch case','7–8',theory(items('control',0,[0,1]),7),'q021')
    add('loops','Loops','8',theory(items('control',0,[2,3]),8),'q022','q023','q024')

    add('operators','Operators','9–11',
        theory(node('operators',0),9),'q026',
        theory('<h3>Illegal operations</h3>'+items('operators',2,[3])+'<h3>Associativity and precedence</h3>'+node('operators',1)+'<h3>Bitwise operators</h3>'+items('operators',2,[0,1]),9),
        'q028','q027',theory(items('operators',2,[2]),10),'q029',
        theory('<h3>Assignment operators</h3>'+node('control',1),10),'q025',
        theory('<h3>Comma operator</h3>'+items('operators',2,[4]),11),'q030','q031')
    add('variable-names','Variable names','11',theory(items('declarations',0,[0]),11))
    add('declarations','Declarations','11',theory(items('declarations',0,[1,2])+note('Objects with static storage duration are initialized to zero by default; uninitialized automatic objects have indeterminate values. Declare variables before using them.'),11))
    add('sequencing','Order of evaluation and sequence points','12–16',existing('sequencing',12),
        'q039','q040','q041','q042','q043','q044',
        'q045','q046','q047','q048','q049','q032',
        'q033','q034','q050','q051','q035','q036','q037','q038')
    add('functions','Functions','16–18',
        theory(items('declarations',0,[3,4])+node('declarations',1),16),'q052',
        theory(node('functions',0)+node('functions',1),17),'q053','q054')
    add('memory-layout','CALL and memory layout','18–19',
        theory('<h3>Compiler, assembler, linker and loader</h3>'+node('foundations',1)+'<h3>Memory layout</h3>'+node('functions',2)+node('functions',3),18))
    add('storage','Storage classes','19–25',existing('storage',19),
        *[f'q{i:03}' for i in range(55,69)],'q070','q069')
    add('recursion','Recursion','25–28',existing('recursion',25),*[f'q{i:03}' for i in range(71,78)])
    add('pointers','Pointers','28–30',existing('pointers',28),*[f'q{i:03}' for i in range(78,84)])
    add('arrays','Arrays','30–33',
        theory(items('arrays',2,[0,1]),30),
        theory(node('arrays',0)+node('arrays',1),31),'q085','q086','q087',
        theory('<h3>sizeof operator</h3>'+items('arrays',2,[2])+node('arrays',3),32),
        'q088','q089','q090','q091','q092')
    add('pointer-arithmetic','Pointer arithmetic','33–34',existing('pointer-arithmetic',33),'q094','q095','q096','q097')
    add('endian','Little endian and big endian','35–36',existing('endian',35),'q098','q099')
    add('passing-1d','Passing a 1D array to a function','36',theory(items('arrays',2,[3]),36),'q093')
    add('strings','Strings in C programming','36–37',
        theory(node('strings',0)+node('strings',1),36),'q100','q101',
        theory(items('strings',2,[0,1,2])+node('strings',3)+node('strings',4),37),'q102','q103','q104')
    add('double-pointers','Double pointers','37–39',existing('double-pointers',37),
        *[f'q{i:03}' for i in range(106,114)],'q084')
    add('multidimensional','2D arrays','39',theory(node('multidimensional',0)+node('multidimensional',1),39),'q114','q115')
    add('array-storage','How arrays are stored in memory','40',
        theory(node('multidimensional',2)+node('multidimensional',3),40),'q116')
    add('array-pointers','Pointer to array','41–42',theory(node('array-pointers',0)+node('array-pointers',1),41),'q118','q119','q120')
    add('pointer-arrays','Array of pointers','42',
        theory('<p><code>int *arrop[3]</code> is an array of three pointers to int. Each entry may point to a separate live integer or array. <code>arrop[1]</code> is a pointer; <code>*arrop[1]</code> reads its target.</p>',42),'q121',
        theory(items('strings',2,[3]),42),'q105','q122')
    add('passing-2d','Passing a 2D array to a function','43',theory(''.join(node('array-pointers',i) for i in [2,3,4]),43),'q123')
    add('complex-declarations','Complex pointer declarations','43',
        theory('<h3>Pointer differences</h3>'+code('int a[10];\nint *p1=a, *p2=p1+3;\nprintf("%td",p2-p1); // 3')+note('As on p. 34, subtraction gives an element count only for pointers into the same array (or one past it). The 3D layout example below needs this same bounds check.'),43),'q117')
    add('translation','Translation to English','43–44',existing('complex-declarations',43),*[f'q{i:03}' for i in range(124,131)])
    add('pointer-questions','Some questions on pointers','44–46',
        'q131','q132','q133',
        theory('<h3>Pointer arithmetic combining * and ++/--</h3>'+source['pointer-increment']['html'],45),'q134','q135')
    void_code=nodes('void-allocation')[1].get_text().split('\n\n',1)
    add('void-allocation','Void pointer','46',theory(node('void-allocation',0)+code(void_code[0]),46),'q136')
    worksheet=table(['Expression']+['<code>'+h+'</code>' for h in data['matrix_headers']],
        [['<code>'+expr+'</code>']+['<span class="small-note">Predict type / meaning</span>']*4 for expr in data['matrix_expr']])
    q=question_by_id['q159']
    q['prompt']='Identify the type and meaning of each expression under each independent declaration. Predict the worksheet cells here; the complete interactive solution table follows at the end, as on PDF p. 53.'
    q['answer']='See the 36-cell solution table at the end (PDF p. 53).'
    add('pointer-check','You think you know pointers?','46',
        theory(node('pointer-check',0)+node('pointer-check',1)+worksheet+'<p><a href="#pointer-solutions">Go to the solution table on PDF p. 53 →</a></p>',46),'q159')
    add('allocation','malloc and free','46',theory(code(void_code[1])+node('void-allocation',2),46),'q137','q138','q139')
    memory_table=BeautifulSoup(source['memory-errors']['html'],'html.parser').select_one('table')
    memory_rows=memory_table.select('tbody tr')
    def memory_rows_html(indices):
        return table(['Problem','Cause','What fixes it'],[[str(td.decode_contents()) for td in memory_rows[i].find_all('td')] for i in indices])
    add('memory-errors','Memory leak','47',theory(memory_rows_html([0]),47),'q140','q141','q142','q143')
    add('dangling-pointers','Dangling pointer','47–48',theory(memory_rows_html([1,2,3])+node('memory-errors',1),47),'q144','q145','q146','q147')
    add('structures','Struct','48–51',existing('structures',48),*[f'q{i:03}' for i in range(148,154)])
    add('io-macros','Miscellaneous · getchar and putchar','52',theory(node('io-macros',0)+node('io-macros',1),52),'q154','q155')
    add('macros','Macros','52',theory(node('io-macros',2)+node('io-macros',3),52),'q156','q157','q158')
    add('call-by-value','Call by reference and call by value','53',theory(items('foundations',2,[2])+node('io-macros',4),53))
    add('pointer-solutions','Solutions · pointer exercise','53',
        theory('<p>Solutions to the worksheet introduced on PDF p. 46. Reveal each type and meaning, or reveal the full table.</p>'+node('pointer-check',1)+node('pointer-check',2)+node('pointer-check',3)+'<p><a href="#pointer-check">← Return to the worksheet on PDF p. 46</a></p>',53))

    assert set(assigned)==set(question_by_id),set(question_by_id)-set(assigned)
    questions=[question_by_id[id] for id in assigned]
    for i,q in enumerate(questions,1):q['number']=f'Q{i:03}'
    stream=[block['page'] for section in sections for block in section['blocks']]
    assert stream==sorted(stream),[(a,b) for a,b in zip(stream,stream[1:]) if a>b]
    assert [q['page'] for q in questions]==sorted(q['page'] for q in questions)
    # Keep all 34 lecture-plan entries while giving split subjects their own destination.
    index_ids=['integers','promotions','conversions','control','loops','operators','variable-names','declarations','sequencing','functions','memory-layout','storage','recursion','pointers','arrays','endian','passing-1d','strings','double-pointers','multidimensional','array-storage','array-pointers','pointer-arrays','passing-2d','complex-declarations','translation','pointer-questions','void-allocation','pointer-check','allocation','memory-errors','dangling-pointers','structures','io-macros']
    original_index=[(title,page,index_ids[i]) for i,(title,page,_) in enumerate(data['original_index'])]
    page_topics={p:[] for p in range(1,54)}
    for s in sections:
        # Include the source continuation pages as well as block / question starts.
        import re
        nums=list(map(int,re.findall(r'\d+',s['pages'])))
        for page in range(min(nums),max(nums)+1):page_topics[page].append(s['id'])
    assert all(page_topics.values())
    return sections,questions,original_index,page_topics
