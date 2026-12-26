from pathlib import Path
from html import escape as E
import json, shutil, re

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'C_Language' / 'Programming.html'
WORK = Path(__file__).resolve().parent
sections = []
questions = []

def code(text):
    return '<pre class="c-code"><code>' + E(text.strip()) + '</code></pre>'

def table(head, rows):
    return '<div class="table-wrap"><table><thead><tr>' + ''.join('<th scope="col">'+x+'</th>' for x in head) + '</tr></thead><tbody>' + ''.join('<tr>'+''.join('<td>'+x+'</td>' for x in row)+'</tr>' for row in rows) + '</tbody></table></div>'

def note(text, correction=False):
    return '<div class="key-concept'+(' correction' if correction else '')+'">'+text+'</div>'

def section(id, title, pages, html):
    sections.append(dict(id=id,title=title,pages=pages,html=html))

def q(title, page, prompt, src, answer, why, aliases=(), tag='Practice', correction='', section_id=None):
    questions.append(dict(id='q'+str(len(questions)+1).zfill(3),title=title,page=page,prompt=prompt,code=src,answer=answer,why=why,aliases=list(aliases),tag=tag,correction=correction,section=section_id or sections[-1]['id']))

section('foundations','C essentials & the build process','1, 18, 53', '''
<p>C programs describe <strong>types, objects, expressions, control flow, and functions</strong>. In a hosted environment, execution starts at <code>main</code>; use <code>int main(void)</code>. Standard library I/O is declared in <code>&lt;stdio.h&gt;</code>.</p>
<div class="flow" aria-label="Build stages"><span>Source .c</span><b>→</b><span>Preprocessor</span><b>→</b><span>Compiler</span><b>→</b><span>Assembler</span><b>→</b><span>Linker + libraries</span><b>→</b><span>Executable → loader</span></div>
<ul><li><code>printf</code> adds no newline; write <code>\\n</code> explicitly. Escapes: <code>\\t</code> tab, <code>\\b</code> backspace, <code>\\&quot;</code> quote, <code>\\\\</code> backslash.</li><li>Text I/O is a stream of characters. <code>printf</code> is a library function; the format string controls conversions and must match the argument types.</li><li><strong>C always passes arguments by value.</strong> Passing a pointer copies its value; dereferencing that copy can modify the caller's object.</li></ul>
'''+table(['Format','Argument / use'],[['<code>%d</code>','<code>int</code>'],['<code>%u</code>','<code>unsigned int</code>'],['<code>%c</code>','Character code passed as <code>int</code>'],['<code>%f</code>','<code>double</code> in printf; float arguments are promoted'],['<code>%s</code>','Pointer to a null-terminated character sequence'],['<code>%p</code>','<code>void *</code>; cast object pointers to <code>(void *)</code>'],['<code>%zu</code> / <code>%td</code>','<code>size_t</code> / <code>ptrdiff_t</code>']]))

section('integers','Signed / unsigned, extension & truncation','1–4', '''
<p>For an <strong>N-bit unsigned integer</strong>, values are 0…2<sup>N</sup>−1; conversion to it reduces modulo 2<sup>N</sup>. Under the PDF's two's-complement model, signed values run from −2<sup>N−1</sup> to 2<sup>N−1</sup>−1.</p>
'''+table(['Operation','Rule','Example in the stated model'],[['Signed widening','Preserve the value; sign extension in two\'s complement','16-bit −9 → 32-bit −9'],['Unsigned widening','Preserve the value; zero extension','16-bit 65527 → 32-bit 65527'],['To unsigned','Reduce modulo destination range + 1','−9 → unsigned 32-bit 4294967287'],['To signed, out of range','C11/C17: implementation-defined result or implementation-defined signal','258 → 8-bit signed char commonly 2']])+note('<strong>Model used for numeric examples:</strong> 8-bit bytes, 8-bit signed plain char, 16-bit short, 32-bit int, 64-bit object pointers, ASCII, two\'s complement; out-of-range signed conversions use the common low-bit result. These are assumptions, not universal C guarantees. Signed arithmetic overflow is undefined. C11/C17 terminology is used throughout.')+'''
<div class="explorer" id="integer-lab"><h3>Try a conversion</h3><div class="controls"><label>Value <input id="int-value" type="number" value="-9" min="-2147483648" max="4294967295" step="1"></label><label>Source <select id="int-source"><option value="s16">signed 16-bit</option><option value="u16">unsigned 16-bit</option><option value="s8">signed 8-bit</option><option value="u8">unsigned 8-bit</option><option value="s32">signed 32-bit</option></select></label><label>Destination <select id="int-dest"><option value="s32">signed 32-bit</option><option value="u32">unsigned 32-bit</option><option value="s8">signed 8-bit</option><option value="u8">unsigned 8-bit</option><option value="s16">signed 16-bit</option></select></label></div><output id="int-result" aria-live="polite"></output><p class="small-note">A fixed-width teaching model. Signed narrowing uses the common two's-complement result.</p></div>
''')
q('Print signed −9 as signed and unsigned',2,'Predict the intended signed and unsigned values. Is the original format usage portable?',r'''int y = -9;
printf("%d", y);
printf("%u", y);''','-9, 4294967287','The 32-bit representation is 0xFFFFFFF7. To request the unsigned value correctly, use printf("%u", (unsigned)y).',tag='Example',correction='The second call passes a negative int to %u. The displayed number is the intended machine-model result; the original format mismatch has no portable output guarantee.')
q('Initialize an unsigned integer with −9',2,'What values does the PDF intend to display?',r'''unsigned int y = -9;
printf("%d", y);
printf("%u", y);''','-9, 4294967287','The assignment to unsigned is defined modulo 2^32. The %u call correctly prints 4294967287. The first call commonly prints −9 but does not have a portable guarantee.',tag='Example',correction='Use %u for y. For this out-of-range unsigned value, %d is not a valid portable way to reinterpret its representation.')
for title,src,ans,why,p in [
 ('Widen signed +9','short x = 9;\nint ix = x;','9','The positive value is preserved; extra high bits are zero.',2),
 ('Widen signed −9','short x = -9;\nint ix = x;','-9','The value is preserved; the two\'s-complement representation is sign-extended.',3),
 ('Signed −9 to unsigned int','short x = -9;\nunsigned int ix = x;','4294967287','Conversion to 32-bit unsigned gives 2^32 − 9.',3),
 ('Unsigned short −9 to int','unsigned short x = -9;\nint ix = x;','65527','x is 65527; a 32-bit int can represent it, so widening preserves 65527.',3),
 ('Unsigned short −9 to unsigned int','unsigned short x = -9;\nunsigned int ix = x;','65527','The unsigned-short value 65527 is preserved.',3)]: q(title,p,'Find ix under the stated data model.',src,ans,why,tag='Example')

section('promotions','Integer promotions','4–7', '''
<p>Before most integer arithmetic, <code>char</code> and <code>short</code> promote to <code>int</code> if every source value fits; otherwise they promote to <code>unsigned int</code>. Promotions also apply to the variadic arguments of <code>printf</code>. Plain <code>char</code> may be signed or unsigned.</p>
'''+code("char c = 'a';\nprintf(\"%d %c %d\", c, c, c-1);  // ASCII: 97 a 96")+note('<strong>Two separate steps:</strong> evaluate the expression after promotion → convert the result to the destination type. The destination does not change how the expression was evaluated.'))
q('Promote char 90',4,'What does this print?',r'''char c = 90;
printf("%d", c);''','90','c promotes to int, preserving 90.',tag='Example')
q('Narrow 258 to signed char',4,'Find the common 8-bit stored value, then the intended printed values.',r'''signed char a = 258;
printf("%d", a);
printf("%u", a);''','2, 2','The common narrowing result is 258 modulo 256 = 2; a then promotes to int. Use %d for the promoted int or cast to unsigned for %u.',tag='Example',correction='Converting 258 to signed char is implementation-defined in C11/C17. The model result 2 is not universal.')
q('A product before and after narrowing',5,'Give d and a*b in the stated signed-char model.',r'''char a = 30, b = 40;
char d = a*b;
printf("%d %d", d, a*b);''','-80, 1200','a and b promote to int, giving 1200. The common 8-bit signed conversion keeps 0xB0, interpreted as −80.',tag='Example',correction='The −80 result depends on signed plain char and the implementation-defined signed narrowing result.')
q('Promote signed char −65',5,'Give the signed value and the intended 32-bit unsigned interpretation.',r'''signed char f = -65;
printf("%d", f);
printf("%u", f);''','-65, 4294967231','The value promotes to int −65. An explicit (unsigned)f yields 2^32 − 65.',tag='Example',correction='The original negative int argument to %u is a format mismatch; use an explicit unsigned cast for a defined unsigned conversion.')
q('Promote unsigned char initialized with −65',5,'Give both intended printed values.',r'''unsigned char f = -65;
printf("%d", f);
printf("%u", f);''','191, 191','Conversion to 8-bit unsigned gives 256 − 65 = 191, then promotion to int preserves 191. %d matches that promotion; cast to unsigned for %u.',tag='Example')
q('Homework 1 · −3 to unsigned short',7,'Give the intended values for both conversions.',r'''int i = -3;
unsigned short u = i;
printf("%u", u);
printf("%d", u);''','65533, 65533','u = 2^16 − 3 = 65533. It promotes to int because all unsigned-short values fit in the assumed 32-bit int. Use %d, or cast to unsigned for %u.',tag='Homework',correction='Promotion is determined by representable range; unsigned short does not necessarily promote to unsigned int.')
q('Homework 2 · promote signed short −3',7,'Give the intended unsigned interpretation, then the signed value.',r'''signed short ix = -3;
printf("%u", ix);
printf("%d", ix);''','4294967293, -3','ix promotes to int −3. Cast ix to unsigned for the first intended conversion.',tag='Homework',correction='The uncast negative int with %u has no portable output guarantee.')
for typ,n in [('signed int',3),('signed char',4)]:
 q(f'Homework {n} · store the promoted sum',7,'Give a, b, and c using the common signed narrowing result.',f'''signed char a = 100;
signed char b = 200;
{typ} c = a+b;
printf("%d %d %d", a, b, c);''','100, -56, 44','The assumed conversion makes b = −56. Addition happens in int: 100 − 56 = 44; 44 fits both destination types.',tag='Homework',correction='Assigning 200 to signed char is implementation-defined in C11/C17; the PDF assumes −56.')

section('conversions','Arithmetic conversions & casts','5–6', '''
<p><code>(type)expression</code> explicitly converts a value. Integer division discards the fractional part toward zero. Converting a representable floating value to integer also discards the fraction.</p>
<ol><li>For real arithmetic, <code>long double</code>, then <code>double</code>, then <code>float</code> determines the common floating type.</li><li>Otherwise, apply integer promotions. With equal signedness, use the higher rank.</li><li>For mixed signedness: if the unsigned rank is at least as high, convert to unsigned; otherwise keep the signed type if it represents every unsigned value; failing that, use the unsigned counterpart of the signed type.</li></ol>
'''+note('A single “type hierarchy” is insufficient for all mixed signed/unsigned cases. With equal-rank <code>int</code> and <code>unsigned int</code>, the signed operand converts to unsigned. Floating narrowing may round; floating-to-integer out of range is undefined.',True))
q('Question 1 · integer division assigned to float',6,'Predict the exact printf output.',r'''int value1 = 10, value2 = 3;
float result = value1/value2;
printf("%f", result);''','3.000000','The division happens in int first, giving 3; assignment then converts 3 to float.',aliases=['3'],tag='PDF Question 1')
q('Question 2 · implicit floating conversion',6,'Predict printf output to its default six fractional places.',r'''int value1 = 10;
float value2 = 3;
float result = value1/value2;
printf("%f", result);''','3.333333','One operand is float, so the division is floating arithmetic. printf receives result promoted to double.',tag='PDF Question 2')
q('Question 3 · explicit conversion before division',6,'Predict the printf output.',r'''int value1 = 10, value2 = 3;
float result = (float)value1/value2;
printf("%f", result);''','3.333333','Casting an operand changes the division. Casting (value1/value2) instead would be too late.',tag='PDF Question 3')
q('Question 4 · signed versus unsigned comparison',6,'Which branch prints?',r'''unsigned int a = 1000;
int b = -1;
if (a > b) printf("a is BIG");
else       printf("a is SMALL");''','a is SMALL','b converts to UINT_MAX (4294967295 under the model). 1000 is smaller.',aliases=['small'],tag='Almost GATE PYQ',correction='The PDF marks “a is BIG”; the correct branch is “a is SMALL”.')

section('control','Conditionals, switch & loops','7–8, 10–11', '''
<ul><li><code>if</code> treats zero as false and nonzero as true. A <code>switch</code> controlling expression has integer type after promotion; labels are distinct integer constant expressions. <code>'A'</code> is a character constant; <code>"A"</code> is a string literal.</li><li>Switch jumps to the matching label, or to <code>default</code> if present. It then falls through until <code>break</code> or the end; label order need not be sorted.</li><li><code>for(init; test; step)</code>: init once → test → body → step → repeat. Any field can be omitted; an omitted test is true.</li><li><code>while</code> tests first. <code>do … while</code> executes the body at least once. A semicolon can be an empty loop body.</li></ul>
<div class="explorer"><h3>Trace the GATE 2015 switch</h3><p>For the question below, <code>j = 2</code> and <code>k = −1</code>.</p><div class="controls"><button type="button" id="switch-next">Next iteration</button><button type="button" id="switch-reset">Reset trace</button></div><div id="switch-result" aria-live="polite"></div></div>
''')
q('Switch fall-through example',8,'Write the two output lines.',r'''int num = 3;
switch (num) {
case 1: printf("case 1:\n");
case 3: printf("case 3:\n");
case 2: printf("case 2:\n"); break;
default: printf("Default:");
}''','case 3: case 2:','Execution starts at case 3, falls through to case 2, then breaks.',aliases=['case3 case2'],tag='Example')
q('A for loop with omitted fields',8,'How many times does the body run, and what is i at exit?',r'''int i = 0;
for (; i <= 9;) {
    i++;
    /* body */
}''','10, 10','The tests succeed for i = 0…9. The last increment makes i = 10.',tag='Example')
q('Check the delimiter and variable scope',8,'Is this valid C99-or-later code? If not, why?',r'''for (int i = 0; i <= 3; i++);
printf("%d", i);''','Compile-time error','The loop has an empty body, but its i is out of scope at printf. If i were declared before the loop, the printed value would be 4.',aliases=['compilation error','invalid','i out of scope'],tag='PDF Question',correction='The PDF answer 4 overlooks the scope of the for-declaration.')
q('Execute a do-while body once',8,'What is printed?',r'''int m = 3;
do {
    printf("%d", m);
    m = 0;
} while (m > 0);''','3','The body executes before the test; m becomes zero and the loop stops.',tag='Example')
q('Count every printf execution',10,'How many times does printf execute?',r'''int i, j, k = 0;
j = 2 * 3 / 4 + 2.0 / 5 + 8 / 5;
k -= --j;
for (i = 0; i < 5; i++) {
    switch (i+k) {
    case 1:
    case 2: printf("\n%d", i+k);
    case 3: printf("\n%d", i+k);
    default: printf("\n%d", i+k);
    }
}''','10','j receives 2 from 1 + 0.4 + 1; --j is 1 and k becomes −1. For i = 0…4, printf executes 1, 1, 3, 3, 2 times.',tag='GATE CSE 2015 · pp. 10–11')

section('operators','Operators, precedence & bit operations','9–11, 14–16', '''
<p><strong>Precedence groups expressions; associativity resolves grouping at equal precedence.</strong> Neither determines the evaluation order of unrelated operands. <code>a &lt; b &lt; c</code> means <code>(a &lt; b) &lt; c</code>; test a range with <code>a &lt; b &amp;&amp; b &lt; c</code>.</p>
'''+table(['High → low','Operators','Associativity'],[
 ['Postfix','<code>() [] . -&gt; x++ x--</code>','Left'],['Unary / cast','<code>++x --x + - ! ~ * &amp; sizeof (type)</code>','Right'],['Multiplicative','<code>* / %</code>','Left'],['Additive','<code>+ -</code>','Left'],['Shift','<code>&lt;&lt; &gt;&gt;</code>','Left'],['Relational','<code>&lt; &lt;= &gt; &gt;=</code>','Left'],['Equality','<code>== !=</code>','Left'],['Bitwise AND, XOR, OR','<code>&amp;</code> then <code>^</code> then <code>|</code> (three levels)','Left'],['Logical AND, OR','<code>&amp;&amp;</code> then <code>||</code> (two levels)','Left'],['Conditional','<code>?:</code>','Right'],['Assignment','<code>= += -= *= /= %= &lt;&lt;= &gt;&gt;= &amp;= ^= |=</code>','Right'],['Comma','<code>,</code>','Left']])+'''
<ul><li><code>&amp; | ^ ~</code> operate on bits; <code>&amp;&amp; || !</code> operate on truth values and return 0 or 1. Only the logical AND/OR operators short-circuit.</li><li><code>x &amp; 1u</code> tests the low bit; <code>x &amp;= x-1</code> clears the lowest set bit for unsigned x (for x ≠ 0, it removes exactly one 1).</li><li>Unsigned left shift multiplies modulo the type's range; unsigned right shift divides by a power of two. Shift counts must be nonnegative and less than the promoted operand's width. Signed left shift has additional representability restrictions; right shift of a negative signed value is implementation-defined in C11/C17.</li><li><code>++2</code>, <code>++(a+2*b)</code>, and <code>--3</code> violate operand constraints: an increment/decrement operand must be a modifiable lvalue. <code>- -3</code> is two unary minuses and is valid.</li><li><code>(e1, e2)</code> evaluates e1, then e2, and yields e2's value. Parentheses matter: <code>a = x, y</code> assigns x; <code>a = (x, y)</code> assigns y.</li></ul>
''')
q('Chained comparison',9,'For a=40, b=50, c=30, does this print True or False?',r'''int a=40, b=50, c=30;
if (a < b < c) printf("True");
else           printf("False");''','True','(40 < 50) is 1; then 1 < 30 is true. This is not a valid test that c exceeds both a and b.',tag='Example')
q('Bitwise AND and XOR',9,'Evaluate both expressions (decimal answers).',r'''0b11001 & 0b01101   /* bit notation: 25 & 13 */
0b11001 ^ 0b01101   /* bit notation: 25 ^ 13 */''','9, 20','AND gives 01001 = 9. XOR gives 10100 = 20. Binary literal syntax is shown as notation; in C11/C17 use decimal or hexadecimal constants.',tag='Examples · pp. 9–10')
q('Odd or even using a bit test',10,'What is printed for number=13?',r'''unsigned number = 13, test = 1;
if (number & test) printf("Odd");
else               printf("Even");''','Odd','The least significant bit is set in 13.',tag='Example')
q('Left and right shift by three',10,'Find the two values, using 32-bit unsigned arithmetic.',r'''unsigned x = 18891;
/* find x << 3, then x >> 3 */''','151128, 2361','18891 × 8 = 151128; integer division by 8 gives 2361.',tag='Example')
q('Comma loop · last condition i<=5',11,'How many times does the body execute?',r'''int j = 2;
for (int i=0; j>=0, i<=5; i++) {
    j--;
}''','6','The comma operator discards j>=0 and uses i<=5. i takes values 0,1,2,3,4,5.',tag='Example',correction='The PDF says five iterations; the correct count is six.')
q('Comma loop · last condition j>=0',11,'How many times does the body execute?',r'''int j = 2;
for (int i=0; i<=5, j>=0; i++) {
    j--;
}''','3','The controlling value is j>=0. The body runs with j equal to 2, 1, and 0.',tag='Example')
q('Homework 1 · compound left shift',14,'Find ii.',r'''int ii = 10;
ii <<= 1;
printf("%d", ii);''','20','1010 shifted left once is 10100 = 20.',tag='Homework')
q('Homework 2 · equality versus assignment',15,'Find var1.',r'''int var1=1, var2=12, var3=12;
var1 = var2 == var3;
printf("%d", var1);''','1','Equality binds more tightly than assignment: var1 = (12 == 12).',tag='Homework')
q('Homework 3 · two unary minuses',15,'What is printed?',r'''int var = - -3;
printf("%d", var);''','3','The whitespace separates two minus tokens. This is −(−3), not decrementing a constant.',tag='Homework')
q('Homework 6 · comma with and without parentheses',16,'Give c, d.',r'''int a=3, b=5, c, d;
c = a,b;
d = (a,b);
printf("c=%d, d=%d", c, d);''','3, 5','c = a,b parses as (c=a),b. d=(a,b) assigns the last value, b.',aliases=['c=3 d=5'],tag='Homework')
q('Homework 7 · a discarded comparison',16,'Give b, c.',r'''int a=10, b=5, c=3;
b != !a;
c = !!a;
printf("%d\t%d", b,c);''','5, 1','The comparison result is discarded, so b stays 5. !!10 normalizes truth to 1.',tag='Homework')
q('Homework 8 · when do !i and ~i agree?',16,'Find the input i for which the message prints, assuming two\'s complement.',r'''int i;
scanf("%d", &i);
if (!i == ~i) printf("same this time\n");''','-1','If i is nonzero, !i is zero, requiring ~i=0, hence i=−1. For i=0, !i=1 but ~i=−1.',tag='Homework')
q('Homework 9 · a shift without assignment',16,'What is printed?',r'''int a = 2;
if (a >> 1) printf("%d", a);''','2','a>>1 produces 1 for the condition but never assigns to a.',tag='Homework')

section('sequencing','Evaluation order & short-circuiting','12–16', '''
<p><strong>Parse first; evaluate only in the order C guarantees.</strong> Function argument order and most arithmetic operand orders are unspecified. Unsequenced modifications of one scalar, or a modification unsequenced relative to reading its value, can make behavior undefined.</p>
'''+table(['Expression','Guaranteed sequencing'],[['<code>A &amp;&amp; B</code>','A first; B only if A is true. A finishes before B.'],['<code>A || B</code>','A first; B only if A is false. A finishes before B.'],['<code>A ? B : C</code>','A first; exactly one of B and C is evaluated.'],['<code>(A, B)</code>','A finishes before B. This is the comma operator, not a comma separating function arguments.'],['Successive full expressions','An expression statement / controlling full expression finishes before the next full expression.']])+note('<strong>Corrections to p. 12:</strong> evaluation is not universally left to right. <code>x = a++</code> is defined: x gets the old value and a increments by the end of the full expression. <code>i = i++</code>, <code>x = a++ + a++</code>, and <code>a[i++] = i</code> are undefined in C11/C17. A function call\'s argument-separating commas do not sequence its arguments.',True)+'''
<div class="explorer"><h3>Step through short-circuit OR</h3><p><code>i=0, j=1, k=2; m = i++ || j++ || k++;</code></p><div class="controls"><button id="logic-next" type="button">Next operand</button><button id="logic-reset" type="button">Reset trace</button></div><div id="logic-result" aria-live="polite"></div></div>
''')
q('Function argument evaluation',12,'Classify the behavior when power reads n.',r'''printf("%d %d\n", ++n, power(w,n));''','Undefined behavior','The modification of n and the read of n in a different argument are unsequenced. The comma separates arguments and is not the comma operator.',aliases=['undefined','ub'],tag='PDF example')
for title,src,ans,why in [
 ('OR skips c++','int a=1,b=1,c=1;\nif (a==b || c++) printf("%d", c);','1','a==b is true, so c++ is skipped.'),
 ('AND evaluates c++','int a=1,b=1,c=1;\nif (a==b && c++) printf("%d", c);','2','The first operand is true. c++ yields 1 (true), then c is 2 before the body.'),
 ('False AND skips the increment','int a=1,b=1,c=1;\nif (a!=b && c++) printf("%d", c);\nprintf("%d", c);','1','The if body is skipped and c++ is not evaluated.'),
 ('A postfix increment before an AND test','int i=1;\nif (i++ && (i==1)) printf("YES");\nelse printf("NO");','NO','The old i is true, then i becomes 2 before testing i==1.'),
 ('Three OR operands','int i=0,j=1,k=2,m;\nm = i++ || j++ || k++;\nprintf("%d %d %d %d",m,i,j,k);','1, 1, 2, 2','i++ yields 0, j++ yields 1, and k++ is skipped. Logical OR yields 1.')]: q(title,13,'Predict the output.',src,ans,why)
for title,src,ans,why in [
 ('AND binds more tightly than OR','int x=1,y=0,z=5;\nint a = x && y || z++;\nprintf("%d",z);\nprintf("%d",a);','61','(x&&y) is false, so z++ is evaluated. z becomes 6 and a is 1; the two calls print 61 with no separator.'),
 ('A true left operand skips a whole subexpression','int x,i=4,j=7;\nx = j || i++ && 1;\nprintf("%d",i);','4','j is nonzero, so the entire right operand (i++ && 1) is skipped.'),
 ('All three prefix increments with AND','int i=3,j=2,k=0,m;\nm = ++i && ++j && ++k;\nprintf("%d, %d, %d, %d",i,j,k,m);','4, 3, 1, 1','Each increment produces a nonzero value, so all operands are evaluated.'),
 ('OR skips the AND group','int i=3,j=2,k=0,m;\nm = ++i || ++j && ++k;\nprintf("%d, %d, %d, %d",i,j,k,m);','4, 2, 0, 1','++i yields 4, so (++j && ++k) is skipped.'),
 ('Mix bitwise and logical operators','int k,i=50,j=100,l;\ni = i | (j && 100);\nk = i || (j || 100);\nl = i & (j && 100);\nprintf("%d %d",i,j);\nprintf("%d %d",k,l);','51 1001 1','j&&100 is 1. Therefore i=50|1=51, k=1, l=51&1=1. With no separator between calls, the actual output is 51 1001 1.')]: q(title,14,'Predict the exact output (including the absence of extra separators).',src,ans,why)
q('Homework 4 · three compound logical expressions',15,'Give result, x, y, z.',r'''int x=7, y=10, z=5, result=0;
result = ++y - 10 || z - 5 && x++;
result += y++ - 11 || z++ - 5 && x++;
result += y+1 > 11 && (z++ >= 6 || x++);
printf("%d, %d, %d, %d", result,x,y,z);''','2, 7, 12, 7','First: ++y gives 11 and OR stops, result=1. Second: y++−11 is 0; z++−5 is 0, so x++ is skipped; y=12,z=6. Third: y+1>11 and z++>=6 are true, so x++ is skipped again; result=2,z=7.',tag='Homework')
q('Homework 5 · zero short-circuits everything',15,'Predict the output.',r'''int a=0;
if (0 && a++==0) printf("Inside if\n");
else printf("else");
printf("%d\n", a);''','else0','The left operand of && is false, so a++ is skipped. The two calls concatenate else and 0.',tag='Homework')

section('declarations','Names, declarations & function prototypes','11, 16–17', '''
<ul><li>Identifiers use letters, digits, and underscores, and cannot start with a digit. They are case-sensitive. Avoid reserved underscore names: all leading-underscore names at file scope, and names beginning <code>__</code> or underscore + uppercase anywhere.</li><li>A declaration introduces a name and type; a definition also defines the object/function. <code>extern int n;</code> normally declares; <code>int n = 0;</code> defines. File-scope <code>int n;</code> is a tentative definition.</li><li><code>const double e = 2.71828182845905;</code> prevents assignment through e; it does not make every such variable an integer constant expression in C.</li><li>Give each function a return type and declare it before use. <code>int mul(int a, int b);</code> and <code>int mul(int, int);</code> are equivalent prototypes. Parameter names may be omitted in declarations.</li><li>In C11/C17, <code>int f(void)</code> explicitly means no parameters; <code>int f()</code> in a declaration leaves parameter information unspecified. Omitted return types and implicit function declarations are not valid modern C.</li></ul>
'''+note('The PDF attributes implicit int to C99. It belongs to older C; C99 removed it. Examples here supply explicit return types and correct obvious transcription mistakes such as <code>foat</code>, <code>inr</code>, and missing <code>-&gt;</code>. Snippets omit ordinary headers/prototypes unless those are the point of the question.',True))
q('Which function declarations are valid modern C?',16,'How many of these declarations are valid C11/C17?',r'''int mul(int a, int b);
int mul(int, int);
mul(int a, int b);
mul(int, int);''','2','Only the first two supply the required return type. Names of parameters are optional in a prototype.',tag='PDF declaration examples',correction='The PDF lists all four as acceptable; the last two rely on obsolete implicit int.')

section('functions','Function calls, scope & memory layout','17–19', '''
<p>An <strong>activation record</strong> describes one active call: parameters, local state, return address, and saved execution state. The ABI and optimization choices determine its actual layout. Recursive calls have distinct automatic objects; a static local is shared.</p>
'''+table(['Concept','Meaning'],[['Scope','Where a name is in scope: file, block, function (labels), or function-prototype scope.'],['Visibility / hiding','An inner declaration can hide an outer declaration with the same name.'],['Lifetime','When an object exists; different from where its name is visible.'],['Storage durations','Automatic, static, allocated (dynamic), and C11 thread storage duration.']])+'''
<div class="memory-layout"><div><strong>Call stack</strong><span>Typical location of active call frames / automatic state</span></div><div><strong>Heap / allocator</strong><span>Allocated objects persist until deallocated</span></div><div><strong>Static data</strong><span>Globals / static locals; initialized data and zero-initialized data</span></div><div><strong>Code + literals</strong><span>Instructions and read-only data in a typical implementation</span></div></div>
'''+note('These memory regions are a useful implementation model, not a required C layout. Sequential calls <code>func1(); func2(); func3();</code> do not keep all three call frames active at once. Heap/stack growth directions and limits depend on the system.',True))
q('Inner scope hides an outer variable',17,'Give the inner floating value and outer integer output.',r'''int scope = 10;
{
    float scope = 2.98;
    printf("Inner block scope : %f\n", scope);
}
printf("Outer block scope : %d\n", scope);''','2.980000, 10','The inner scope variable is a separate object; leaving the block makes the outer declaration visible again.',tag='Example')
q('Fake swap · integer parameters',18,'Give a and b after the call.',r'''void swap(int x, int y) {
    int temp=x; x=y; y=temp;
}
/* in main */
int a=3, b=4;
swap(a,b);
printf("a = %d, b = %d",a,b);''','3, 4','Only the parameter copies x and y are swapped; a and b are unchanged.',tag='Example')

section('storage','Storage classes & linkage','19–25', '''
'''+table(['Declaration','Scope / linkage','Duration','Without explicit initializer'],[['Block <code>int x;</code> / <code>auto int x;</code>','Block / none','Automatic','Indeterminate; initialize before reading'],['Block <code>register int x;</code>','Block / none','Automatic','Indeterminate; allocation to a CPU register is only a hint'],['Block <code>static int x;</code>','Block / none','Static','Zero; retains its value between calls'],['File <code>int x;</code>','File / external by default','Static','Zero (tentative definition)'],['File <code>static int x;</code>','File / internal','Static','Zero; name is local to the translation unit'],['<code>extern int x;</code>','Scope depends on placement; normally external linkage','Refers to an object defined elsewhere','Declaration alone does not allocate or initialize the object']])+'''
<ul><li><strong>static</strong> at block scope changes duration; at file scope it gives internal linkage. Both kinds of object persist for the program's execution.</li><li><strong>extern</strong> refers to a linked name; supply one definition when the object is used. Put shared declarations in a header and one definition in a source file.</li><li>An unused extern declaration or unused function prototype does not itself require a definition. A declaration can be repeated compatibly; definitions and conflicting redeclarations obey stricter rules.</li><li>For the C11/C17 model, <code>&amp;x</code> is prohibited if x is declared register. File-scope <code>auto int x;</code> is invalid. Executable assignment statements cannot appear at file scope.</li></ul>
''')
q('Global zero and initialized static local',21,'Give out, in.',r'''static int out;
int main(void) {
    static int in = 10;
    printf("global: %d, local: %d",out,in);
}''','0, 10','Static-duration objects are zero-initialized unless explicitly initialized.',tag='Example')
q('Static Example 1 · persistent count',21,'Give the three printed counts.',r'''void increment(void) {
    static int count = 0;
    count++;
    printf("%d ",count);
}
/* main */ increment(); increment(); increment();''','1, 2, 3','There is one count object across all calls. Its initializer is not repeated on each invocation.',tag='PDF Static Example 1')
q('Static Example 2 · separate local and global y',21,'What does main print?',r'''static int y=5;
void fun(void) { static int y; y++; }
int main(void) { fun(); printf("%d",y); }''','5','fun changes its own local static y, not the global object.',tag='PDF Static Example 2')
q('Static Example 3 · main also hides global y',21,'What does main print?',r'''static int y=1;
void fun(void) { static int y; y=5; }
int main(void) {
    static int y=2;
    fun(); printf("%d",y);
}''','2','Each y is a distinct object; main selects its own local declaration.',tag='PDF Static Example 3')
q('Static Example 4 · two persistent counters',22,'Find x after the four iterations.',r'''int fun1(void) { static int y=5; return --y; }
int fun2(void) { static int y;   return ++y; }
int main(void) {
    int x=0;
    for (int i=1; i<5; i++) x += fun1() + fun2();
    printf("%d",x);
}''','20','The pairs are (4,1), (3,2), (2,3), (1,4). Each adds 5. Their relative call order is unspecified but they modify separate static objects.',tag='PDF Static Example 4')
q('Extern Example 1 · declaration already visible',22,'What prints with or without the block extern declaration?',r'''int max;
int main(void) {
    extern int max;
    printf("%d",max);
    max=5;
}''','0','The block extern refers to the same zero-initialized file-scope object. Removing it still leaves the earlier global declaration visible.',tag='PDF Extern Example 1')
q('Extern Example 2 · definition later in the file',22,'What is printed?',r'''int main(void) {
    extern int max;
    printf("%d",max);
    max=5;
}
int max;''','0','The block declaration refers to the external-linkage definition later in the translation unit.',tag='PDF Extern Example 2')
q('One shared variable in two source files',23,'List the six values printed, in order.',r'''/* main.c */
extern int gInt;
void change_extern(void);
int main(void) {
    printf("main1 gInt %d\n",gInt);
    change_extern();
    gInt=5;
    change_extern();
    printf("main2 gInt %d\n",gInt);
}
/* extern.c: compile and link with main.c */
int gInt;
void change_extern(void) {
    printf("change_extern1 gInt %d\n",gInt);
    gInt=10;
    printf("change_extern2 gInt %d\n",gInt);
}''','0, 0, 10, 5, 10, 10','Both files refer to the same object. Linking main.c alone normally fails because the used object and function have no definitions.',tag='Two-file example')
q('Extern Example 3 · missing definition',23,'Classify the normal build failure.',r'''int main(void) {
    extern int num;
    num=20;
    printf("%d",num);
} /* no definition of num in any linked file */''','Linker error','The declaration supplies the type, but the used external object still needs a definition.',aliases=['link error','undefined reference'],tag='PDF Extern Example 3')
q('Extern Example 4 · unused declaration, local hides it',23,'Does the missing external definition prevent this program printing 5?',r'''extern int i;
int main(void) {
    int i=5;
    printf("%d",i);
}''','No','Only the automatic local i is used; the extern declaration is not a reference requiring a definition.',aliases=['5','no error'],tag='PDF Extern Example 4')
q('Extern Example 5 · unused external object',24,'What is printed?',r'''extern int i;
int main(void) { printf("Hello"); }''','Hello','The external name i is only declared and never used.',tag='PDF Extern Example 5')
q('Extern Example 6 · unused function prototype',24,'What is printed if func has no definition?',r'''void func(void);
int main(void) { printf("Hello"); }''','Hello','There is no call to func, so its declaration alone does not require a definition.',tag='PDF Extern Example 6')
q('Homework 1 · which object is defined for other files?',24,'Which of s, t, u is defined here with external linkage?',r'''extern int s;
int t;
static int u;
int main(void) {}''','t','t is a tentative definition with external linkage. u has internal linkage. s is an external declaration; no definition of s is supplied here.',tag='Homework')
q('Homework 2 · extern then local definition in one block',24,'Does this print 100?',r'''int main(void) {
    extern int i;
    printf("%d",i);
    int i=50;
    return 0;
}
int i=100;''','Compile-time error','The same block redeclares i with incompatible linkage: the extern declaration and automatic definition conflict. A declaration does not get overwritten by a later runtime value.',aliases=['compilation error','invalid'],tag='Homework',correction='The PDF gives 100. The original same-block declarations require a diagnostic; there is no valid output to predict.')
q('Homework 3 · shared external increments',25,'What is printed?',r'''extern int i;
void func(void) { i++; }
int main(void) {
    func(); i++;
    printf("%d",i);
}
int i;''','2','The file-scope object starts at zero; func and main increment the same object.',tag='Homework')
q('Assignment outside a function',24,'Classify the line i=5.',r'''extern int i;
extern int i;
int i=10;
i=5;
int main(void) {}''','Compile-time error','Compatible extern declarations may repeat, but a standalone assignment statement is not allowed at file scope.',aliases=['compilation error','invalid'],tag='PDF example')

section('recursion','Recursion & static state','25–28', '''
<p>Track three things separately: <strong>each call's argument / automatic variables</strong>, <strong>shared static state</strong>, and <strong>work delayed until the call returns</strong>. A base case must be reached; writing a test is not enough if the recursive argument never changes.</p>
<div class="explorer"><h3>Watch shared static state while calls return</h3><p>The first question starts with <code>static int n=5</code>. Each call decrements the same n; printing happens while unwinding.</p><div class="controls"><button id="rec-next" type="button">Next call / return</button><button id="rec-reset" type="button">Reset trace</button></div><div id="rec-result" aria-live="polite"></div></div>
''')
q('Static n printed after recursion returns',25,'Give the output of one initial call to func().',r'''void func(void) {
    static int n=5;
    if (n==0) return;
    n--;
    func();
    printf("%d",n);
}''','00000','Five calls reach printf. All read the same static n, which is zero after the deepest call.',aliases=['0 0 0 0 0'])
q('Post-decrement recursive argument',26,'What happens for fun(3)?',r'''void fun(int n) {
    if (n==0) return;
    fun(n--);
    printf("%d",n);
}''','Non-terminating recursion','Each recursive call receives the old value 3. Decrementing the caller\'s local n does not change that argument. No printf is reached in ordinary execution; resource exhaustion is typical, but C specifies no universal recursion limit.',aliases=['infinite recursion','stack overflow'])
q('Static pre-decrement with printing on return',26,'Give the output of the first recurse() call.',r'''void recurse(void) {
    static int i=4;
    if (--i) {
        recurse();
        printf("%d",i);
    }
}''','000','The calls see --i equal to 3,2,1,0. Only the first three enter the if and print while unwinding; i is zero for all.',aliases=['0 0 0'],correction='The PDF says four zeros. Only three printf calls execute.')
q('Mutual recursion',26,'Write the output lines for func1(3).',r'''void func2(int n);
void func1(int n) {
    if (n>0) { printf("func1 %d\n",n); func2(n-1); }
}
void func2(int n) {
    if (n>0) { printf("func2 %d\n",n); func1(n-1); }
}''','func1 3 func2 2 func1 1','The calls alternate with n=3,2,1,0; the final n=0 call prints nothing.',tag='PDF Question · pp. 26–27')
q('Shared static increment in f',27,'Find f(1), starting from a fresh program.',r'''int f(int n) {
    static int i=1;
    if (n>=5) return n;
    n=n+i;
    i++;
    return f(n);
}''','7','The (n,i) pairs on entry are (1,1), (2,2), (4,3), (7,4). The last call returns 7.',tag='GATE CSE 2004')
q('A static value reused while unwinding',27,'Find f(5) from fresh static state.',r'''int f(int n) {
    static int r=0;
    if (n<=0) return 1;
    if (n>3) {
        r=n;
        return f(n-2)+2;
    }
    return f(n-1)+r;
}''','18','r becomes 5 at n=5. Calls at n=3,2,1 each add 5; n=0 returns 1; the outer call adds 2. Total: 1+5+5+5+2=18.',tag='GATE CSE 2007 · pp. 27–28')
q('Print argument and shared counter around recursion',28,'Give the complete digit sequence for count(3).',r'''void count(int n) {
    static int d=1;
    printf("%d",n);
    printf("%d",d);
    d++;
    if (n>1) count(n-1);
    printf("%d",d);
}''','312213444','Before recursing: 3,1 then 2,2 then 1,3. All three returns print the final d=4.',aliases=['3 1 2 2 1 3 4 4 4'])

section('pointers','Pointers & passing addresses','28–30, 39', '''
<p><code>int *p = &amp;x;</code>: p stores a pointer to x; <code>*p</code> designates x. <code>p = q</code> copies a pointer value; <code>*p = *q</code> copies the pointed-to value. In <code>int *p, x;</code>, only p is a pointer.</p>
'''+table(['Expression','Meaning'],[['<code>&amp;x</code>','Address of an addressable object x'],['<code>p</code>','Pointer value stored in p'],['<code>*p</code>','Object designated by p; access requires a valid live target'],['<code>&amp;p</code>','Address of the pointer object itself (type int ** if p is int *)']])+note('<code>&amp;125</code>, <code>&amp;(x+y)</code>, and the address of a register object are invalid in the C11/C17 model. <code>int *p;</code> does create a pointer object, but its automatic value is indeterminate until initialized; <code>*p=5</code> does not allocate an int.',True))
q('Dereferencing to read the same object',29,'Give a and b.',r'''int c=5;
int *p=&c;
int a=4*(c+5);
int b=4*(*p+5);''','40, 40','*p designates c; the two arithmetic expressions use the same value 5.',tag='Example')
q('Screenshot question · reassigning p1',29,'Give x, y after all statements.',r'''int x=5, y=15;
int *p1, *p2;
p1=&x;
p2=&y;
*p1=10;
*p2=*p1;
p1=p2;
*p1=20;
printf("%d %d",x,y);''','10, 20','x becomes 10; y first becomes 10. Then p1 points to y, so the final assignment changes y to 20.',tag='Question embedded as screenshot')
q('Pass the address to change x',29,'What does main print?',r'''void change(int *p) { *p = *p + 10; }
int main(void) {
    int x=20;
    change(&x);
    printf("%d",x);
}''','30','The pointer parameter is a copy of &x, but *p designates main\'s x.',tag='Example')
q('Reassign a pointer parameter, then write',30,'Give i, j.',r'''void f(int *p, int *q) { p=q; *p=2; }
int i=0, j=1;
int main(void) {
    f(&i,&j);
    printf("%d %d\n",i,j);
}''','0, 2','p is reassigned to point to j. The following *p=2 changes j, not i.',tag='GATE 2010')
q('Fake swap · swapping pointer copies',30,'Give x, y after swap(&x,&y).',r'''void swap(int *a, int *b) {
    int *t=a; a=b; b=t;
}
/* main */ int x=100,y=200;
swap(&x,&y);''','100, 200','Only the local pointer parameters are exchanged; neither integer is written.',tag='PDF Fake swap')
q('Real swap · exchange pointed-to values',30,'Give x, y after swap(&x,&y).',r'''void swap(int *a, int *b) {
    int t=*a; *a=*b; *b=t;
}
/* main */ int x=100,y=200;
swap(&x,&y);''','200, 100','The writes are to the actual caller objects designated by a and b.',tag='PDF Swap',correction='The PDF repeats the old values in the final comment; the successful swap produces 200,100.')
q('An uninitialized pointer is not an allocated int',39,'Classify this program fragment.',r'''int *p;
*p=5;
printf("%d",*p);''','Undefined behavior','The automatic pointer is uninitialized; no valid pointed-to object has been established.',aliases=['ub','undefined'],tag='PDF Illegal example')

section('arrays','Arrays, indexing & sizeof','30–33, 36', '''
<p>An array is a contiguous sequence of elements, <strong>not a pointer object</strong>. In most expressions its name converts (“decays”) to a pointer to its first element. Important exceptions include <code>sizeof array</code> and <code>&amp;array</code>.</p>
'''+code('int a[5] = {2,4,6,8,22};\nint *p = a;             // a converts to &a[0]\n// a[i] == *(a+i) == i[a]\n// a = p; and a++; are invalid; p = a; and p++; can be valid.')+'''
<ul><li>Omitting an initialized array's bound lets the initializer determine its size. Any remaining elements in a partly initialized array are zero-initialized.</li><li><code>char t[5]={'a','b','c','d'};</code> and <code>char s[5]="abcd";</code> contain a null terminator. Their 4-element versions do not. <code>char s[]="abcd";</code> has size 5; <code>char s[]={'a','b','c','d'};</code> has size 4.</li><li><code>sizeof</code> yields <code>size_t</code>. It does not evaluate an ordinary non-VLA operand: <code>sizeof(i++)</code> leaves i unchanged. Variably modified types are an important exception.</li><li><code>sizeof a / sizeof a[0]</code> counts actual array elements; it does not work after a has become a pointer parameter. Function parameters written <code>int a[]</code>, <code>int a[2]</code>, or <code>int a[50]</code> adjust to <code>int *a</code> (without a static minimum-bound contract).</li></ul>
'''+note('“sizeof is always evaluated at compile time” and “all pointers always have the same size” are overstatements. Sizes depend on the implementation; the numeric exercises use the data model stated above.',True))
q('Add to the value versus move the pointer',31,'Evaluate (*addr)+4 and *(addr+4).',r'''int a[]={3,6,9,12,15};
int *addr=&a[0];''','7, 15','(*addr)+4 adds 4 to value 3; *(addr+4) selects a[4].')
q('Which indexing equivalence is NOT true?',32,'Choose A, B, C, or D.',r'''int A[20], *p, x;
p=A;
/* A */ p=A;       /* equivalent to p=&A[0] */
/* B */ x=p[4];    /* equivalent to x=*(p+4) */
/* C */ x=p[3];    /* equivalent to x=*(A+3) */
/* D */ x=*A+7;    /* equivalent to x=A[7] */''','D','*A+7 is A[0]+7, while A[7] is *(A+7).')
q('Screenshot · six ways to access the fourth element',32,'What value do all six expressions select?',r'''int a[]={1,2,3,4,5,6,7,8,9,10};
int *pa=a;
/* a[3], 3[a], *(a+3), pa[3], 3[pa], *(pa+3) */''','4','Subscript syntax is defined using pointer addition and dereferencing; all six select index 3.',tag='Screenshot exercise')
q('sizeof does not increment an ordinary int',32,'Give the two printed values under the stated model.',r'''int i=1;
printf("%zu\n",sizeof(i++));
printf("%d",i);''','4, 1','sizeof examines the type of its non-VLA operand without evaluating i++.',tag='PDF Interesting example',correction='The source uses %d for sizeof; the format is corrected to %zu.')
q('sizeof a sum of two chars',32,'What size is printed under the stated model?',r'''char c='a', d='b';
printf("%zu\n",sizeof(c+d));''','4','Both chars promote to int, so the expression has type int.')
q('Sizes of four object pointer types',33,'Give the sizes in the assumed 64-bit pointer model.',r'''char *t, c;
int i, *p;
printf("%zu %zu %zu %zu\n",
       sizeof(t),sizeof(&c),sizeof(&i),sizeof(p));''','8, 8, 8, 8','Each is an object-pointer type in this model. No uninitialized value is read by sizeof.',correction='A 64-bit architecture alone does not establish a portable guarantee that every pointer type is 8 bytes.')
q('sizeof pointer versus array',33,'Give sizeof(p), sizeof(a).',r'''int a[10];
int *p=a;
printf("%zu %zu\n",sizeof(p),sizeof(a));''','8, 40','p is one pointer; a is ten ints. sizeof prevents array-to-pointer conversion.')
q('Post-decrement a pointer while deriving another',33,'Give *b, *c.',r'''int a[]={1,2,4,8};
int *b=a+2;
int *c=b-- + 1;
printf("%d %d",*b,*c);''','2, 8','c is formed from the old b (a+2) plus 1, so c=a+3. b then becomes a+1.')
q('Passing a 1D array through either spelling',36,'Are func(int *p) and func(int p[]) equivalent parameter types?',r'''int a[5]={1,2,3,4,5};
/* func(a); accepts either declaration: */
void func(int *p);
void func(int p[]);''','Yes','The array parameter is adjusted to a pointer parameter. No complete array is copied; pass the element count separately.',aliases=['equivalent'],tag='PDF Examples 1–2')

section('pointer-arithmetic','Pointer arithmetic & byte views','33–34, 41–43', '''
<p><code>p+k</code> advances by k <strong>elements of the pointed-to type</strong>. Its byte stride is <code>k*sizeof *p</code>. Subtracting compatible pointers into the same array gives an element count of type <code>ptrdiff_t</code>; print it with <code>%td</code>.</p>
<ul><li>Valid: pointer ± integer within an array (including its one-past position), same-array pointer subtraction, and appropriate pointer comparisons. Never dereference one-past.</li><li>Invalid operand combinations: pointer + pointer, pointer × pointer, pointer / pointer, pointer % pointer. Ordered comparisons need the relevant common-array / aggregate relationship; unrelated pointer subtraction is undefined.</li><li>Inspect object representations using <code>unsigned char *</code>. Casting to an unrelated pointer type does not grant arbitrary alignment, arithmetic, or dereference rights.</li></ul>
<div class="explorer"><h3>See how a pointer's type changes its stride</h3><div class="controls"><label>Pointed-to type <select id="stride-type"><option value="1">char · 1 byte</option><option value="2">short · 2 bytes</option><option value="4" selected>int · 4 bytes</option><option value="16">int[4] · 16 bytes</option></select></label><label>Element offset <input id="stride-offset" type="number" min="0" max="6" value="2"></label></div><div class="cells" id="stride-cells"></div><output id="stride-result" aria-live="polite"></output><p class="small-note">Illustrative base address 1000; six elements. Offset 6 is one-past and cannot be dereferenced.</p></div>
''')
q('Subtract pointers in the same array',34,'Find p2-p1.',r'''int a[10];
int *p1=a, *p2=p1+3;
printf("%td",p2-p1);''','3','The byte difference is 12 in this model; pointer subtraction divides by the element size to give 3.',tag='Also repeated on p. 43')
q('Tricky Question 1 · cast a string pointer to int *',34,'Give the intended characters; then read the portability correction.',r'''char str[]="Stanford University";
char a=str[1];
char b=*(char *)((int *)str+3);
/* intended display: printf("%c %c",a,b); */''','t, v','The lecture\'s byte-offset calculation is 3×4=12, and str[12] is v. A portable direct expression is str[12].',tag='PDF Tricky 1 · Stanford attribution',correction='The source has printf(a)/printf(b), which are invalid calls. Even with those fixed, alignment and pointer arithmetic through int * are not guaranteed for this char array; t,v is the lecture-model answer, not a portable execution guarantee.')
q('Tricky Question 2 · arithmetic through short *',34,'Give the intended *p1, *p2 in the lecture byte-offset model.',r'''int a[]={1,2,3,4,5,6,7,8,9,10};
int *ip=a+2;
int *p1=(int *)((short *)ip+4);
int *p2=(int *)((short *)(ip-2)+2);
/* intended: printf("%d %d",*p1,*p2); */''','5, 2','Starting at a[2], four 2-byte steps intend a[4]. Starting at a[0], two 2-byte steps intend a[1]. Use ip+2 and a+1 directly for these results.',tag='PDF Tricky 2',correction='Arithmetic on the cast short * is not generally valid across an int array. The PDF also omits the necessary format strings and dereferences in printf.')
q('Tricky Question 3 · element distance versus byte distance',34,'Give both distances under the stated model.',r'''int a[4]={6,7,8,9};
printf("%td\n",&a[2]-&a[0]);
/* byte distance in a representation view of the entire array */
unsigned char *bytes=(unsigned char *)&a;
printf("%td\n",(bytes+2*sizeof a[0])-bytes);''','2, 8','Two integer elements correspond to 2×4=8 bytes. The byte version is written using one representation view of the entire array.',tag='PDF Tricky 3',correction='The source has a missing parenthesis and %d for pointer differences. The byte-offset teaching intent is preserved with a well-defined representation view.')

section('endian','Little endian & big endian','35–36', '''
<p>Endianness is the byte order <strong>inside one multibyte value</strong>. Little endian stores its least significant byte at the lowest address; big endian stores its most significant byte there. Array element order stays unchanged.</p>
<div class="explorer"><h3>Inspect four bytes in address order</h3><div class="controls"><label>Unsigned 32-bit value <input type="number" id="endian-value" min="0" max="4294967295" value="511"></label><label>Byte order <select id="endian-order"><option value="little">Little endian</option><option value="big">Big endian</option></select></label><label><input type="checkbox" id="endian-signed"> Interpret each byte as signed char</label></div><div class="cells" id="endian-cells"></div><output id="endian-result" aria-live="polite"></output></div>
''')
q('Inspect the bytes of int 5',35,'List the four bytes from low to high address for little endian, then big endian.',r'''int i=5;
unsigned char *c=(unsigned char *)&i;
/* inspect c[0], c[1], c[2], c[3] */''','5 0 0 0; 0 0 0 5','The model uses four bytes per int. Little endian places 05 first; big endian places 05 last.',tag='PDF Example · pp. 35–36')
q('Tricky · signed char view of 511',36,'What is the first byte value on a little-endian machine with signed plain char?',r'''int i=511;
char *p=(char *)&i;
printf("The first byte= %d\n",*p);''','-1','511 is 0x000001FF. Its first byte is 0xFF, interpreted as −1 by the assumed signed char, then promoted to int. An unsigned-char view would give 255.',tag='PDF Tricky example')

section('strings','Strings & null termination','30–31, 36–37, 42', '''
<p>A C string is a character sequence terminated by <code>'\\0'</code>. There is no built-in string object type. <code>printf("%s",p)</code> reads until the terminator; p must point to a suitable accessible sequence.</p>
'''+code('char c[10]="Hello";  // H e l l o \\0 \\0 \\0 \\0 \\0\nprintf("%s",c+1);    // ello\nchar a[]="Hello"; a[0]=\'g\';  // writable array copy\nconst char *t="Hello";         // points to a string literal; do not modify')+'''
<ul><li><code>char c[5]="Hello";</code> is permitted as a character-array initializer, but contains no terminator. Passing it to unbounded <code>%s</code> or strlen reads beyond its bounds: undefined behavior.</li><li><code>'\\0'</code> is a character; <code>"\\0"</code> is an array literal and decays to a pointer. Compare characters with the former.</li><li>String literals have static storage duration; modifying one is undefined. Reassigning a pointer to another literal is different from changing literal contents.</li><li><code>const char *sports[5]</code> is an array of pointers; <code>char sports[5][10]</code> is an array of writable character arrays.</li></ul>
'''+code("size_t my_strlen(const char *s) {\n    size_t n=0;\n    while (s[n] != '\\0') n++;\n    return n;\n}")+note('Uninitialized array elements are not universally null. Only omitted elements of an initialized array are zero-initialized. String literals are not guaranteed to reside in physical ROM.',True))
q('Print a whole string and a suffix',36,'Give the exact combined output.',r'''char c[10]="Hello";
printf("%s",c);
printf("%s",c+1);''','Helloello','The second call starts at the second character; the calls add no separator.',tag='PDF example')
q('A five-character array with no terminator',37,'Classify the %s call.',r'''char c[5]="Hello";
printf("%s",c);''','Undefined behavior','No null terminator fits in the array. %s requires a terminator before accessible storage ends.',aliases=['ub','undefined'],tag='PDF example')
q('my_strlen · off-by-one version',37,'What value does this version return for "hello"?',r'''int my_strlen(char *c) {
    int i=0;
    while (c[i++]!='\0');
    return i;
}''','6','The final failed test also increments i when reading the terminator. Return i−1, or use the corrected implementation above.',tag='PDF my_strlen version 1')
q('my_strlen · pointer-walking version',37,'What value does the corrected version return for "hello"?',r'''int my_strlen(char *c) {
    int i=0;
    while (*c!='\0') { c++; i++; }
    return i;
}''','5','One increment occurs per non-null character.',tag='PDF my_strlen version 2',correction='The PDF compares *c with "\\0"; that is a pointer literal. The intended character comparison is corrected to \'\\0\'.')
q('Writable arrays versus string literals',37,'Which modification is defined: A, B, both, or neither?',r'''char c[]="Hello";
c[0]='g';             /* A */
char *t="Hello";
t[0]='g';             /* B */''','A','c owns a writable array copy. t points into a string literal, whose modification is undefined.',tag='PDF Important example')
q('Sports names · array of pointers or character arrays',42,'Which version permits sports[1][0]=\'t\': A or B?',r'''/* A */ const char *sports[5]={
    "golf","hockey","football","cricket","shooting"};
/* B */ char sports[5][10]={
    "golf","hockey","football","cricket","shooting"};''','B','B stores writable character arrays. A stores pointers to literals (and const prevents assignment through them).',tag='PDF sports example',correction='The PDF writable version is declared char sports[5], which cannot hold five strings. It needs a second dimension.')

section('double-pointers','Double & triple pointers','37–39', '''
<p><code>int **pp=&amp;p;</code> points to a pointer object. <code>*pp</code> designates p; <code>**pp</code> designates the int that p targets. To replace a caller's pointer value, pass that pointer's address.</p>
'''+code('int x=100,y=200;\nint *p=&x;\nint **pp=&p;\n*pp=&y;         // changes p\n**pp=250;       // changes y')+note('A returned pointer to a local object becomes dangling when the object\'s lifetime ends. Its value becomes indeterminate; it does not automatically become NULL. Dereferencing it is undefined.',True))
q('Redirect p1 through p2',37,'Give the two outputs.',r'''int x=100, y=200;
int *p1=&x, **p2=&p1;
printf("%d ",**p2);
*p2=&y;
printf("%d ",**p2);''','100, 200','*p2 is p1. Assigning &y to it redirects p1 to y.',tag='PDF double-pointer example')
q('Three levels of reading through pointer expressions',37,'Give the three assigned values of k.',r'''int k, x[3]={5,7,9};
int *myptr=x;
int **ourptr=&myptr;
k=*myptr;
k=(**ourptr)+1;
k=*(*ourptr+1);''','5, 6, 7','The first reads x[0]; the second adds 1 to its value; the third advances the int pointer to x[1].',tag='PDF Example')
q('Aliasing through an int * and an int **',38,'Find the return value of f(c,b,a).',r'''int f(int x, int *py, int **ppz) {
    int y,z;
    **ppz += 1;
    z=**ppz;
    *py += 2;
    y=*py;
    x += 3;
    return x+y+z;
}
/* main */ int c=4; int *b=&c; int **a=&b;
printf("%d",f(c,b,a));''','19','c becomes 5 through **ppz (z=5), then 7 through *py (y=7). x is its own copy of 4 and becomes 7. Return 7+7+5=19.',tag='GATE 2008')
q('Advance a caller-owned pointer',38,'What is *q after inc_ptr(&q)?',r'''void inc_ptr(int **h) { *h=*h+1; }
/* main */ int A[3]={50,60,70};
int *q=A;
inc_ptr(&q);
printf("*q = %d\n",*q);''','60','*h designates q. q advances to A[1].',aliases=['*q=60'])
q('Increment the pointer, then increment the pointee',38,'What does this print?',r'''int x[]={2,4,6,8,10};
int *p=x;
int **pp=&p;
(*pp)++;
(*(*pp))++;
printf("%d\n",*p);''','5','The first increment moves p to x[1]. The second changes x[1] from 4 to 5.',tag='Berkeley attribution in PDF')
q('Redirecting to a callee-local object',38,'Classify the final printf in main.',r'''void foo(int **p) {
    int j=11;
    *p=&j;
    printf("%d",**p);
}
int main(void) {
    int i=10;
    int *p=&i;
    foo(&p);
    printf("%d",*p);
}''','Undefined behavior','While foo is active, its printf can print 11. On return, j\'s lifetime ends. main\'s p no longer points to a live int.',aliases=['ub','undefined'],correction='The pointer becomes dangling/indeterminate, not NULL. A crash is possible but not required.')
q('Write through one, two, and three indirections',39,'Find i.',r'''int i=10,*p,**q,***r;
p=&i;
*p=15;
q=&p;
**q=20;
r=&q;
***r=(*p)+1;
printf("%d",i);''','21','Each indirection chain ultimately designates the same i. Its successive values are 15,20,21.')
q('Character arithmetic in a pointer expression',39,'Give the lecture-intended suffix on ASCII, then check the original expression\'s validity.',r'''char c[]="GATE2011";
char *p=c;
printf("%s",p+p[3]-p[1]);''','2011','The intended offset is \'E\'−\'A\'=4, and c+4 points to "2011". Write p+(p[3]-p[1]) to compute that offset before the pointer addition.',tag='GATE 2011 label in PDF',correction='The original is grouped (p+p[3])-p[1]. On ASCII, its intermediate p+69 is outside the array, so it has undefined behavior even though the final intended offset is 4. The array initializer also needs double quotes.')

section('multidimensional','2D / 3D arrays & row-major layout','39–43', '''
<p><code>int a[R][C]</code> is an array of R rows, each an array of C ints. In most expressions, a converts to <code>int (*)[C]</code>, a pointer to its first row. It does <strong>not</strong> convert to <code>int **</code>.</p>
'''+table(['Expression','Type / meaning for int a[R][C]'],[['<code>a</code> (after conversion)','<code>int (*)[C]</code>; first row'],['<code>a+i</code>','Pointer to row i; stride C*sizeof(int)'],['<code>*(a+i)</code> / <code>a[i]</code>','Row array; usually converts to pointer to its first int'],['<code>*(*(a+i)+j)</code> / <code>a[i][j]</code>','The int at valid row i, column j'],['<code>**a</code>','Value a[0][0], not an address'],['<code>&amp;a</code>','<code>int (*)[R][C]</code>; pointer to the complete array']])+note('<strong>Row-major byte offset:</strong> <code>(i*C + j)*sizeof(int)</code>. For <code>int a[X][Y][Z]</code>, it is <code>((i*Y+j)*Z+k)*sizeof(int)</code>. Contiguous storage does not make out-of-range indexing within a row valid.')+'''
<div class="explorer"><h3>Map a cell to its row-major address</h3><p><code>int a[4][4] = {{1,2,3,10},{4,5,6,11},{7,8,9,12},{16,15,14,13}};</code></p><div class="controls"><label>Row <input type="number" id="matrix-row" min="0" max="3" value="1"></label><label>Column <input type="number" id="matrix-col" min="0" max="3" value="2"></label></div><div id="matrix-grid" class="matrix-grid" role="group" aria-label="Select a matrix cell"></div><output id="matrix-result" aria-live="polite"></output></div>
''')
q('2D-array expressions from the PDF diagram',39,'Give a[1][2], *(*(a+1)+2), and **a.',r'''int a[4][4]={
    {1,2,3,10},{4,5,6,11},
    {7,8,9,12},{16,15,14,13}
};''','6, 6, 1','The first two select row 1, column 2. **a reads a[0][0]=1.',tag='PDF diagram exercise',correction='The source says **a is address 1000; it is the integer value 1.')
q('Cross-row pointer and subscript shortcuts',39,'Are these valid ways to reach later rows?',r'''/* same a[4][4] as the previous question */
*( *a + 6 );
a[0][6];
*( *(a+1) + 6 );
*( *(a+3) - 2 );
a[3][-2];''','Undefined behavior','Each expression crosses the bounds of its own four-int row subarray. The lecture imagines values 6,6,9,9,9 by flattening storage; use valid indices a[1][2] and a[2][2] instead.',aliases=['ub','undefined'],tag='PDF diagram expressions',correction='The row-major layout does not permit treating an individual row pointer as a pointer into one large int[16].')
q('Flatten the 2×4 row-major example',40,'List the eight values in increasing address order.',r'''int numbers[2][4]={{1,3,5,7},{2,4,6,8}};''','1, 3, 5, 7, 2, 4, 6, 8','All elements of row 0 precede all elements of row 1.',tag='PDF layout illustration')
q('3D-array pointer differences',43,'Give the lecture-model row/element distances; then read the validity note.',r'''int a[2][3][4];
/* A */ a[1]-a[0]
/* B */ a[1][2]-a[0][1]''','3, 16','The first plane begins 3 rows after the first; row [1][2] begins 16 ints after row [0][1]. Valid byte offsets from a representation view of the whole array are 48 and 64 in the model.',tag='PDF complex-pointer example',correction='As pointer subtractions, these operands belong to different subarrays; strict C does not define these cross-subarray differences. 3 and 16 describe the intended layout distances only.')

section('array-pointers','Pointer to array, array of pointers & parameters','41–44', '''
<p>Read the parentheses carefully: <code>int (*p)[4]</code> is one pointer to an array of four ints; <code>int *p[4]</code> is an array of four pointers to int. <code>[]</code> binds more tightly than an unparenthesized <code>*</code>.</p>
'''+code('int a[5];\nint *p=a;           // p+1 advances one int (4 model bytes)\nint (*whole)[5]=&a; // whole+1 advances one whole array (20 model bytes)')+'''
<p>For a 2D-array parameter, the <strong>row width must be known</strong> so row-pointer arithmetic has a stride. These declarations adjust to the same parameter type:</p>
'''+code('void f(int a[][4]);\nvoid f(int a[10][4]);\nvoid f(int (*a)[4]);\n// VLA form, if supported: void g(size_t r, size_t c, int a[r][c]);')+note('<code>int **</code> is suitable for a pointer to an int-pointer object or a decayed array of int pointers; it is incompatible with a contiguous 2D int array. <code>int a[rows][]</code> leaves the element type incomplete and is invalid.'))
q('Compare int * with pointer to the complete array',41,'Give the byte strides of p++ and ptr++ in the model.',r'''int arr[5];
int *p=arr;
int (*ptr)[5]=&arr;
p++;
ptr++;''','4, 20','p advances by sizeof(int); ptr advances by sizeof(int[5]). Their initial addresses refer to the same start but their types differ.',tag='C rendering of the PDF C++ example')
q('Loop through a pointer to a four-int array',41,'List the output values.',r'''int a[4]={1,2,3,4};
int (*p)[4]=&a;
for (int i=0; i<4; ++i) printf("%d\n",*(*p+i));''','1, 2, 3, 4','*p is the row array, which converts to a pointer to a[0] when i is added.')
q('Cast a one-past whole-array pointer back to int *',42,'Give the lecture-intended value, then read the validity note.',r'''int a[]={1,2,3,4,5,6};
int *ptr=(int *)(&a+1);
printf("%d ",*(ptr-1));''','6','The lecture uses the complete-array one-past address, then steps back one int. A clear guaranteed way to express the intent is int *ptr=a+6; then *(ptr-1) is 6.',correction='The cast from a one-past pointer to the entire array to a one-past pointer to its element type is a portability subtlety. The source trick is retained, but the equivalent intent is written directly with a+6 for valid same-array arithmetic.')
q('Access b through an array of pointers',42,'Give *arrop[1] and **(arrop+1).',r'''int a=10,b=20,c=50;
int *arrop[3]={&a,&b,&c};''','20, 20','arrop[1] and *(arrop+1) are pointers to b. One additional dereference reads 20.',tag='PDF diagram exercise')
q('Unsequenced pointer updates inside printf',42,'Can the original single call have a defined predicted output?',r'''int a[]={1,2,3}, b[]={10,20,30}, c[]={5,6,7};
int *arr[]={a,b,c};
int **pp=arr;
pp++;
printf("%d, %d, %d, %d",
       pp[1][2], **(pp++), (**pp)++, **pp);''','Undefined behavior','pp is modified in one argument and read in other unsequenced arguments. Also the pointed-to int is modified/read without sequencing. Evaluating the four arguments as separate statements from left to right gives the intended 7,10,5,6, but that is a different, sequenced program.',aliases=['ub','undefined'],correction='The PDF assumes left-to-right arguments and gives 7,10,5,6. Function-argument commas do not establish this order; its $d typo is also corrected to %d.')
q('Valid and invalid 2D-array parameter forms',43,'Which two listed forms are incompatible or incomplete for int a[x][y]?',r'''/* A */ void func(int (*a)[y]);
/* B */ void func(int a[][y]);
/* C */ void func(int a[x][y]);
/* D */ void func(int a[z][y]);
/* E */ void func(int **a);
/* F */ void func(int a[x][]);''','E, F','A–D adjust to a pointer to a y-int row, assuming the dimensions are in scope. E expects pointer-to-pointer, not a row pointer. F omits the required inner dimension.',tag='PDF parameter checklist')

section('complex-declarations','Read complex declarations','43–44', '''
<p>Start at the identifier, respect parentheses, read postfix <code>[]</code> / <code>()</code> before an outward <code>*</code>, and end at the base type. Translate <code>*</code> as “pointer to”, <code>[N]</code> as “array of N”, and <code>(parameters)</code> as “function taking … returning”.</p>
<div class="explorer"><h3>Declaration reader</h3><label for="declaration-choice">Choose a declaration from the PDF</label><select id="declaration-choice"></select><output id="declaration-result" aria-live="polite"></output></div>
''')
decls=[
 ('int *p[10];','p is an array of 10 pointers to int.'),
 ('int (*p)[10];','p is a pointer to an array of 10 ints.'),
 ('int *f();','f is a function returning a pointer to int; in a C11/C17 declaration, () leaves the parameters unspecified.'),
 ('int (*pf)();','pf is a pointer to a function returning int; its parameter types are unspecified in this C11/C17 declaration.'),
 ('int (*pf)(int);','pf is a pointer to a function taking int and returning int.'),
 ('int (*f)(int *);','f is a pointer to a function taking a pointer to int and returning int.'),
 ('int *(*(*fp1)(int))[10];','fp1 is a pointer to a function taking int and returning a pointer to an array of 10 pointers to int.'),
 ('int (*p[5])();','p is an array of 5 pointers to functions returning int; parameters are unspecified in these C11/C17 declarations.'),
 ('int (*x[10])(char *);','x is an array of 10 pointers to functions taking char * and returning int.')
]
for i,(src,ans) in enumerate(decls):
 q('Translate · '+src,44,'Translate this declaration into English.',src,ans,'Read outward from the identifier; [] and function-call-style () bind before an unparenthesized *. A char * parameter is a pointer to char, not a guarantee that it points to a string.',tag='PDF declaration '+str(i+1))
q('Swap entries of an array of pointers',44,'What is printed after changing a[2] and swapping arr entries?',r'''void swap(int **x, int i, int j) {
    int *temp=x[i]; x[i]=x[j]; x[j]=temp;
}
int main(void) {
    int a[6]={1,2,3};
    int (*p)[6]=&a;
    int *arr[3]={a,a+2,a+4};
    p[0][2]=5;
    swap(arr,1,2);
    printf("%d\n",*arr[2]);
}''','5','a becomes {1,2,5,0,0,0}. Swapping pointer entries gives arr={a,a+4,a+2}; *arr[2] is a[2]=5.',tag='PDF Pointer Question 3 · pp. 44–45')

section('pointer-increment','Combining dereference & increment','45–46', '''
'''+table(['Expression','Grouping','Effect'],[['<code>*p++</code>','<code>*(p++)</code>','Use the old pointer; advance p'],['<code>(*p)++</code>','<code>(*p)++</code>','Use old pointee value; increment the pointee'],['<code>++*p</code>','<code>++(*p)</code>','Increment the pointee; yield its new value'],['<code>*++p</code>','<code>*(++p)</code>','Advance p first; designate the new target'],['<code>++*p++</code>','<code>++(*(p++))</code>','Advance the pointer, increment the old pointee, yield the new pointee value']])+note('Check bounds for every pointer update and dereference. Creating a one-past pointer is allowed; dereferencing it is not.'))
q('Question 1 · prefix through p, then postfix n',45,'Give the two printed values and final n.',r'''int n=3;
int *p=&n;
printf("n=%d\n",++*p);
printf("n=%d\n",n++);''','4, 4, 5','++*p increments n to 4 and yields 4. n++ yields 4, then n becomes 5.',tag='PDF Pointer arithmetic Question 1')
q('Question 2 · ++*ptr++',45,'Which character is printed?',r'''char data='a';
char *ptr=&data;
printf("%c",++*ptr++);''','b','Parse as ++(*(ptr++)). ptr advances to one-past the single character, while its old target data increments to b. The final one-past ptr is not dereferenced.',tag='PDF Pointer arithmetic Question 2 · pp. 45–46')

section('void-allocation','Void pointers, malloc & free','46', '''
<p><code>void *</code> is a generic <strong>object pointer</strong>. Convert it to the correct object-pointer type before dereferencing; standard C defines neither <code>void *</code> arithmetic nor dereferencing a void object. No general object/function-pointer interchange is guaranteed.</p>
'''+code('int a=7;\nvoid *v=&a;\nprintf("%d",*(int *)v);\n\nint *p=malloc(10 * sizeof *p);   // #include <stdlib.h>; no cast needed in C\nif (p != NULL) {\n    p[6]=42;\n    free(p);\n    p=NULL;\n}')+'''
<ul><li><code>malloc</code> returns a suitably aligned allocated block on success, with uninitialized contents; on failure it returns a null pointer. Check size calculations for overflow in general code.</li><li><code>free(p)</code> ends the allocation's lifetime. It does not assign NULL to p or to aliases; only a null pointer or a valid allocation pointer may be freed, and an allocation must not be freed twice.</li><li>The pointer variable can have automatic duration while the object it points to has allocated duration. Freeing the target does not destroy the pointer variable.</li></ul>
''')
q('Read an int through void *',46,'Find the printed integer and model sizeof(void *).',r'''int a=7;
void *p=&a;
printf("Integer variable is = %d",*(int *)p);
printf("%zu\n",sizeof(void *));''','7, 8','Convert the generic pointer back to int * before dereferencing. Its model size is 8; the actual size is implementation-dependent.',tag='PDF void-pointer example')
q('Allocate ten integers and set the seventh',46,'What is ip[6] after a successful allocation and assignment?',r'''int *ip=malloc(sizeof(int)*10);
if (ip) ip[6]=42;''','42','The allocation holds 10 int objects worth of storage. Index 6 is the seventh element. Other elements remain uninitialized.',tag='PDF allocation example')
q('Where are the pointer and its allocation?',46,'Under the usual stack/heap model, which part is on the heap?',r'''void foo(void) {
    int a=9;
    int b[3]={2,7,8};
    char *c=malloc(100);
}''','The allocated 100-byte block','a, b, and the pointer object c have automatic duration; the separately allocated block has allocated duration. As written, successful allocation is leaked when c is lost on return.',aliases=['100-byte block','allocated block','malloc block'],correction='Actual placement of automatic objects in a stack is an implementation model, not a C requirement.')
q('Print a pointer after free',46,'Is printing the same address after free guaranteed?',r'''struct node { int value; };
struct node *ptr=malloc(sizeof *ptr);
printf("%p",(void *)ptr); /* assume 0x522f1c0 */
free(ptr);
printf("%p",(void *)ptr);''','No','The allocation\'s lifetime ends at free. The pointer value becomes indeterminate; a repeated address is not a defined guarantee. Assign ptr=NULL before using it again.',aliases=['undefined behavior','ub','not guaranteed'],correction='The PDF promises the old address. Even evaluating a dangling/indeterminate pointer is not portable; the original %p arguments also need conversion to void *.')

section('memory-errors','Memory leaks & dangling pointers','47–48', '''
'''+table(['Problem','Cause','What fixes it'],[['Memory leak','An allocation is no longer reachable, or is never released when no longer needed','Retain ownership and free each successful allocation'],['Dangling pointer','Its former target\'s lifetime has ended (free, block exit, function return)','Stop using every alias; establish a new valid target'],['Null pointer','Points to no object by construction','Check before dereference; distinct from dangling'],['Uninitialized pointer','No valid initial pointer value was stored','Initialize before evaluating it']])+note('Setting one pointer to NULL after free does not repair other aliases. A later malloc may reuse the same address; do not treat a stale alias as a valid pointer to the new allocation.'))
q('Leak Example 1 · lose the only local owner',47,'Does a successful allocation leak?',r'''void func(void) { char *ch=malloc(10); }
int main(void) { func(); }''','Yes','The pointer ch goes out of scope with no free and no retained alias.',tag='PDF Leak Example 1')
q('Leak Example 2 · overwrite the only pointer',47,'How many bytes from the first allocation become unreachable (assuming success)?',r'''int *x;
x=malloc(8);
x=malloc(4);''','8','Replacing x loses the only pointer to the first block. The second block remains reachable through x, but still needs freeing.',tag='PDF Leak Example 2')
q('Leak Example 3 · retain an alias',47,'Is the first allocation unreachable after x is reassigned?',r'''int *x=malloc(8);
int *y=x;
x=malloc(4);
/* later: free(y); free(x); */''','No','y retains the first allocation; x retains the second. Both must be freed, assuming successful allocations.',tag='PDF Leak Example 3',correction='The original omits y\'s declaration. Keeping an alias prevents immediate loss, but does not replace calling free.')
q('Leak Example 4 · discard malloc result',47,'What problem occurs on success?',r'''malloc(8);''','Memory leak','The only returned pointer is immediately discarded.',aliases=['leak'],tag='PDF Leak Example 4')
q('Return an automatic character array',47,'Classify the final write.',r'''char *func(void) {
    char str[10]={'H','e','l','l','o'};
    return str;
}
int main(void) {
    char *c=func();
    *c='a';
}''','Undefined behavior','str\'s lifetime ends when func returns. Returning its address does not extend that lifetime.',aliases=['ub','undefined'],tag='PDF Dangling Example 1')
q('A freed alias followed by another malloc',48,'Classify the final assignment, assuming both allocations succeed.',r'''int *p=malloc(8);
int *q=p;
free(p);
int *r=malloc(8);
*q=5;''','Undefined behavior','q refers to the former allocation and must not be used, even if malloc reuses the numerical address. Use r for the new block.',aliases=['ub','undefined'],tag='PDF Question 1')
q('Global pointer to a callee-local int',48,'Classify *q=5 after foo returns.',r'''int *q;
void foo(void) { int a; q=&a; }
int main(void) { foo(); *q=5; }''','Undefined behavior','The global pointer outlives the automatic object a. q becomes dangling/indeterminate when a\'s lifetime ends; it is not automatically NULL.',aliases=['ub','undefined'])
q('Inner-block lifetime ends before the function',48,'Classify the final write.',r'''void we(void) {
    int *ptr;
    { int x; ptr=&x; }
    *ptr=3;
}''','Undefined behavior','x has block lifetime. It is already dead when the inner block ends, even though we has not returned.',aliases=['ub','undefined'],correction='A nested block does not necessarily create a separate function activation record; lifetime still ends at block exit.')

section('structures','Structures, typedef & structure pointers','48–51', '''
<p>A <code>struct</code> groups named members that can have different types. Each member has its own storage. A structure may contain padding between or after members; do not infer member positions by adding nominal sizes.</p>
'''+code('struct employee { int id; char name[50]; float salary; };\nstruct employee e1, e2;\n// Equivalent object-declaration style:\n// struct employee { ... } e1, e2;\n\ntypedef unsigned char Byte;\ntypedef int dollars;\ntypedef struct bk {\n    char title[50], author[50], subject[100];\n    int book_id;\n} Book;\nBook book1={"title","author1","sub",123};\nBook books[10];\n// Arrays are not assignable: book1.author="author"; is invalid.\n// For this known-fitting literal: strcpy(book1.author,"author");\n\nstruct Box { int width, length, height; };\nstruct Box b={3,4,5};\nstruct Box *pBox=&b;\n// b.width == (*pBox).width == pBox->width\n\nstruct test { char name[20]; int *ptr_mem; };\nint x=5; struct test t1; t1.ptr_mem=&x;')+'''
<ul><li><code>typedef</code> introduces an alias for a type; it does not allocate an object or create a distinct new type. A struct tag and typedef name use different name spaces.</li><li>Structures can be assigned, passed by value, and returned by value, including their array members. A copied pointer member still points to the same target (a shallow copy).</li><li>Use <code>obj.member</code> or <code>ptr-&gt;member</code>. Access arrays of structs using normal indexing. Initialize strings before printing them.</li><li>Assigning a string literal to an existing character-array member is invalid. Copy into sufficient writable storage with a suitable string-copy operation, or choose a pointer member when pointer reassignment is intended.</li></ul>
''')
q('Read a Box member through three expressions',50,'Give the three integer values.',r'''struct Box { int width,length,height; };
struct Box b={0};
struct Box *pBox=&b;
b.width=3;
/* b.width, (*pBox).width, pBox->width */''','3, 3, 3','All three access the same width member.',tag='PDF pointer-to-struct example')
q('Structure layout · do casts locate members reliably?',50,'Can these casts portably replace ptr->dept_code and ptr->cgpa?',r'''struct stud { int roll; char dept_code[25]; float cgpa; };
struct stud group[10];
struct stud *ptr=group;
ptr++;
/* source guesses */
printf("%s",(int *)ptr+1);
printf("%f",*((char *)((int *)ptr+1)+25));''','No','Use ptr->dept_code and ptr->cgpa after initializing them. The first guess passes int * to %s; the second reads a char (promoted to int) with %f, which requires double. Padding and alignment also invalidate guessed field offsets.',aliases=['undefined behavior','invalid','not portable'],tag='PDF untested layout example',correction='The original says “last printf not tested”. Both guesses are unsuitable. Member access or offsetof with the correct type is the proper approach.')
q('Question 1 · reassign pointer members via t *',50,'List the three pairs of output strings.',r'''typedef struct { char *a; char *b; } t;
void f2(t *p) {
    p->a="V";
    p->b="W";
    printf("%s %s\n",p->a,p->b);
}
int main(void) {
    t s={"A","B"};
    printf("%s %s\n",s.a,s.b);
    f2(&s);
    printf("%s %s\n",s.a,s.b);
}''','A B; V W; V W','f2 changes the pointer members inside main\'s structure. It does not modify any string-literal contents.',tag='PDF Struct Question 1')
q('Question 2 · return a structure by value',51,'List the three output strings.',r'''struct student { char *name; };
struct student s;
struct student fun(void) {
    s.name="newton";
    printf("%s\n",s.name);
    s.name="alan";
    return s;
}
int main(void) {
    struct student m=fun();
    printf("%s\n",m.name);
    m.name="turing";
    printf("%s\n",s.name);
}''','newton, alan, alan','m receives a copy of s. Changing m.name to a different pointer value does not change s.name.',tag='PDF Struct Question 2',correction='The source defines fun but calls func; that naming typo is corrected.')
q('Question 3 · m->x++ versus m++->x',51,'Give the six printed values.',r'''struct student { int x; };
struct student s[2];
int main(void) {
    s[0].x=10; s[1].x=1;
    struct student *m=s;
    printf("%d\n",m->x++);
    printf("%d\n",m->x);
    printf("%d\n",m++->x);
    printf("%d\n",m->x);
    printf("%d\n",++m->x);
    printf("%d\n",m->x);
}''','10, 11, 11, 1, 2, 2','m->x++ increments the member, m++->x advances the pointer after using its old target, and ++m->x is ++(m->x).',tag='PDF Struct Question 3')
q('Question 4 · value copy versus structure pointer',51,'Give the three printed x values.',r'''typedef struct Point { int x; int y; } Point;
void changeX1(Point pt)  { pt.x=11; }
void changeX2(Point *pt) { pt->x=33; }
void changeX3(Point *pt) { (*pt).x=44; }
int main(void) {
    Point my_pt={1,2};
    changeX1(my_pt); printf("%d",my_pt.x);
    my_pt.x=1, my_pt.y=2;
    changeX2(&my_pt); printf("%d",my_pt.x);
    my_pt.x=1, my_pt.y=2;
    changeX3(&my_pt); printf("%d",my_pt.x);
}''','1, 33, 44','The first function only changes a structure copy. The other two change the caller\'s member through its address. With no separators the actual output is 13344.',tag='PDF Struct Question 4',correction='The source has a missing member semicolon and a parameter-name typo in changeX1; both are corrected.')

section('io-macros','Character I/O & macros','52–53', '''
<p><code>getchar()</code> returns the next byte as an unsigned-char value converted to <code>int</code>, or <code>EOF</code>. Store it in int to distinguish EOF. <code>putchar(c)</code> writes one character; its printf analogue is <code>printf("%c",c)</code>, not <code>&amp;c</code>.</p>
'''+code('int c=getchar();\nif (c != EOF) putchar(c);')+'''
<p>Preprocessing expands macros as tokens before compilation. Parenthesize each parameter and the complete replacement expression; also watch for repeated evaluation of arguments.</p>
'''+code('#define MAXLINE 120\nchar buf[MAXLINE+1];\n#define plusone_bad(x) x+1\n#define plusone(x) ((x)+1)\n#define MULTIPLY_SAFE(a,b) ((a)*(b))')+note('C passes both scalars and pointers by value. Using addresses lets a function modify caller-owned objects; it does not add a separate call-by-reference parameter mechanism.'))
q('Character I/O echo',52,'What character is written if the input begins with 6?',r'''int ch=getchar();
if (ch != EOF) putchar(ch);''','6','The character code returned by getchar is written back by putchar.',tag='PDF example')
q('Recursive character reversal',52,'For input abc followed by a newline, what is printed by fun? Write \\n for the newline.',r'''void fun(void) {
    int c;
    if ((c=getchar())!='\n') fun();
    putchar(c);
}
/* main prints "Enter Text\n", then calls fun() */''',r'\ncba','The deepest call receives and prints the newline first. Returning calls print c, b, a. The original lacks an EOF base case, so input must include a newline.',tag='Similar to GATE CSE 2008')
q('plusone · missing replacement parentheses',52,'What is i?',r'''#define plusone(x) x+1
int i=3*plusone(2);''','7','Token substitution gives 3*2+1, so multiplication happens first.',tag='PDF macro example 1')
q('plusone · parenthesized replacement',52,'What is i?',r'''#define plusone(x) (x+1)
int i=3*plusone(2);''','9','The expansion is 3*(2+1). For arbitrary arguments, ((x)+1) is safer because it also parenthesizes the parameter.',tag='PDF macro example 2')
q('MULTIPLY without parentheses',52,'What is printed?',r'''#define MULTIPLY(a,b) a*b
printf("%d",MULTIPLY(2+3,3+5));''','16','The replacement is 2+3*3+5=16. ((a)*(b)) would evaluate this example as (2+3)*(3+5)=40.',tag='PDF Question')

matrix_expr=['t','*t','(*t)[1]','*t[5]','*(t+1)','t[5]','*(t[1]+3)','t[1][2]','**(t+1)']
matrix_headers=['int (*t)[10]','int t[10][20]','int *t[10]','int t[10]']
matrix_answers=[
 ['int (*)[10]: pointer to a ten-int row','int (*)[20] after conversion: pointer to row 0','int ** after conversion: pointer to pointer entry 0','int * after conversion: pointer to element 0'],
 ['int[10] lvalue; usually converts to int * for row 0','int[20] lvalue: row 0; usually converts to int *','int * lvalue: pointer value stored in entry 0','int lvalue: element 0'],
 ['int lvalue: row 0, element 1','int lvalue: row 0, column 1','int lvalue: element 1 of the target of t[0]','Invalid: *t is int, not a pointer or array'],
 ['int lvalue: row 5, element 0','int lvalue: row 5, column 0','int lvalue: element 0 of the target of t[5]','Invalid: t[5] is int, so unary * cannot apply'],
 ['int[10] lvalue: row 1; usually converts to int *','int[20] lvalue: row 1; usually converts to int *','int * lvalue: pointer entry 1','int lvalue: element 1'],
 ['int[10] lvalue: row 5; usually converts to int *','int[20] lvalue: row 5; usually converts to int *','int * lvalue: pointer entry 5','int lvalue: element 5'],
 ['int lvalue: row 1, element 3','int lvalue: row 1, column 3','int lvalue: element 3 of the target of t[1]','Invalid: t[1]+3 is int, so unary * cannot apply'],
 ['int lvalue: row 1, element 2','int lvalue: row 1, column 2','int lvalue: element 2 of the target of t[1]','Invalid: t[1] is int, so [2] cannot apply'],
 ['int lvalue: row 1, element 0','int lvalue: row 1, column 0','int lvalue: element 0 of the target of t[1]','Invalid: *(t+1) is int, so another * cannot apply']
]
matrix_table=table(['Expression']+['<code>'+E(h)+'</code>' for h in matrix_headers],[
 ['<code>'+E(expr)+'</code>']+['<details class="matrix-answer"><summary>Reveal type / meaning</summary><p>'+E(ans)+'</p></details>' for ans in row]
 for expr,row in zip(matrix_expr,matrix_answers)])
section('pointer-check','Pointer mastery · all 36 combinations','46, 53','''
<p>For each column, treat its declaration independently. Predict both the <strong>type</strong> and the <strong>object / value designated</strong>, then reveal the cell. An array lvalue is distinct from the pointer produced when it converts in most expressions.</p>
'''+note('Assume every pointer is initialized to enough live storage for the referenced index; <code>int (*t)[10]</code> by itself does not allocate any rows. Assume each <code>int *t[10]</code> entry used points to enough ints. “Invalid” means the expression violates type constraints.')+'''<div class="controls"><button type="button" id="matrix-reveal">Reveal all 36 answers</button><button type="button" id="matrix-hide">Hide all 36 answers</button></div>'''+matrix_table)
q('You think you know pointers? · complete 9×4 exercise',46,'Identify the type and meaning of each expression under each independent declaration. Use the 36 revealable cells above; the source solution is on PDF p. 53.', '\n'.join(matrix_headers)+'\n\nExpressions: '+', '.join(matrix_expr),'36 combinations in the table above','Five expressions in the plain int-array column are invalid: (*t)[1], *t[5], *(t[1]+3), t[1][2], **(t+1). All other cells depend on the live-storage assumptions explained above.',tag='PDF exercise + solution · pp. 46, 53')

# The PDF's complete lecture plan, retained as an explicit index of all original topics.
original_index=[
 ('Unsigned and Signed Integers',1,'integers'),('Integer Promotion',4,'promotions'),('Data Types and Type Conversions',5,'conversions'),('Conditional Programming',7,'control'),('Loops',8,'control'),('Operators',9,'operators'),('Variable Names',11,'declarations'),('Declarations',11,'declarations'),('Order of Evaluation',12,'sequencing'),('Functions',16,'functions'),('Memory Layout',18,'functions'),('Storage Classes',19,'storage'),('Recursion',25,'recursion'),('Pointers',28,'pointers'),('Arrays',30,'arrays'),('Little Endian and Big Endian',35,'endian'),('Passing 1D Array to Function',36,'arrays'),('Strings',36,'strings'),('Double Pointers',37,'double-pointers'),('2D Arrays',39,'multidimensional'),('How Arrays Are Stored in Memory',40,'multidimensional'),('Pointer to Array',41,'array-pointers'),('Array of Pointers',42,'array-pointers'),('Passing 2D Array to Function',43,'array-pointers'),('Complex Pointer Declarations',43,'complex-declarations'),('Translation to English',43,'complex-declarations'),('Some Questions on Pointers',44,'complex-declarations'),('Void Pointer',46,'void-allocation'),('You Think You Know Pointers?',46,'pointer-check'),('malloc and free',46,'void-allocation'),('Memory Leak',47,'memory-errors'),('Dangling Pointer',47,'memory-errors'),('Struct',48,'structures'),('Miscellaneous and Solutions',52,'io-macros')]

page_topics={
 1:['foundations','integers'],2:['integers'],3:['integers'],4:['integers','promotions'],5:['promotions','conversions'],6:['conversions'],7:['promotions','control'],8:['control'],9:['operators'],10:['operators','control'],11:['control','operators','declarations'],12:['sequencing'],13:['sequencing'],14:['sequencing','operators'],15:['sequencing','operators'],16:['operators','declarations'],17:['functions'],18:['functions','foundations'],19:['functions','storage'],20:['storage'],21:['storage'],22:['storage'],23:['storage'],24:['storage'],25:['storage','recursion'],26:['recursion'],27:['recursion'],28:['recursion','pointers'],29:['pointers'],30:['pointers','arrays'],31:['arrays'],32:['arrays'],33:['arrays','pointer-arithmetic'],34:['pointer-arithmetic'],35:['endian'],36:['endian','arrays','strings'],37:['strings','double-pointers'],38:['double-pointers'],39:['double-pointers','pointers','multidimensional'],40:['multidimensional'],41:['array-pointers'],42:['array-pointers','strings'],43:['multidimensional','array-pointers','complex-declarations'],44:['complex-declarations'],45:['complex-declarations','pointer-increment'],46:['pointer-increment','void-allocation','pointer-check'],47:['memory-errors'],48:['memory-errors','structures'],49:['structures'],50:['structures'],51:['structures'],52:['io-macros'],53:['foundations','io-macros','pointer-check']}
