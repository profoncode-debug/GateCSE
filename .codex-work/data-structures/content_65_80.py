from content import *

P(65,'Find the first common node of two lists',ul('Intersection means the same node object/address, not merely equal data. Once two acyclic singly linked lists share a node, they share the remaining suffix.','Marking the first list and scanning the second uses O(m+n) time plus marks or a visited set.','Count both lengths, advance the longer list by their difference, then advance together until the addresses agree: O(m+n) time, O(1) extra space.'))
X('The two source lists intersect at i','First: a→b→c→d→e→f→g→h→i→j→k→l. Second: m→n→o→p→i→j→k→l. Find the first common node.','i, model address 9000.','Lengths are 12 and 8. Advance the first head four links, then compare e/m,f/n,g/o,h/p,i/i.',src='''Node *intersection(Node *a,Node *b) {
    size_t m=0,n=0;
    for(Node *p=a;p;p=p->next) m++;
    for(Node *p=b;p;p=p->next) n++;
    while(m>n) { a=a->next; m--; }
    while(n>m) { b=b->next; n--; }
    while(a!=b) { a=a->next; b=b->next; }
    return a; /* NULL if disjoint */
}''')

P(66,'Polynomial addition and multiplication with lists',ul('Store each nonzero term as coefficient, exponent, next; keep exponents descending.','Addition merges terms: equal powers combine coefficients; otherwise take the larger power. O(m+n) time for m and n terms.','Multiplication generates mn raw products: multiply coefficients, add exponents, then combine equal powers. The combination method can add further work.')+lab('polynomial','Combine equal powers in the source polynomials'))
X('Add the two source polynomials','P₁=5x³+4x²+8x+9; P₂=20x⁵+30x³+7.','20x⁵+35x³+4x²+8x+16','Merge powers (3,2,1,0) and (5,3,0); combine powers 3 and 0.')
X('Polynomial-multiplication work','How many raw term products arise from m and n linked terms? What if m=n?','mn products; n² for two n-term inputs.','The source’s O(mn) count describes product generation; combining equal powers also needs accounting.')

P(67,'Circular singly linked lists',ul('The last node’s next points to the head instead of NULL. Traversal must stop on returning to the starting node.','Circularity permits cycling forward from any node, not direct backward traversal. Finding a predecessor can still cost O(n).','In a nonempty ring the tail satisfies tail->next==head.'))
X('Find the circular-list tail','Write the source’s last-node search, guarding an empty input.','O(n) time with head only.','Assume a well-formed ring returning to head.',src='''Node *circular_tail(Node *head) {
    if(!head) return NULL;
    Node *p=head;
    while(p->next!=head) p=p->next;
    return p;
}''')

P(68,'Circular singly linked insertion and deletion',note('A singleton’s next points to itself. Handle it separately before freeing the head. Maintaining a tail pointer changes append and first-node deletion from O(n) to O(1).'))
X('Append x to a circular singly linked list','Add a new node immediately before the head.','O(n) with head only; the empty case makes a singleton ring.','Initialize the node and retain the original head.',src='''Node *circular_append(Node *head,int x) {
    Node *p=malloc(sizeof *p);
    if(!p) return head;
    p->data=x;
    if(!head) { p->next=p; return p; }
    Node *tail=circular_tail(head);
    p->next=head; tail->next=p;
    return head;
}''')
X('Delete the first circular singly linked node','Reconnect the tail to the second node and deallocate the old head.','O(n) with head only.','Save the new head before freeing; never read the freed node.',src='''Node *circular_delete_first(Node *head) {
    if(!head) return NULL;
    if(head->next==head) { free(head); return NULL; }
    Node *tail=circular_tail(head),*next=head->next;
    tail->next=next; free(head);
    return next;
}''')

P(69,'Doubly linked lists and insertion',ul('Each node has previous, data, next. For a noncircular list, head->prev and tail->next are NULL.','Backward traversal is available through prev; pointer updates must preserve both directions.','The source’s raw size sum 8+2+8=18 bytes ignores possible padding; actual sizeof is implementation-dependent.')+code('''typedef struct DNode {
    struct DNode *prev;
    int data;
    struct DNode *next;
} DNode;'''))
X('Insert x before an existing doubly linked node y','Let p be a newly allocated initialized node and y an already located node. Give the updates.','Set p’s two links, update y’s former predecessor or the head, then set y->prev=p.','Search is O(n); these link updates are O(1).',src='''p->next=y;
p->prev=y->prev;
if(y->prev) y->prev->next=p;
else head=p;
y->prev=p;''')

P(70,'Doubly linked deletion and circular doubly linked lists',ul('Deletion of a known doubly linked node is O(1); searching by value is still O(n).','In a circular doubly linked ring, head->prev is the tail and tail->next is head.','A singleton’s prev and next both point to itself; append can use the tail in O(1).'))
X('Delete the doubly linked node containing x','After locating s, safely unlink it at the head, middle, or tail.','Repair both neighbors, then free s.','The source’s unconditional neighbor accesses need guards for a noncircular list’s endpoints.',src='''if(s->prev) s->prev->next=s->next;
else head=s->next;
if(s->next) s->next->prev=s->prev;
free(s);''')
X('Append to a circular doubly linked list','Give constant-time links for new node p.','p->next=head; p->prev=head->prev; head->prev->next=p; head->prev=p.','For an empty list set p->next=p->prev=p and head=p. Preserve the former tail before replacing head->prev.')

P(71,'Circular deletion and concatenation',ul('Deleting the first circular doubly linked node needs only a constant number of link updates.','Backward links aid navigation between live neighbors, not recovery of freed or unreachable allocations.','Concatenation cost depends on which endpoints are stored.')+table(['Heads supplied, no separate tails','Concatenation cost'],[['Singly linked','O(m): find first tail'],['Circular singly linked','O(m+n): find both tails'],['Doubly linked, not circular','O(m): find first tail'],['Circular doubly linked','O(1): tails available through prev']]))
X('Delete the first circular doubly linked node','Give the multi-node updates plus empty and singleton cases.','Save next=head->next and tail=head->prev; tail->next=next; next->prev=tail; free(old head); return next.','For NULL return NULL; for a singleton free it and return NULL. Retrieve links before deallocation.')
X('Concatenate two circular doubly linked lists','Join the two rings without traversal.','ta=a->prev; tb=b->prev; ta->next=b; b->prev=ta; tb->next=a; a->prev=tb.','O(1). If an input is empty return the other. Inputs must not already overlap.')

P(72,'Union, intersection and membership of list values',ul('Sort two unsorted lists, then merge-scan for value union/intersection. Cost O(m log m+n log n), plus O(m+n) merging.','For equal lengths this is O(n log n). Membership in an unsorted list is O(n) worst case.','Value intersection differs from the shared-node-address intersection on p. 65.'))
X('Set-operation outline','How do merge scanning and duplicate handling produce union or intersection?','Union emits the smaller value or one copy of equal values; intersection emits only equal values.','Advance whichever input supplied the output. State whether duplicates are discarded (set) or counted (multiset).')

bt_definition='''typedef struct BTNode {
    struct BTNode *left;
    int data;
    struct BTNode *right;
} BTNode;'''
full7=tree('A',tree('B',tree('D'),tree('E')),tree('C',tree('F'),tree('G')))
counttree=tree('A',tree('B',tree('D'),tree('E',tree('H'),tree('I'))),tree('C',tree('F'),tree('G',tree('J'))))
P(73,'Binary trees and counting leaves',code(bt_definition)+note('A leaf has no children. NULL contributes zero leaves; a leaf contributes one. Each node is visited once: Θ(n) time and O(h) recursion-stack space.'))
X('The full seven-node tree','A has B,C; B has D,E; C has F,G. Identify the leaves.','D,E,F,G: 4 leaves.','A,B,C are internal nodes.',diagram=full7)
X('Count leaves recursively','Implement the recurrence for the expanded source tree.','D,H,I,F,J: 5 leaves.','For a nonleaf, add its subtree counts without adding one.',diagram=counttree,src='''int leaves(BTNode *r) {
    if(!r) return 0;
    if(!r->left && !r->right) return 1;
    return leaves(r->left)+leaves(r->right);
}''')

P(74,'Nonleaves, total nodes and height',note('State the height convention. Here height counts edges: leaf 0, empty tree −1. The source separately returns 0 for an empty tree and for a leaf.'))
X('Count nonleaf nodes','Write a routine excluding leaves.','The expanded p. 73 tree has 5 nonleaves.','Only a nonleaf contributes one.',src='''int nonleaves(BTNode *r) {
    if(!r || (!r->left && !r->right)) return 0;
    return 1+nonleaves(r->left)+nonleaves(r->right);
}''')
X('Count all nodes','Write the total-node recurrence.','The expanded tree has 10 nodes.','One plus both subtree sizes.',src='''int nodes(BTNode *r) {
    return r?1+nodes(r->left)+nodes(r->right):0;
}''')
X('Compute height','Give the edge-height recurrence and the expanded tree’s height.','3 edges.','Θ(n) time, O(h) stack; choose the longer subtree.',src='''int height(BTNode *r) {
    if(!r) return -1;
    int a=height(r->left),b=height(r->right);
    return 1+(a>b?a:b);
}''')

P(75,'Verify a strict binary tree',ul('Strict/full/proper means every node has zero or two children; this does not imply complete or perfect.','Empty and leaf trees pass. Exactly one child fails immediately.','Worst-case O(n); O(1) best case if the root already has one child.'))
X('Strict-tree checker','Implement the source’s recursive condition.','The full seven-node tree passes. The expanded tree fails because G has one child.','The routine short-circuits at a violation.',src='''int strict_tree(BTNode *r) {
    if(!r || (!r->left && !r->right)) return 1;
    if(!r->left || !r->right) return 0;
    return strict_tree(r->left) && strict_tree(r->right);
}''')

P(76,'Mirror a binary tree',note('Exchange left and right recursively at every node: Θ(n) time, O(h) stack. Preserve the original left pointer until it has been mirrored and connected.')+lab('mirror','Mirror a tree and compare traversals'))
X('Mirror-image program','Convert the source’s tree to its mirror in place.','Every left child becomes a right child and vice versa.','The root object stays the same; its links change.',src='''BTNode *mirror(BTNode *r) {
    if(!r) return NULL;
    BTNode *old_left=r->left;
    r->left=mirror(r->right);
    r->right=mirror(old_left);
    return r;
}''',diagram=tree('A',tree('B',tree('D')),tree('C',tree('E'),tree('F'))))

P(77,'Verify equality of two binary trees',ul('Equal trees have equal corresponding data and shape; node addresses need not match.','Both NULL: true. Exactly one NULL: false. Otherwise compare root data and both subtrees.','Θ(n) worst-case time for equal n-node trees; O(1) for an immediate mismatch.'))
X('Tree equality program','Two separately allocated trees have A with left B,right C and B.left=D. Are they equal?','Yes: equal data and shape.','Write a both-NULL condition explicitly, not a==b==NULL.',src='''int equal_trees(BTNode *a,BTNode *b) {
    if(!a || !b) return a==b;
    return a->data==b->data &&
           equal_trees(a->left,b->left) &&
           equal_trees(a->right,b->right);
}''',diagram=tree('A',tree('B',tree('D')),tree('C')))

bst78=tree(80,tree(20,tree(10,tree(5),tree(15)),tree(50,tree(30,tree(25),tree(40)),tree(70,tree(60)))),tree(100,tree(90,tree(89)),tree(160,tree(140,tree(120,tree(110),tree(130))),tree(170,tree(163,None,tree(165)),tree(180)))))
P(78,'Binary search trees: minimum and search',note('Distinct-key BST invariant: all left-subtree keys are smaller and all right-subtree keys larger. Search follows one root-to-child path, taking O(h). Balanced shape makes h=O(log n); a chain can have h=Θ(n).')+lab('bst','Search the source BST'))
X('Minimum and arbitrary-key search comparisons','Compare BST, ordinary binary tree, AVL tree and max-heap.','Minimum: BST O(h), arbitrary binary tree Θ(n), AVL O(log n), max-heap Θ(n).\nSearch: BST/AVL O(h); arbitrary tree/max-heap O(n) worst case.','Successful search may find the root immediately. Expected logarithmic costs for unbalanced BSTs need a random-input/shape model.',diagram=bst78)
H(table(['Task','BST','Binary tree','AVL','Max-heap'],[['Minimum','O(h); best O(1)','Θ(n)','O(log n)','Θ(n)'],['Find x','O(h); best O(1)','O(n); best O(1)','O(log n); best O(1)','O(n); best O(1)']]))

P(79,'Unsuccessful search and BST insertion',ul('BST absence is established at a missing child: O(h), expected O(log n) under suitable random-tree assumptions.','Arbitrary-tree absence requires examining all nodes. A max-heap immediately excludes a target larger than its root, but general absence takes O(n) worst case.','BST insertion: allocate O(1), find position O(h), attach O(1).','Repeated insertion can build a chain in Θ(n²) for sorted input; suitable random input gives expected O(n log n).'))
X('Insertion and absence complexity','State best, worst and expected bounds with assumptions.','BST: O(1) best, O(n) worst, expected O(log n) with random shape. AVL: O(log n) worst. Arbitrary-tree absence: Θ(n).','Average-case labels are not universal guarantees. An existing root key is found in O(1) even in an AVL tree.')

bst80_left=tree(30,tree(20,tree(10),tree(28,tree(25,tree(23),tree(26)))),tree(50,None,tree(70,tree(60))))
bst80_right=tree(100,tree(95,tree(90,tree(88,tree(85)),tree(92,None,tree(93)))),tree(120,tree(105,None,tree(110,tree(108),tree(115))),tree(150)))
bst80=tree(80,bst80_left,bst80_right)
P(80,'Inorder predecessor and successor',ul('If a left subtree exists, predecessor is its maximum: go left, then all the way right.','If a right subtree exists, successor is its minimum: go right, then all the way left.','Otherwise use the appropriate ancestor candidate on the root search path, continued next page.','Total time O(h); balanced AVL height gives O(log n) worst case.'))
X('Inorder of the larger source BST','Write its inorder traversal.','10 20 23 25 26 28 30 50 60 70 80 85 88 90 92 93 95 100 105 108 110 115 120 150','BST inorder must be sorted.',diagram=bst80)
X('Neighbors of 80','Find predecessor and successor of 80.','70; 85.','Maximum of the left subtree; minimum of the right subtree.')
