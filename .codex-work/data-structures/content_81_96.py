from content import *

P(81,'BST deletion and small BST counts',ul('Find the node first: O(h). A leaf can be removed directly; a one-child node is replaced by that child.','For two children, copy a predecessor or successor key into the target and delete the node that supplied that key. The replacement node has at most one child.','Deletion is O(h): O(n) worst case in an unbalanced BST, expected O(log n) under random-shape assumptions, and sometimes O(1).','For a fixed set of distinct ordered keys, there is one empty BST, one one-key BST, and two two-key BSTs.'))
X('Delete a BST node in all three cases','Explain the link updates for zero, one and two children.','Zero: remove parent link. One: parent points to the child. Two: replace by predecessor/successor and remove that replacement from its original position.','Update the root as well when the deleted node is the root; return the resulting root from a recursive implementation.')
X('BST counts for n=0,1,2','How many BSTs exist for a fixed set of distinct keys?','1,1,2.','For keys {1,2}, either 1 is root with right child 2, or 2 is root with left child 1.')

P(82,'Counting BSTs: Catalan recurrence',note('Choose L keys for the left subtree; the root is then the next sorted key and the right subtree gets n−1−L keys. <strong>C₀=1; Cₙ=Σ C_L C_(n−1−L) = binom(2n,n)/(n+1).</strong>')+lab('catalan','Count BSTs by the choice of root'))
X('Three keys','Enumerate the root contributions for {1,2,3}.','2+1+2=5 BSTs.','Root 1 permits two right-subtree shapes; root 2 permits one; root 3 permits two left-subtree shapes.')
X('Four keys','Count BSTs on {1,2,3,4}.','5+2+2+5=14.','Contributions C₀C₃,C₁C₂,C₂C₁,C₃C₀.')
X('Five keys','Count BSTs on {1,2,3,4,5}.','14+5+4+5+14=42.','The root’s left and right shape choices multiply, then the root cases add.')

P(83,'Ordered binary-tree shapes and constrained roots',ul('The number of unlabelled <em>ordered</em> binary-tree shapes with n nodes is Catalan Cₙ; left/right positions remain distinct.','Each shape has exactly one BST labelling by a fixed set of distinct keys, using sorted inorder.','If all n distinct labels may be placed arbitrarily with no BST restriction, there are Cₙ·n! labelled ordered binary trees.'))
X('Unlabelled shapes for three nodes','How many ordered unlabelled binary-tree shapes exist?','5','The five BST shapes on three distinct keys become the five ordered shapes when labels are erased.')
X('Root 6 and right-subtree root 10','Keys {1,…,15}; require overall root 6 and root of the right subtree 10. How many BSTs?','8820','Left keys 1…5 give C₅=42. Under 10, keys 7…9 give C₃=5 and keys 11…15 give C₅=42. Product 42×5×42.')

P(84,'Maximum-height BSTs and fixed-shape labelling',ul('A seven-node tree of edge-height six is a chain, but its links need not all point in the same direction.','For a fixed ordered shape and distinct key set, the BST labelling is unique; arbitrary binary-tree labellings number n!.'))
X('Seven nodes and height six','How many BSTs on {1,…,7} have edge-height 6?','64','Each of the first six root choices must take either the minimum or maximum remaining key, leaving one child. There are 2⁶ chains, not just the all-left and all-right cases.')
X('Label one fixed unlabelled tree','Given a fixed ordered binary-tree shape and a set of n distinct keys, how many labellings make a BST? How many make an unrestricted binary tree?','BST: 1; unrestricted: n!.','Assign increasing keys along inorder for the unique BST labelling.')

P(85,'AVL trees and elementary rotations',ul('An AVL tree is a BST with balance factor BF=height(left)−height(right) in {−1,0,+1} at every node.','LL imbalance: right rotation. RR: left rotation. LR: left rotation on the left child, then right on the node. RL is the mirror case.','Each single rotation changes only a constant number of pointers, O(1), and preserves inorder.')+lab('avl','Try all four AVL rotation cases'))
X('Which three-key BST is AVL?','Of the five BSTs on 1,2,3, which satisfy the AVL condition?','Only root 2 with children 1 and 3.','Each other three-node shape is a chain with root balance magnitude 2.',diagram=tree(2,tree(1),tree(3)))
X('LL rotation','Insert 3,2,1 into an AVL tree. Repair the imbalance.','Right-rotate 3: root 2, children 1 and 3.','The path from the unbalanced node goes left then left.',diagram=tree(3,tree(2,tree(1))))
X('RR rotation','Insert 1,2,3. Repair the imbalance.','Left-rotate 1: root 2, children 1 and 3.','Mirror of LL.',diagram=tree(1,None,tree(2,None,tree(3))))
X('LR rotation','Insert 3,1,2. Repair the imbalance.','Left-rotate child 1, then right-rotate 3; root becomes 2.','Two rotations repair the left-right path.',diagram=tree(3,tree(1,None,tree(2))))

P(86,'RL rotation and generic LL insertion',ul('RL: first right-rotate the right child, then left-rotate the unbalanced node.','For LL insertion at A, let B=A.left and C lie in B.left. After a right rotation B becomes the subtree root, A becomes its right child, and B’s former right subtree becomes A.left.','The search/check path is O(log n); repairing the first insertion imbalance needs at most two single rotations.'))
X('RL on three keys','Insert 1,3,2. Show the repair.','Right-rotate 3, then left-rotate 1: root 2 with children 1 and 3.','The middle key rises to the root.',diagram=tree(1,None,tree(3,tree(2))))
X('Generic LL subtree transfer','Before rotation A has left B and right AR; B has left C and right BR; C has CL,CR. Give the result.','B(C(CL,CR), A(BR,AR)).','BR must move to A.left; omitting this transfer would lose a subtree or violate BST order.')

P(87,'AVL insertion: generic RR repair',note('Insertion in the right subtree of a right-heavy node makes an RR imbalance. Left-rotate A around its right child B: B becomes root, A becomes B.left, and B’s former left subtree becomes A.right.'))
X('Generic RR subtree transfer','A has AL and right B; B has BL and right C; C has CL,CR. Show the result.','B(A(AL,BL), C(CL,CR)).','The four side subtrees AL,BL,CL,CR retain their inorder positions.')

P(88,'AVL insertion: generic LR repair',note('An insertion into the right side of the left subtree gives LR. Rotate left at B=A.left, then right at A. The middle node C becomes the repaired subtree root.'))
X('Generic LR repair','Before: A(B(BL,C(CL,CR)),AR). After the two rotations?','C(B(BL,CL), A(CR,AR)).','CL becomes B.right and CR becomes A.left. The source diagrams show both intermediate and final shapes.')

P(89,'AVL insertion: generic RL repair',note('An insertion into the left side of the right subtree gives RL. Rotate right at B=A.right, then left at A. Rotations preserve the inorder traversal order, even while roots and heights change.'))
X('Generic RL repair','Before: A(AL,B(C(CL,CR),BR)). Give the repaired tree.','C(A(AL,CL), B(CR,BR)).','CL becomes A.right; CR becomes B.left.')

avl90=tree(80,tree(60,tree(30,tree(20,tree(10),tree(25)),tree(40,None,tree(50))),tree(70,None,tree(75))),tree(90,tree(85),tree(100,None,tree(110))))
P(90,'AVL worked insertions: 28 then 120',note('After insertion, walk back along the search path and repair the first unbalanced ancestor. Check the node actually rotated rather than only the direction named in a handwritten annotation.'))
X('Insert 28 into the source AVL tree','Use the displayed tree. Identify the first unbalanced ancestor and rotation.','LL imbalance at 60; right-rotate 60. Its subtree root becomes 30.','28 is inserted as 25.right. The handwritten note says “at 30”, but the illustrated result requires the rotation around 60.',diagram=avl90)
X('Then insert 120','Continue from the tree after inserting 28.','RR imbalance at 100; left-rotate 100. The right subtree of 90 becomes 110 with children 100 and 120.','120 follows 80→90→100→110→right. Other links remain in their prior inorder order.')

avl91left=tree(30,tree(20,tree(10,tree(5)),tree(25)),tree(40,None,tree(45)))
avl91right=tree(80,tree(70,tree(65,tree(60)),tree(75)),tree(90,tree(88,tree(85)),tree(100,tree(95),tree(110,None,tree(120)))))
avl91=tree(50,avl91left,avl91right)
P(91,'AVL insertion costs and deletion of 25',ul('Insertion adds a leaf at a NULL link and follows O(log n) search/check paths. One first imbalance is repaired, using at most two rotations.','Deletion can reduce subtree height and trigger further imbalances higher on the path. Do not stop after the first repair without checking ancestors.'))
X('Delete 25 from the source tree','Identify both repairs shown across the source example.','First LL at 20: right-rotate 20, giving 10 with children 5 and 20. Then RR at root 50: left-rotate 50 around 80.','The first repair reduces the left subtree height, exposing the second imbalance. Final overall root is 80.',diagram=avl91)

P(92,'AVL deletion: child balance zero and continued repairs',note('In deletion, an unbalanced node’s heavy child may have balance 0. A single rotation can be the appropriate repair; insertion-only classification rules need this additional case.'))
X('Continue by deleting 88','From the preceding example after the two repairs, delete node 88 (which has child 85).','Replace 88 by 85, then left-rotate 90 around 100.','90’s right side is now two levels taller. The repaired subtree is 100 with left 90(85,95) and right 110(right 120).')
X('Separate example: delete 110','For root 80, left subtree 50 as in the source, and right subtree 100 with left 90(85,95), right 110: delete 110.','Right-rotate 100 around 90. Result: 90 with children 85 and 100(left 95).','The heavy child 90 has BF=0. A single rotation suffices; two rotations are unnecessary.')

avl93left=tree(50,tree(30,tree(10,tree(5),tree(20)),tree(40)),tree(70,tree(65,tree(60)),tree(75)))
avl93=tree(80,avl93left,tree(90,tree(85),tree(100,tree(95))))
P(93,'AVL deletion of a node with two children',note('Replace a two-child node with its inorder predecessor or successor, then rebalance along the path from the physically removed node back to the root.'))
X('Delete 80, using successor 85','Perform the source’s sequence of repairs.','Replace 80 by 85 and remove the old 85. Repair RL at 90: right-rotate 100, then left-rotate 90. Finally right-rotate root 85 around 50. Final root: 50.','The right subtree becomes 95 with children 90 and 100. Its height decrease makes root 85 left-heavy; the final right rotation restores balance. The source’s “right rotation at 50” refers to the child promoted, while the pivot is 85.',diagram=avl93)

P(94,'AVL deletion cost and maximum height',ul('Search, delete and rebalance along a path: AVL deletion is O(log n) worst case. It may need O(log n) rotations in total, unlike insertion’s at-most-two single rotations.','Minimum nodes at edge-height h: N(−1)=0,N(0)=1,N(1)=2; N(h)=1+N(h−1)+N(h−2).','This Fibonacci-like growth implies logarithmic height, but ceil(log₂ n) is not an exact maximum-height formula for AVL trees.')+lab('avl-height','Find the largest AVL height that fits n nodes'))
X('Maximum AVL height for 20 nodes','Use edge-height (leaf height 0).','5 edges, or 6 levels.','Minimum node counts for heights 0…6 are 1,2,4,7,12,20,33. Thus height 5 is achievable with 20 nodes; height 6 is not.')

P(95,'M-way search trees and B-trees',ul('In the source’s order-m convention a node has at most m children and m−1 keys. Order 4 therefore permits 4 children and 3 keys.','For an internal node, sorted separator keys divide the ranges of its children; the example root stores 20,30,40 with four child ranges.','A B-tree also enforces occupancy bounds and keeps all leaves at one depth. Nonroot nodes typically have at least ceil(m/2) children when internal.','Overflow on insertion is resolved by splitting and promoting a middle key. A split may propagate to the root and create a new root.','Deletion underflow is handled by borrowing/redistribution or merging; a merge may propagate upward.','Height is logarithmic in n, with branching and minimum occupancy determining exact bounds; the source’s log_m n is a scale estimate, not a universal exact height.'))
X('Order-4 B-tree capacity','How many children and keys can a node have? What happens at a fourth key?','At most 4 children and 3 keys. Inserting a fourth key into a full node requires a split/reorganization.','Promote a separator to the parent, maintaining child-range ordering and the chosen B-tree convention.')

P(96,'Stack ADT and array implementation',ul('Stack: LIFO (last in, first out), also called FILO. Insert/remove at one end, the top.','push adds an item; pop removes the newest item. An array stack with top=−1 is empty; top=N−1 is full.','Both push and pop take O(1). Overflow means no capacity; underflow means no element.')+lab('stack','Push and pop the source’s stack'))
X('Array-stack push and pop','Implement the source operations while distinguishing failure from a valid value −1.','Return success/failure separately; pop writes the removed item through an output pointer.','This avoids the source’s ambiguous return −1 sentinel.',src='''int S[N],top=-1;
int push(int x) {
    if(top==N-1) return 0;
    S[++top]=x; return 1;
}
int pop(int *out) {
    if(top==-1) return 0;
    *out=S[top--]; return 1;
}''')
