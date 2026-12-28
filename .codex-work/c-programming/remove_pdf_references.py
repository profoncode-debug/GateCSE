from pathlib import Path
import json,re
from bs4 import BeautifulSoup

root=Path(__file__).resolve().parents[2]
path=root/'C_Language/Programming.html'
text=path.read_text(encoding='utf-8')
original=BeautifulSoup(text,'html.parser')
question_ids=[q['id'] for q in original.select('.question')]
code_blocks=[q.get_text() for q in original.select('pre.c-code')]
(Path(__file__).parent/'before_pdf_cleanup.html').write_text(text,encoding='utf-8')

replacements={
 'from a 53-page PDF: all original topics':'covering all topics',
 'Print / Save PDF':'Print notes',
 '34-topic PDF index':'34-topic index',
 'Clear rules. Small traces. Every question from your PDF.':'Clear rules. Small traces. Worked questions and explanations.',
 ' original topics':' topics',
 'The notes, index, questions, solutions, and source PDF links work without JavaScript.':'The notes, index, questions, and solutions work without JavaScript.',
 'Complete index · all 34 topics from the original PDF':'Complete index · all 34 topics',
 "Notes and questions follow the PDF's original sequence. Each index link goes to that topic's position in the notes. Page numbers refer to PDF pages, not browser print pages.":'Each index link goes directly to its topic in the notes.',
 'Question index · all 159 exercises, in PDF page order':'Question index · all 159 exercises',
 'Includes numbered questions, homework, GATE-labeled exercises, example programs, and the screenshot questions. GATE years / institution labels are retained from the PDF; they have not been independently authenticated.':'Includes numbered questions, homework, GATE-labeled exercises, and example programs.',
 'Source corrections':'Corrections and assumptions',
 'Source correction / assumption.':'Correction / assumption.',
 "Under the PDF's two's-complement model":"Under the two's-complement model",
 'What values does the PDF intend to display?':'What values are displayed under the stated machine model?',
 'The PDF marks “a is BIG”; the correct branch is “a is SMALL”.':'The correct branch is “a is SMALL”.',
 'the PDF assumes −56.':'the stated machine model assumes −56.',
 'The PDF answer 4 overlooks the scope of the for-declaration.':'The for-declaration limits the variable’s scope to the loop; it cannot be used afterward.',
 'The PDF says five iterations; the correct count is six.':'The loop executes six iterations.',
 'The PDF attributes implicit int to C99. It belongs to older C; C99 removed it. Examples here supply explicit return types and correct obvious transcription mistakes such as ':'Implicit int belongs to older C; C99 removed it. Use explicit return types and valid syntax such as ',
 'The PDF lists all four as acceptable; the last two rely on obsolete implicit int.':'The last two declarations rely on obsolete implicit int.',
 'The PDF gives 100. The original same-block declarations require a diagnostic; there is no valid output to predict.':'The conflicting same-block declarations require a diagnostic; there is no valid output to predict.',
 'The PDF says four zeros. Only three printf calls execute.':'Only three printf calls execute, so the output contains three zeros.',
 'The PDF repeats the old values in the final comment; the successful swap produces 200,100.':'The successful swap produces 200,100.',
 'The PDF also omits the necessary format strings and dereferences in printf.':'printf also requires the appropriate format strings and dereferences.',
 'The PDF compares *c with "\\0"; that is a pointer literal. The intended character comparison is corrected to \'\\0\'.':'Compare *c with the character constant \'\\0\', rather than the string literal "\\0".',
 'The PDF writable version is declared char sports[5], which cannot hold five strings. It needs a second dimension.':'A writable char sports[5] cannot hold five strings. Use a second dimension for the string characters.',
 'The PDF assumes left-to-right arguments and gives 7,10,5,6. Function-argument commas do not establish this order; its $d typo is also corrected to %d.':'Function-argument commas do not establish left-to-right evaluation. A single portable output cannot be predicted; use %d for integer formatting.',
 'The PDF promises the old address. Even evaluating a dangling/indeterminate pointer is not portable; the original %p arguments also need conversion to void *.':'Even evaluating a dangling/indeterminate pointer is not portable; %p arguments also need conversion to void *.',
 '2D-array expressions from the PDF diagram':'2D-array expression practice',
 'Choose a declaration from the PDF':'Choose a declaration',
 'Go to the solution table on PDF p. 53 →':'Go to the solution table →',
 'the complete interactive solution table follows at the end, as on PDF p. 53.':'the complete interactive solution table follows at the end.',
 'See the 36-cell solution table at the end (PDF p. 53).':'See the 36-cell solution table at the end.',
 'Solutions to the worksheet introduced on PDF p. 46.':'Solutions to the pointer worksheet.',
 '← Return to the worksheet on PDF p. 46':'← Return to the worksheet',
 'As on p. 34, subtraction gives':'Pointer subtraction gives',
 'Corrections to p. 12:':'Evaluation-order rules:',
 'Also repeated on p. 43':'Array layout',
 'Screenshot question · reassigning p1':'Reassigning p1',
 'Screenshot · six ways to access the fourth element':'Six ways to access the fourth element',
 'Question embedded as screenshot':'Pointer exercise',
 'Screenshot exercise':'Array exercise',
 'C rendering of the PDF C++ example':'C pointer-to-array example',
 ' in PDF':'',
 'Prepared from all 53 pages of the supplied notes. Obvious transcription mistakes are repaired; consequential corrections and machine assumptions are marked. Additional practice entries split compound examples into independently reviewable exercises.':'Machine assumptions and consequential corrections are marked. Compound examples are split into independently reviewable exercises.',
}

def clean(value):
    for old,new in replacements.items():value=value.replace(old,new)
    value=re.sub(r'\bPDF\s+', '',value)
    value=re.sub(r'\s*·\s*pp?\.\s*\d+(?:[–,\s-]+\d+)*','',value)
    return value

# Remove archive UI, its serialized data, page badges, and page-only navigation.
text=re.sub(r'<section\b[^>]*\bid="source-pages"[^>]*>.*?</section>','',text,flags=re.S)
text=re.sub(r'<script\b[^>]*\bid="(?:source|coverage)-data"[^>]*>.*?</script>','',text,flags=re.S)
text=re.sub(r'<p class="source-credit">.*?</p>','',text,flags=re.S)
text=re.sub(r'<a\b[^>]*href="#source-pages"[^>]*>.*?</a>','',text,flags=re.S)
text=re.sub(r'<a\b[^>]*href="assets/c-programming-source\.pdf[^\"]*"[^>]*>.*?</a>','',text,flags=re.S)
text=re.sub(r'<a\b[^>]*href="[^\"]*\.pdf[^\"]*"[^>]*>(.*?)</a>',r'\1',text,flags=re.S|re.I)
text=re.sub(r'<span><strong>53</strong> PDF pages</span>','',text)
text=re.sub(r'<label for="question-page">.*?</label><select id="question-page">.*?</select>','',text,flags=re.S)
text=re.sub(r'<small>p\. \d+</small>','',text)
text=re.sub(r' data-(?:source-)?page="\d+"','',text)

# Keep question identifiers and storage keys stable so saved work survives.
def clean_questions(match):
    questions=json.loads(match[1])
    for question in questions:
        question.pop('page',None)
        for key,value in question.items():
            if isinstance(value,str) and key!='code':question[key]=clean(value)
    return '<script type="application/json" id="question-data">'+json.dumps(questions,ensure_ascii=False).replace('</','<\\/')+'</script>'
text=re.sub(r'<script type="application/json" id="question-data">(.*?)</script>',clean_questions,text,flags=re.S)
text=clean(text)
text=text.replace("  const sourcePages = JSON.parse($('#source-data').textContent);\n",'')
text=text.replace("  const coverage = JSON.parse($('#coverage-data').textContent);\n",'')
text=text.replace("    const page=$('#question-page').value;\n",'')
text=text.replace('textMatch&&kindMatch&&(!page||q.page===Number(page))','textMatch&&kindMatch')
text=text.replace("&&kind==='all'&&!page","&&kind==='all'")
text=text.replace("query||kind!=='all'||page?","query||kind!=='all'?")
text=re.sub(r"^  \$\('#question-page'\)\.addEventListener\([^\n]+\n",'',text,flags=re.M)
text=text.replace(" $('#question-page').value='';",'')
text=re.sub(r'  function showSource\(page\) \{.*?showSource\(1\);\n','',text,flags=re.S)

# Retire unused archive styling and the old page-number column.
text=re.sub(r'^\.(?:source-(?:credit|link|excerpt|panel)|page-map|index-grid small|q-index-list small)[^\n]*\n','',text,flags=re.M)
text=re.sub(r'\s*\.section-heading \.source-link \{[^}]*\}', '',text)
text=re.sub(r'\s*\.source-link \{[^}]*\}', '',text)
text=text.replace(', #source-pages','')
text=text.replace('48px minmax(0,1fr) 50px','48px minmax(0,1fr)')
text=text.replace('38px minmax(0,1fr) 36px','38px minmax(0,1fr)')

result=BeautifulSoup(text,'html.parser')
assert [q['id'] for q in result.select('.question')]==question_ids
assert [q.get_text() for q in result.select('pre.c-code')]==code_blocks
assert not result.select('a[href*=".pdf"],#source-pages,#source-data,#coverage-data,#question-page,[data-source-page],[data-page]')
assert not re.search(r'PDF|handwritten|screenshot|pp?\. \d',result.get_text(' ',strip=True),re.I)
path.write_text(text,encoding='utf-8',newline='\r\n')
print(f'Removed PDF links, archive, page metadata and page filter; retained {len(question_ids)} questions and {len(code_blocks)} C code blocks.')
