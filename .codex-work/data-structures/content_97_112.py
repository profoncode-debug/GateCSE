from content import *

P(97,'Implement a queue using two stacks',ul('Enqueue pushes onto input stack S₁.','Dequeue pops output stack S₂; if S₂ is empty, transfer every item from S₁ to S₂ first. If both are empty, report underflow.','Enqueue is O(1); dequeue is O(1) when output is available and O(n) on a transfer. Each element transfers only once, giving O(1) amortized cost per operation.')+lab('two-stacks','Follow FIFO order through two LIFO stacks'))
X('Two-stack queue operations','Write the enqueue/dequeue outline and explain why the order is FIFO.','Transfer reverses the input stack, placing the oldest item on top of S₂.','Never transfer new input onto a nonempty output stack: that would put newer items ahead of older ones.',src='''enqueue(x): S1.push(x)
dequeue():
    if S2.empty():
        while not S1.empty(): S2.push(S1.pop())
    if S2.empty(): report underflow
    return S2.pop()''')

P(98,'Queue with reverse, and stack using queues',ul('If a stack additionally supports reverse, keep the queue’s oldest item at the stack top.','Enqueue can reverse, push the new item, reverse again; dequeue simply pops. The enqueue cost includes the actual reverse cost.','A stack can be implemented with a queue by enqueuing the newest item and rotating older items behind it, making pop a dequeue.'))
X('Queue using one stack with reverse','Give the source’s enqueue and dequeue operations.','enqueue(x): reverse(); push(x); reverse(). dequeue(): pop().','If reverse is O(n), enqueue is O(n), not O(1); if reverse is a primitive with different cost, include that assumption.')
X('Implement a stack using queues','How do queue operations produce LIFO?','On push x: enqueue x, then rotate all previously stored items from front to rear. On pop: dequeue the front.','This gives O(n) push and O(1) pop. The opposite tradeoff is also possible with a second queue.')

P(99,'Stacks and queues using linked lists',ul('Linked stack: top points to the first node. Push inserts at head; pop removes head. Both O(1), subject to allocation success.','Linked queue: retain front and rear. Enqueue appends at rear; dequeue removes front, both O(1).','When the last node is dequeued, set both front and rear to NULL. Save data and successor before freeing a node.'))
X('Linked-stack push and pop','Implement stack operations through a pointer to the top pointer.','O(1) push and pop; an output argument separates data from failure.','Only free dynamically allocated nodes.',src='''int linked_push(Node **top,int x) {
    Node *p=malloc(sizeof *p);
    if(!p) return 0;
    p->data=x; p->next=*top; *top=p; return 1;
}
int linked_pop(Node **top,int *out) {
    if(!*top) return 0;
    Node *p=*top; *out=p->data; *top=p->next;
    free(p); return 1;
}''')
X('Linked-queue enqueue','Implement insertion while retaining front and rear.','Initialize a singleton with front=rear=p; otherwise link rear->next=p and advance rear.','An empty queue must not dereference its former rear.',src='''int linked_enqueue(Node **front,Node **rear,int x) {
    Node *p=malloc(sizeof *p);
    if(!p) return 0;
    p->data=x; p->next=NULL;
    if(*rear) (*rear)->next=p;
    else *front=p;
    *rear=p; return 1;
}''')

P(100,'Linked-queue dequeue and stack lifetime',note('An element’s residence time is the interval after its insertion finishes and before its removal begins, under the source’s regular schedule. If n items are pushed, then popped, operation time is x and each gap is y, the mean is <strong>n(x+y)−x</strong>. This is a schedule-specific formula.')+lab('lifetime','Compare source stack and queue residence times'))
X('Linked-queue dequeue','Complete the implementation continued from the previous page.','Remove the front; clear rear when the queue becomes empty.','Do not read the old node after free.',src='''int linked_dequeue(Node **front,Node **rear,int *out) {
    if(!*front) return 0;
    Node *p=*front; *out=p->data;
    *front=p->next;
    if(!*front) *rear=NULL;
    free(p); return 1;
}''')
X('Three-item stack residence times','n=3; push/pop time x=5 minutes; gap y=3 minutes. Push a,b,c and pop c,b,a.','c=3, b=19, a=35 minutes; average=19 minutes.','Each deeper item waits an additional 2(x+y)=16 minutes.')
X('Five-item stack residence times','n=5, x=7, y=9. Find lifetimes from e (top) back to a.','9,41,73,105,137 minutes; average=73 minutes.','The step is 2(7+9)=32; the mean is 5(16)−7=73.')

P(101,'Queue residence time and fixed-partition stacks',ul('Under the same source schedule, n FIFO items all have the same residence time n(x+y)−x. This is not true for arbitrary queue workloads.','For m fixed equal stack partitions in an n-cell array (n divisible by m), each gets B=n/m cells.','For zero-based stack i, initial top Tᵢ=iB−1; its full top is (i+1)B−1.'))
X('Queue residence times','n=3,x=5,y=3; enqueue a,b,c then dequeue a,b,c under the source schedule.','a=b=c=19 minutes.','Earlier items enter earlier but also leave earlier; the regular spacing makes the residence intervals equal.')
X('Three stacks in nine slots','n=9,m=3. Give initial and maximum tops.','Initial tops: −1,2,5. Full tops: 2,5,8.','Partitions are [0…2], [3…5], [6…8].')

P(102,'Push and pop for fixed stack partitions',note('Check the stack index, and use its own lower/upper partition boundary. Equality tests use ==; assignment in the source’s handwritten condition is a transcription issue.'))
X('Partitioned-array operations','Give push(x,i) and pop(i) for B=n/m.','Overflow when top[i]==(i+1)B−1; underflow when top[i]==iB−1.','Push increments the top before storing; pop reads before decrementing.',src='''push(x,i):
    if top[i] == (i+1)*B-1: report overflow
    else: S[++top[i]]=x
pop(i):
    if top[i] == i*B-1: report underflow
    else: return S[top[i]--]''')

P(103,'Two stacks sharing an array efficiently',ul('Fixed partitions waste capacity when one stack is full while others are empty.','For two stacks, grow the left stack from index 0 upward and the right stack from index N−1 downward.','Initial tops: TL=−1,TR=N. Either push overflows when TR−TL==1.','Left stack empty: TL==−1. Right stack empty: TR==N. Each push/pop is O(1).'))
X('Shared-capacity push/pop rules','State the four operations for the opposing-growth scheme.','Left push S[++TL]=x; left pop S[TL--]. Right push S[--TR]=x; right pop S[TR++].','Check the common full condition before pushing and each stack’s empty condition before popping. Capacity is shared dynamically.')

P(104,'Stack applications and tail recursion',ul('The source lists recursion (tail, nontail, nested, indirect), infix/prefix/postfix conversion, postfix evaluation, Tower of Hanoi, and Fibonacci.','A tail-recursive call has no remaining work in that function after it returns; it is often easy to rewrite as a loop.','C does not require tail-call optimization. Without it, a tail-recursive traversal may still consume O(n) stack.'))
X('Recursively print an array','Print a[i…j] in order.','Print a[i], then recursively print the remaining suffix.','Guard i>j too, so an empty interval terminates.',src='''void print_array(int a[],int i,int j) {
    if(i>j) return;
    printf("%d ",a[i]);
    print_array(a,i+1,j);
}''')

P(105,'Nontail recursion: output around two calls',ul('A recursive call is nontail if work remains afterward. Multiple recursive calls often form a call tree.','The source’s print-producing recurrence cannot generally be made linear merely by memoizing: outputting an exponentially long sequence still takes exponential time.','Call-stack space follows maximum depth, not the total number of calls.'))
X('First recursion-output example','Find the output of A(5).','3 2 5 2 4 3 2','Evaluate A(n−2), print n, then A(n−1). The numeric-work recurrence is Fibonacci-like; stack depth is O(n).',src='''void A(int n) {
    if(n<=1) return;
    A(n-2); printf("%d ",n); A(n-1);
}''')

P(106,'Nontail recursion: another output tree',ul('An explicit stack can simulate pending recursive work, often by storing a state/program-counter field with each argument.','Nontail recursion also uses stack space; the source’s “does not waste stack space” is not a complexity distinction.','When a routine prints before, between and after calls, preserve the exact event order while tracing.'))
X('Second recursion-output example','Find the printed sequence for A(5).','5 4 3 2 0 1 1 2 2 3 3 2 0 1 4','The base n<=1 returns without printing. In each nonbase frame, print n, recurse n−1, print n−2, recurse n−3, print n−1.',src='''void A(int n) {
    if(n<=1) return;
    printf("%d ",n); A(n-1);
    printf("%d ",n-2); A(n-3);
    printf("%d ",n-1);
}''')

P(107,'Indirect recursion',note('Indirect/mutual recursion is a call cycle involving multiple functions. Track both the function name and argument in each frame. Declare functions before their mutually recursive use.'))
X('Mutually recursive A and B','Find the output of A(5).','3 2 2 5 4 3 2 1 3 2','B prints before and after its first call to A; A prints between its two calls to B. Memoizing printed side effects is not equivalent to emitting the original full trace.',src='''void B(int n);
void A(int n) {
    if(n<=1) return;
    B(n-2); printf("%d ",n); B(n-1);
}
void B(int n) {
    if(n<=1) return;
    printf("%d ",n); A(n-1);
    printf("%d ",n-1); A(n-2);
}''')

P(108,'Nested recursion: Ackermann-style recurrence',note('A nested recursive call supplies an argument to another call. Here A(m,n)=n+1 if m=0; A(m−1,1) if n=0; otherwise A(m−1,A(m,n−1)).'))
X('Find A(1,5)','Expand the nested recurrence.','7','A(1,0)=A(0,1)=2, and each increase of n adds one. Thus A(1,n)=n+2.')
X('Find A(2,5)','Use the same recurrence.','13','A(2,0)=A(1,1)=3. Each increase of n applies A(1,x)=x+2, yielding 3,5,7,9,11,13.')

P(109,'Infix, prefix and postfix notation',ul('Infix places an operator between operands; prefix places it first; postfix places it last.','For the same expression tree, the left-to-right operand order remains unchanged, while operator positions differ.','Infix-to-postfix uses an operator stack in O(n) time: output operands, manage operators by precedence/associativity, and use parentheses as scope boundaries.')+lab('expression','Convert and trace the source expressions'))
X('a+b*c','Give postfix and prefix.','Postfix: a b c * +\nPrefix: + a * b c','Multiplication binds before addition.')
X('a+b*c−d/e+f*g','Give postfix and prefix.','Postfix: a b c * + d e / - f g * +\nPrefix: + - + a * b c / d e * f g','The additive operations group left to right; the multiplicative pairs form subexpressions first.')

P(110,'Exponentiation and stack-conversion rules',ul('In these mathematical expressions, ^/↑ denotes exponentiation and associates right to left. It is not C’s bitwise XOR meaning of ^.','When a new operator arrives, pop higher-precedence operators; also pop equal-precedence ones for a left-associative incoming operator. A right-associative operator does not pop an equal-precedence operator.','Push opening parentheses; on a closing parenthesis pop to the matching opening one, then discard that opening parenthesis.'))
X('a+b*c/d−e^f+g^h','Give postfix and prefix with right-associative exponentiation.','Postfix: a b c * d / + e f ^ - g h ^ +\nPrefix: + - + a / * b c d ^ e f ^ g h','* and / associate left to right. Exponentiation binds more tightly.')
X('d^((a−c)*(b+f))^(e/g)','Give postfix and prefix, with right-associative ^.','Postfix: d a c - b f + * e g / ^ ^\nPrefix: ^ d ^ * - a c + b f / e g','It groups as d ^ ( ((a−c)*(b+f)) ^ (e/g) ), not (d^...)^(e/g).')

P(111,'Operator-stack capacity traces',note('Maximum stack occupancy depends on the actual conversion algorithm and whether parentheses count as stack entries. The source counts both operators and opening parentheses.'))
X('Maximum occupancy without parentheses','Convert a+b*c/d−e^f+g^h. What is the maximum operator-stack size?','2','Examples of simultaneous entries are +,* and later −,^ or +,^; operators are popped as precedence requires.')
X('Maximum occupancy with parentheses','Convert d^((a−c)*(b+f))^(e/g), counting opening parentheses.','5','Immediately after reading the + in (b+f), the stack is [^, (, *, (, +] from bottom to top: five entries. The interactive conversion shows the complete token-by-token stack.')

P(112,'Prefix to postfix: three worked examples',note('For binary operators, scan prefix right to left using an expression stack: an operand pushes itself; an operator pops its left expression, then right expression, and pushes left+right+operator. Alternatively recursively parse two operands/subexpressions per operator.'))
X('Prefix example 1','Convert * + c d - a b to postfix and infix.','Postfix: c d + a b - *\nInfix: (c+d)*(a−b)','The two root operands are +cd and −ab.')
X('Prefix example 2','Convert * + - / ^ a b c d + - * e f g + h i j.','a b ^ c / d - e f * g - h i + + + j *','The left root operand is a sum of two compound expressions, and the final right operand is j.')
X('Prefix example 3','Convert * + a - / b + c ^ ^ e f - * / + g h i j k l * m n.','a b c e f ^ g h + i / j * k - ^ + / l - + m n * *','Parse the nested exponent and the gh-addition subexpression before combining the outer divisions, subtraction, addition and multiplication. ^ means exponentiation in this exercise.')
