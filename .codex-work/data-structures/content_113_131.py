from content import *

P(113,'Postfix evaluation',ul('Use an operand stack. Push each numeric operand. For a binary operator, pop right operand b, then left operand a, and push a op b.','Reject a missing operand, division by zero, unknown token, or more than one final stack entry.','One pass takes O(n) token operations and O(n) worst-case stack space; arithmetic costs are treated as constant here.','Prefix can likewise be evaluated in one right-to-left scan. The source’s claim that prefix inherently needs multiple scans is too broad.')+lab('postfix','Evaluate the source postfix expression step by step'))
X('Numeric postfix expression','Evaluate 2 3 4 1 7 ^ ^ * + 3 - 7 3 * 2 * 42 / + 7 +.','19','Equivalent infix: 2+3*4^(1^7)−3+7*3*2/42+7. ^ means power. Values reduce to 14−3+1+7=19.')
X('Two different stack capacities','For that expression, distinguish the stack used during infix conversion from the one used during postfix evaluation.','Maximum pending operators: 4. Maximum numeric operands during postfix evaluation: 5.','The operand peak occurs after pushing 2,3,4,1,7. The handwritten “4 stack units” annotation refers to the operator stack, not that five-value operand peak.')

P(114,'Postfix to infix and Tower of Hanoi',ul('Converting postfix to infix may require parentheses to preserve the expression tree. Prefix/postfix encode that tree without parentheses for known-arity operators.','Tower of Hanoi: move n disks from source L to destination R using auxiliary M; move one disk at a time and never place a larger disk on a smaller one.')+lab('hanoi','Play the source’s three-disk Tower of Hanoi'))
X('Postfix to infix','Convert a b + c d - *.','(a+b)*(c−d)','Without parentheses, a+b*c−d would encode a different tree.')
X('Hanoi with three disks','List moves from L to R using M.','L→R, L→M, R→M, L→R, M→L, M→R, L→R.','Seven moves: recursively move two disks to M, move the largest to R, then move the two from M to R.')
X('Hanoi with four disks','List the move sequence shown in the source.','L→M, L→R, M→R, L→M, R→L, R→M, L→M, L→R, M→R, M→L, R→L, M→R, L→M, L→R, M→R.','Fifteen moves; the central eighth move takes the largest disk from L to R.')
X('Hanoi with five disks','State the recursive decomposition.','TOH(4,L,R,M); MOVE(L,R); TOH(4,M,L,R).','The source notation is TOH(n,source,auxiliary,destination). Total moves: 31.')

P(115,'Tower of Hanoi algorithm and call tree',note('With base case n=0, each positive call makes two smaller calls and one move: T(n)=2T(n−1)+Θ(1)=Θ(2ⁿ). Maximum active call depth is n+1 including the n=0 base invocation.')+code('''void toh(int n,char source,char auxiliary,char destination) {
    if(n==0) return;
    toh(n-1,source,destination,auxiliary);
    printf("%c -> %c\n",source,destination);
    toh(n-1,auxiliary,source,destination);
}'''))
X('The source TOH(3,c,a,b) call tree','How many moves, function invocations and levels occur when n=0 calls are included?','7 moves; 15 calls; 4 levels.','The recursion tree has 2ⁿ nonprinting base leaves and 2ⁿ−1 internal/move nodes.')

P(116,'Tower of Hanoi: all six call-count questions',note('Number calls in entry/preorder order, beginning with the initial call C₁, and include n=0 base calls. These conventions are essential for the source’s answers.'))
X('Hanoi Q1: when is the first move?','After how many function calls does the first move occur?','n+1 calls for n≥1.','Follow the left recursive chain down to the first n=0 call; for n=3 the first move is after C₄.')
X('Hanoi Q2: move after the last call?','Does any move occur after the final function invocation?','No.','The final invocation is the trailing n=0 call after the last move; it returns and all remaining frames return without further moves.')
X('Hanoi Q3: call after the last move?','Does a function call occur after the final move?','Yes: the final n=0 call.','For n=3, move M₇ is followed by C₁₅.')
X('Hanoi Q4: a→b in TOH(3,c,a,b)','After which call does the source’s a→b move occur?','After C₁₂, at move M₆.','Follow the call entry order. The moves are c→b,c→a,b→a,c→b,a→c,a→b,c→b.')
X('Hanoi Q5: total function calls','Find C(n), including n=0 calls.','C(n)=2^(n+1)−1.','C(0)=1; C(n)=2C(n−1)+1. Values for n=0…3: 1,3,7,15.')
X('Hanoi Q6: number of moves','Find M(n).','M(n)=2^n−1.','M(0)=0; M(n)=2M(n−1)+1. Values for n=0…3: 0,1,3,7.')

P(117,'Fibonacci recursion and call ordering',ul('F(0)=0,F(1)=1,F(n)=F(n−1)+F(n−2). The direct recursion repeats subproblems; time is exponential and maximum call depth O(n).','For the source’s numbered call trace, evaluate F(n−1) before F(n−2). C’s + operator does not itself guarantee that order; explicit statements can impose it.','Dynamic programming can calculate Fibonacci values in O(n) time; the print-producing recurrences earlier in the notes have a separate output-size constraint.')+lab('fib','Compare Fibonacci calls, additions and memoization'))
X('The F(6) recursion tree','Find the value, call count, and addition count.','F(6)=8; 25 function calls; 12 additions.','Count the initial and base calls; only nonbase invocations perform an addition.',src='''int fib(int n) {
    if(n<=1) return n;
    int left=fib(n-1);
    int right=fib(n-2);
    return left+right;
}''')
X('Fibonacci Q1: first addition','Under left-first evaluation, after how many calls does the first addition occur?','n+1 calls for n≥2.','For F(6), calls C₆=F(1) and C₇=F(0) finish before the first F(2) addition.')
X('Fibonacci Q2: additions after the final call','Do additions occur after the last invocation? How many in F(6)?','Yes: 3 additions after the last call in F(6).','The final rightmost path returns through F(2),F(4),F(6). Under this left-first convention, the general number is floor(n/2).')
X('Fibonacci Q3: work after the final addition','Are further recursive calls needed after the last addition?','No.','The last addition computes the initial invocation’s result. This resolves the source’s wording about the last call/addition.')

P(118,'Fibonacci: numbered calls and recurrence counts',note('Let F be the Fibonacci sequence. For the naive left-first recursion, call count C(n)=2F(n+1)−1 and addition count A(n)=F(n+1)−1. These count executed invocations/operations, not distinct subproblems.'))
X('Fibonacci Q4: tenth call in F(6)','What function invocation is C₁₀?','F(1).','Entry sequence begins F6,F5,F4,F3,F2,F1,F0,F1,F2,F1.')
X('Fibonacci Q5: total calls','Give bases and recurrence for call count.','C(0)=C(1)=1; C(n)=C(n−1)+C(n−2)+1.','Initial values: 1,1,3,5,9,15,25 for n=0…6.')
X('Fibonacci Q6: total additions','Give bases and recurrence for addition count.','A(0)=A(1)=0; A(n)=A(n−1)+A(n−2)+1.','Values n=0…6: 0,0,1,2,4,7,12.')

P(119,'Queue ADT and linear-array implementation',ul('A queue is FIFO: first in, first out (also LILO). Enqueue inserts at rear; dequeue removes at front.','In the source convention front F and rear R are −1 for empty; a nonempty queue occupies Q[F…R].','On the first insertion set F=R=0. On the last removal set F=R=−1.','Array-based enqueue/dequeue can each be O(1), but a nonwrapping implementation may fail to reuse freed prefix slots.'))
X('Linear queue: first insertion and final removal','Give the boundary cases for enqueue and dequeue.','First insertion initializes F=R=0. Removing the only element resets F=R=−1.','Check empty before accessing Q[F], and check R==N−1 before a further nonwrapping insertion.')

P(120,'Linear queue code and circular motivation',note('Incrementing rear only toward N−1 causes false overflow: prefix cells may be free after dequeues, yet rear cannot move farther. Circular indexing reuses those cells.')+lab('queue','Wrap a circular queue and inspect front/rear'))
X('Linear enqueue and dequeue','Write the source’s nonwrapping array operations with explicit success status.','O(1) operations; capacity is not efficiently reused until reset.','The source’s one-element case and full test are retained.',src='''int Q[N],F=-1,R=-1;
int enqueue(int x) {
    if(R==N-1) return 0;
    if(F==-1) F=0;
    Q[++R]=x; return 1;
}
int dequeue(int *out) {
    if(F==-1) return 0;
    *out=Q[F];
    if(F==R) F=R=-1;
    else F++;
    return 1;
}''')
X('Six-slot wrap-around example','N=6,F=3,R=5 contains d,e,f. Enqueue g,h,i into a circular queue. Give the rear positions.','R becomes 0,1,2; F remains 3. The queue is now full.','The next insertion j would make (R+1) mod 6=3=F and must report overflow.')

P(121,'Circular queue implementation',ul('Full in the source’s F/R convention: F!=-1 and (R+1)%N==F. Empty: F==-1.','A first insertion initializes F=R=0; later rear steps wrap modulo N.','After dequeue, reset both indices when the last item was removed; otherwise advance F modulo N.','Because empty uses −1, this representation can use all N slots; a different one-unused-slot convention has capacity N−1.'))
X('Circular enqueue and dequeue','Give the complete O(1) operations.','Both wrap by modulo, with empty/full guards.','Assume N>0 and Q,F,R declared as on the previous page.',src='''int c_enqueue(int x) {
    if(F!=-1 && (R+1)%N==F) return 0;
    if(F==-1) F=R=0;
    else R=(R+1)%N;
    Q[R]=x; return 1;
}
int c_dequeue(int *out) {
    if(F==-1) return 0;
    *out=Q[F];
    if(F==R) F=R=-1;
    else F=(F+1)%N;
    return 1;
}''')

P(122,'Input-restricted and output-restricted deques',table(['Variant','Allowed insertion','Allowed deletion'],[['Input-restricted deque','Rear only','Front or rear'],['Output-restricted deque','Front or rear','Front only']])+ul('With modular indexing, advance by (i+1)%N; decrement by (i+N−1)%N, not a potentially negative C remainder.','Input restriction affects insertion endpoints; output restriction affects deletion endpoints. Neither variant guarantees FIFO for every allowed sequence.'))
X('Input-restricted example','Start a,b,c,d with F=0,R=3. Remove front, then rear.','Remove a: F=1,R=3. Remove d: F=1,R=2.','New items still may be inserted only at rear.')
X('Output-restricted example','Start a,b,c,d with F=0,R=3. Remove a, append e, then insert f at the front.','After removing a: F=1,R=3. After e: F=1,R=4. After f: F=0,R=4.','Deletion is allowed only at front, but insertions can occur at either end.')

P(123,'Double-ended and priority queues',ul('A deque supports enqueue-front, enqueue-rear, dequeue-front and dequeue-rear. Its unrestricted use is not necessarily FIFO.','An ascending/min-priority queue removes the smallest key; a descending/max-priority queue removes the largest.','Equal-priority tie order needs a specified policy if stability is required.'))
X('Priority order of the source keys','Insert 25,75,15,5,90,40, then repeatedly remove. Give ascending and descending orders.','Ascending: 5,15,25,40,75,90.\nDescending: 90,75,40,25,15,5.','Insertion order does not determine removal order in a priority queue.')

P(124,'Implement an ascending priority queue',table(['Representation','Insert','Remove minimum'],[['Unsorted array','O(1) append, capacity permitting','O(n) scan, O(1) replacement'],['Sorted array','O(n) worst-case shifts','O(1) at an accessible endpoint'],['Binary min-heap','O(log n) worst case','O(log n) worst case']])+note('The source’s “overall” labels summarize the slow operation, not the total cost of an arbitrary workload. Heap minimum lookup without removal is O(1).')+lab('heap','Insert the source priority keys into a min-heap'))
X('Unsorted-array minimum removal','Keys: 55,75,15,10,95,180,26. Remove the minimum by replacing it with the last key.','Remove 10; remaining array can be [55,75,15,26,95,180].','Scan to index 3, save 10, overwrite that position with 26, then decrease the size.')
X('Sorted-array and heap tradeoffs','How do the other two source implementations change costs?','Sorted array pays O(n) for insertion and O(1) removal at its minimum endpoint; a min-heap balances them at O(log n).','For 55,75,15,10, repeated heap insertion bubbles the minimum 10 to the root.')

P(125,'Parameter passing: values and addresses',note('C passes arguments by value. Passing pointer values lets a function modify caller objects through dereferencing; the source calls this “call by reference”, but C has no distinct reference-parameter mechanism.'))
X('Swap ordinary value parameters','a=10,b=20; swap(a,b) exchanges only c,d copies. What prints before and after?','10,20 before; 10,20 after.','The original variables are unaffected.',src='''void swap_value(int c,int d) { int t=c; c=d; d=t; }''')
X('Swap through pointer parameters','Use swap(&a,&b) for a=10,b=20. What prints?','10,20 before; 20,10 after.','The pointer parameters are copied, but their pointees are the caller’s variables.',src='''void swap_address(int *c,int *d) {
    int t=*c; *c=*d; *d=t;
}''')

P(126,'Aliased parameters and temporary expressions',note('When multiple pointer parameters designate one object, later statements observe changes made through any alias. Ordinary arithmetic expressions do not have addressable C objects unless explicit temporaries are created.'))
X('Aliased c and a parameters','Initially caller a=10,b=20. Call fun(&b,&a,&b). Find caller a,b.','200,−1990','*c += *b−*a changes caller b from 20 to 10. Then caller a *=10+10 becomes 200. Finally caller b -=200×10 becomes −1990.',src='''void fun(int *c,int *b,int *a) {
    *c += *b-*a;
    *b *= *a+*c;
    *a -= *b * *c;
}''')
X('Taking addresses of a*b and a−b','The source uses a=10,b=5 with a conceptual reference call on (a,a*b,a−b), obtaining 55,5. Is fun(&a,&(a*b),&(a-b)) valid C?','No: &(a*b) and &(a-b) violate address-of constraints. With explicit temporaries, the intended final caller values are 55,5.','Create tb=a*b and tc=a−b first; pass &a,&tb,&tc to a pointer-based function. Changes to the temporary arguments do not change caller b.',src='''void f(int *a,int *b,int *c) {
    *a += *b-*c;
    *b -= *a+*b;
    *c += *a+*b;
}
/* main */ int a=10,b=5,tb=a*b,tc=a-b;
f(&a,&tb,&tc);''')

P(127,'Three-function parameter trace',note('Trace actual objects through renamed parameters at every call. A pointer-based version makes the source’s reference model concrete; the original ordinary-int version leaves caller a,b unchanged.'))
X('f1, f2 and f3 by value versus addresses','Initially a=5,b=7. Compare value parameters with the pointer version below.','Value version: 5,7 before and after.\nPointer version: 5,7 before; 22,−37 after.','f1 changes a to 22. f2 changes b to 7−(22−5)=−10. f3 then leaves a at 22+(−10)+10=22 and changes b to −10−(22+5)=−37. The source’s boxed −39 is an arithmetic mistake.',src='''void f3(int *g,int *h) { *g+=*h+10; *h-=*g+5; }
void f2(int *e,int *f) { *e-=*f-5; f3(f,e); }
void f1(int *c,int *d) { *c+=*d+10; f2(d,c); }
/* main */ int a=5,b=7; f1(&a,&b);''')

P(128,'Counting labelled and unlabelled binary trees',ul('Ordered unlabelled shapes: Cₙ=binom(2n,n)/(n+1).','For n distinct labels without a BST restriction, multiply by n!: Cₙn!=(2n)!/(n+1)!.','For a fixed sorted key set, exactly one labelling per ordered shape is a BST, so the count is Cₙ.','The source motivates the count by child slots. Simply selecting n−1 slots without connectivity constraints is not by itself a complete proof; the Catalan recurrence already establishes the count.'))
X('Compare the three counts for n=3','Find ordered unlabelled shapes, labelled binary trees, and BSTs on three fixed distinct keys.','5 shapes; 30 labelled binary trees; 5 BSTs.','C₃=5, and 3!=6 possible label assignments per shape.')

P(129,'C operator precedence',table(['High → low','Operators','Associativity'],[
 ['1 Postfix','x++ x-- () [] . ->','Left'],['2 Unary/cast','++x --x + - ! ~ (type) * &amp; sizeof','Right'],['3 Multiplicative','* / %','Left'],['4 Additive','+ -','Left'],['5 Shifts','&lt;&lt; &gt;&gt;','Left'],['6 Relational','&lt; &lt;= &gt; &gt;=','Left'],['7 Equality','== !=','Left'],['8 Bitwise AND','&amp;','Left'],['9 XOR','^','Left'],['10 OR','|','Left'],['11 Logical AND','&amp;&amp;','Left'],['12 Logical OR','||','Left'],['13 Conditional','?:','Right'],['14 Assignment','= += -= *= /= %= &lt;&lt;= &gt;&gt;= &amp;= ^= |=','Right'],['15 Comma',',','Left']])+correction('Prefix ++/-- belong to the unary level, unlike postfix ++/--. Precedence and associativity determine grouping, not arbitrary operand evaluation order. In C ^ is XOR; the earlier mathematical examples used ^ as exponentiation by explicit convention.'))

P(130,'Pointers to functions in C',ul('<code>int foo(int);</code> declares a function taking int and returning int.','<code>int *foo(int);</code> declares a function returning int *, not a function pointer.','<code>int (*foo)(int);</code> declares a pointer to a function taking int and returning int. Parentheses around *foo are essential.','A function designator can convert to a function pointer, so both &amp;fun and fun can initialize a compatible pointer. Call via (*fun_ptr)(10) or fun_ptr(10).','Do not pass a function pointer to free. Object-pointer interchange rules do not generally apply to function pointers.'))
X('Call through an explicit function pointer','What prints in the source example?', 'Value of a is 10 followed by a newline.','Use a valid identifier fun_ptr; the handwritten fun-ptr spelling would be subtraction in C.',src='''void fun(int a) { printf("Value of a is %d\n",a); }
int main(void) {
    void (*fun_ptr)(int)=&fun;
    (*fun_ptr)(10);
}''')

P(131,'Function-pointer shorthand and 2D parameters',note('The first array dimension in a function parameter need not be specified; the inner dimension(s) establish the row stride. A true 2D array adjusts to a pointer to its row type, not to int **.'))
X('Call without explicit & and *','Show the equivalent shorthand to the previous example.','The same output: Value of a is 10.','Both declarations have compatible function-pointer type.',src='''void fun(int a) { printf("Value of a is %d\n",a); }
int main(void) {
    void (*fun_ptr)(int)=fun;
    fun_ptr(10);
}''')
X('Pass a 2D array to a function','Give equivalent parameter declarations for an int array with four columns.','void f(int a[][4]);\nvoid f(int a[10][4]);\nvoid f(int (*a)[4]);','The outer bound is not part of the adjusted pointer type. For variable-size rows, supported C VLA syntax can pass the column count explicitly; every subsequent dimension must be known for the stride.')
