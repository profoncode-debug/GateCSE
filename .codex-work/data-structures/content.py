from html import escape as E

pages=[]
examples=[]

def ul(*items): return '<ul>'+''.join('<li>'+s+'</li>' for s in items)+'</ul>'
def code(s): return '<pre class="c-code"><code>'+E(s.strip())+'</code></pre>'
def note(s): return '<div class="key-concept">'+s+'</div>'
def correction(s): return '<div class="key-concept correction"><strong>Clarification.</strong> '+s+'</div>'
def table(headers,rows):
    return '<div class="table-wrap"><table><thead><tr>'+''.join('<th>'+str(h)+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def P(n,title,html):
    assert n==len(pages)+1,(n,len(pages))
    pages.append({'page':n,'title':title,'blocks':[{'html':html}]})
def H(html): pages[-1]['blocks'].append({'html':html})
def X(title,prompt,answer,why='',src='',diagram=None,tag='Example / question',choices=None):
    x={'id':f'ex{len(examples)+1:03}','page':pages[-1]['page'],'title':title,'prompt':prompt,'answer':answer,'why':why,'code':src,'diagram':diagram,'tag':tag,'choices':choices}
    examples.append(x);pages[-1]['blocks'].append({'example':x['id']})
def tree(label,left=None,right=None): return [str(label),left,right]
def lab(kind,title,config=None): return '<div class="lab-mount" data-lab="'+kind+'" data-title="'+E(title,quote=True)+'"'+(' data-config="'+E(__import__('json').dumps(config),quote=True)+'"' if config else '')+'></div>'

P(1,'Tree traversal',note('Traversal orders: <strong>inorder = left, root, right</strong>; <strong>preorder = root, left, right</strong>; <strong>postorder = left, right, root</strong>. The inorder traversal of a BST with distinct keys is ascending.')+lab('tree','Walk the source tree one node at a time'))
t1=tree(50,tree(20,tree(10),tree(40,tree(35),tree(48,tree(43)))),tree(100,tree(80,None,tree(95,tree(85,None,tree(90)))),tree(150)))
X('Three traversals of the given BST','Write inorder, preorder, and postorder for the displayed BST.','Inorder: 10 20 35 40 43 48 50 80 85 90 95 100 150\nPreorder: 50 20 10 40 35 48 43 100 80 95 85 90 150\nPostorder: 10 35 43 48 40 20 90 85 95 80 150 100 50','Visit the root at the middle, beginning, or end according to the traversal.',diagram=t1)
X('Construct from preorder and inorder','Preorder: L I H A B E F G D C J K\nInorder: A H I E G F B L D C J K\nFind postorder.','A H G F E B I K J C D L','L is the root. Inorder splits its left and right subtrees; apply the same procedure recursively.',diagram=tree('L',tree('I',tree('H',tree('A')),tree('B',tree('E',None,tree('F',tree('G'))))),tree('D',None,tree('C',None,tree('J',None,tree('K'))))))
X('Construct from postorder and inorder','Postorder: F G E C A B D\nInorder: B C G F E A D\nConstruct the tree.','D has left B; B has right A; A has left C; C has right E; E has left G; G has right F.','Take D from the end of postorder, locate it in inorder, and recursively split the traversals.',diagram=tree('D',tree('B',None,tree('A',tree('C',None,tree('E',tree('G',None,tree('F'))))))))

P(2,'Reconstructing binary trees',ul('Preorder + inorder, or postorder + inorder, uniquely determines a binary tree when all labels are distinct.','Preorder + postorder alone is generally insufficient: a single child may be either a left or a right child. Additional shape constraints can change this.','Repeated linear searches for each root in inorder give O(n²) worst-case construction. An index map gives O(n) construction for distinct keys.'))
X('Preorder + postorder is not unique','Preorder A B C; postorder C B A. Find all possible inorder sequences.','C B A; B C A; A C B; A B C','A–B–C is a chain. Each of its two links can independently be left or right, yielding four shapes. The statement that inorder is always compulsory has exceptions such as known full-tree structure.')
tbst=tree(50,tree(10,None,tree(40,tree(20,None,tree(30,tree(25))))),tree(60,None,tree(80,tree(70,None,tree(75)))))
X('BST from preorder','BST preorder: 50 10 40 20 30 25 60 80 70 75. Find inorder and postorder.','Inorder: 10 20 25 30 40 50 60 70 75 80\nPostorder: 25 30 20 40 10 75 70 80 60 50','A BST adds ordering constraints. Sorting distinct keys supplies inorder; reconstruct with the traversal split or use the linear bounds method on the next page.',diagram=tbst)

P(3,'Linear BST construction and a min-heap example',ul('Maintain allowable lower and upper bounds for a subtree while consuming preorder. A key that does not fit belongs to an ancestor’s later subtree.','Each key is consumed once: O(n) construction, with O(h) recursion/stack space. A monotonic stack provides another linear implementation.','For postorder, consume from right to left and build right before left.'))
X('Bounds for the previous BST','Explain where 25 fits, and why the following 60 cannot remain in that subtree.','25 fits between 20 and 30. 60 violates the bounds of the entire left subtree of 50 and must be handled after returning to the root’s right side.','Carry inherited bounds; testing only the immediate parent is insufficient.',diagram=tbst)
X('Min-heap from its inorder traversal','Inorder: 140 70 130 30 120 40 150 10 110 50 100 20 90 60 80. Find postorder.','140 130 70 120 150 40 30 110 100 50 90 80 60 20 10','Choose the minimum value as root, split inorder, and recurse. The illustrated tree is complete. Repeated minimum scans on this balanced example give T(n)=2T(n/2)+Θ(n)=Θ(n log n); a Cartesian-tree stack construction can be linear.',diagram=tree(10,tree(30,tree(70,tree(140),tree(130)),tree(40,tree(120),tree(150))),tree(20,tree(50,tree(110),tree(100)),tree(60,tree(90),tree(80)))))

P(4,'Hashing and direct addressing',ul('A direct-address table uses the key itself as its index. For a bounded universe, lookup, insertion, and deletion by key are O(1).','Example universe 0…9: the occupied slots are 0, 2, 4, 5, 7, and 9.','Space is proportional to the universe size, not the number of stored keys. A sparse universe containing a very large key makes direct addressing wasteful.','Hashing compresses a larger key universe into a smaller table, so collisions must be handled.')+correction('Ordinary hashing does not guarantee O(1) worst-case lookup; the constant worst-case statement on this introductory page applies to direct addressing or suitable perfect hashing.'))
X('Why use a hash function?','A few keys include one as large as 2^1,000,000. Why is a direct-address table unsuitable?','It would require an impractically huge universe-sized array.','Use a hash function to map keys into a manageable range of slots; collisions then need a resolution policy.')

P(5,'Hash functions: division method',ul('Hash address h(k)=k mod M, where M is the number of slots.','Source table M=10 maps 179880→0, 653→3, 20684→4, 66→6, 1107→7, 10529→9.','The source lists four methods: division modulo, mid-square, digit extraction, and folding.')+lab('hash','Compare the source collision-resolution traces'))
X('Division hash with 1000 slots','M=1000; key=789456123. Find the hash address.','123','789456123 mod 1000 retains the final three decimal digits.')
X('Modulo a power of two','M=8 and the binary key ends in 011. Find h(k).','011₂ = 3','Modulo 2³ extracts the lowest three bits; the higher bits do not influence the address.')

P(6,'Choosing M and the mid-square method',ul('For M=2^k, division hashing depends only on the k least-significant bits. Structured low bits may cause clustering.','A suitable prime modulus is often useful, but the key distribution and hash design matter more than a universal “far from powers of two” rule.','Mid-square hashing squares the key and extracts a specified middle digit group. The extraction convention must be fixed, especially when two middle choices exist.'))
X('Which table size is best?','Options from the source: 61, 501, 753, 1021. The handwritten selection is 753. Assess that choice.','The source selects 753, but 753=3×251 is composite. 61 and 1021 are prime. No unique best choice follows without a key-distribution assumption.','Preserve the listed choices, but do not treat the marked answer as a correct application of the source’s own prime-modulus advice.',choices=['61','501','753','1021'])
X('Mid-square: key 84921','M=1000. Square key 84921 and identify the two middle three-digit windows shown in the notes.','84921² = 7211576241; the two source middle windows are 157 and 576.','Fix one consistent window as part of the hash-function definition; the notes show both because the squared value has an even digit count.')

P(7,'Digit extraction and folding',ul('Digit extraction/truncation chooses predetermined digit positions from the key.','Folding divides a key into fixed-size groups, combines them, and reduces the result into the table range.','The boundary example in this source adds only the first and last groups; the shift example adds every group. Other texts may define boundary folding differently.'))
X('Extract digits 3, 6, and 9','M=1000, key=789456123. Take the 3rd, 6th, and 9th digits from the left.','963','The selected digits are 9, 6, and 3; store at address 963.')
X('Boundary folding as defined in the source','Groups: 789 | 456 | 123; M=1000. Add the boundary groups.','912','789+123=912.')
X('Shift folding','Groups: 789 | 456 | 123; M=1000. Add all groups and reduce into the table.','368','789+456+123=1368; 1368 mod 1000=368. The handwritten result 144 is an arithmetic mistake; 368 is the consistent result.')

P(8,'Collision resolution: chaining',ul('Collision resolution is divided into chaining and open addressing; open addressing includes linear probing, quadratic probing, and double hashing.','Chaining stores a list of entries for each bucket; the table stores list-head pointers.','Worst-case chain length is n if all keys collide. Expected lookup is Θ(1+α), where α=n/M; this becomes expected O(1) when α stays bounded.','Nodes require space beyond the table itself.'))
X('Build the chained table','M=10; h(k)=k mod 10. Insert 25,97,80,65,38,40,59,75,17,99,35,48,51,87,15,80,88. Preserve insertion order in each chain.','0: 80→40→80\n1: 51\n5: 25→65→75→35→15\n7: 97→17→87\n8: 38→48→88\n9: 59→99\nOther buckets empty.','The source includes a repeated 80. This trace treats entries as a multiset; a dictionary implementation would specify whether a duplicate updates, is rejected, or is retained.')

P(9,'Chaining costs and linear probing',ul('Chaining can accommodate more entries than slots (α may exceed 1); available memory is still finite.','Head insertion is O(1) when a duplicate search is not required. Deletion by key is O(n) worst case; unlinking a known node with the needed predecessor links is O(1).','A doubly linked chain permits O(1) unlinking when a node pointer is supplied.','Linear probing visits h(k,i)=(h(k)+i) mod M for i=0…M−1. All entries occupy table slots; successful insertion needs a free slot.')+note('Load factor α = number of stored keys / number of slots. For open addressing, α≤1; insertion and useful expected-cost formulas require α&lt;1.'))
X('Linear probing: full trace','M=10; h(k)=k mod 10. Insert 25,38,40,35,48,65,50,55,67. Show the final table and count collisions.','Slots 0…9: [40,50,55,67,empty,25,35,65,38,48]\nTotal collisions: 18','Probe paths: 25:[5]; 38:[8]; 40:[0]; 35:[5,6]; 48:[8,9]; 65:[5,6,7]; 50:[0,1]; 55:[5,6,7,8,9,0,1,2]; 67:[7,8,9,0,1,2,3]. Count occupied probes before each placement.')

P(10,'Linear deletion and quadratic probing',ul('Linear probing has O(1) best-case and O(M) worst-case lookup/insertion/deletion.','Deleting an entry by marking its slot never-used can break later searches. Use a deleted marker (tombstone), or a carefully designed repair.','Many tombstones justify rebuilding/rehashing.','Quadratic probing uses h(k,i)=(h(k)+c₁i+c₂i²) mod M. It may revisit only part of the table; a free slot somewhere does not guarantee success.'))
X('Quadratic probing with c₁=c₂=1','M=10. Insert the same sequence 25,38,40,35,48,65,50,55,67.','Slots 0…9: [40,65,50,empty,48,25,empty,35,38,67]\n55 cannot be inserted within its ten-probe cycle. Total occupied-probe collisions across the illustrated attempts: 17.','55 probes 5,7,1,7,5,5,7,1,7,5, all occupied. 67 uses 7 then 9. The failure occurs even though slots 3 and 6 are free.')

P(11,'Quadratic costs and double hashing',ul('Quadratic probing has O(1) best-case and O(M) worst-case operations, and uses tombstones for deletion.','Double hashing uses h(k,i)=(h₁(k)+i·h₂(k)) mod M.','In the example, M=10, h₁(k)=k mod 10, and h₂(k)=1+(k mod 8).','A full-table probe cycle requires gcd(h₂(k),M)=1. The source’s composite M=10 does not guarantee this for every key.'))
X('Double hashing the nine source keys','M=10; h₁(k)=k mod 10; h₂(k)=1+(k mod 8). Insert 25,38,40,35,48,65,50,55,67.','Slots 0…9: [40,48,empty,50,empty,25,empty,65,38,35]\n55 and 67 fail under their probe cycles. The illustrated total is 26 collisions.','48 has step 1 and reaches 9 (occupied by 35), then 0 (40), then 1. 55 has step 8 and cycles through occupied 5,3,1,9,7. 67 has step 4 and cycles through 7,1,5,9,3. Bound probing to avoid infinite loops.')

P(12,'Primary clustering',ul('Primary clustering is the buildup of contiguous occupied runs in linear probing. Keys hashing into the run probe through and extend it.','Keys with the same home address follow the same linear probe sequence. Even different starting addresses can merge into a common run.','Linear probing retains O(1) best-case and O(M) worst-case search.'))
X('A primary-clustering example','M=10; keys 53,170,91,62,70,90; h(k)=k mod 10; linear probing.','Slots 0…9: [170,91,62,53,70,90,empty,empty,empty,empty]','70 and 90 both start at 0; their occupied probes scan the growing run 0,1,2,3. They settle at 4 and 5.')

P(13,'Secondary clustering',ul('Quadratic probing avoids the same simple contiguous-run behavior, but keys with the same starting hash still follow the same quadratic sequence: secondary clustering.','The page’s average over equally likely probe positions, (1+…+M)/M=(M+1)/2, is a particular averaging model; it is not the universal expected cost at every load factor.','Quadratic probing’s general worst case is O(M). Its exact expected behavior depends on the probe scheme, occupancy, and key distribution.'))
X('Repeat the clustering example with quadratic probing','M=10; h(k,i)=(k mod 10+i+i²) mod 10. Insert 53,170,91,62,70,90.','Slots: 0=170, 1=91, 2=62, 3=53, 6=70; all other slots empty. 90 fails in the ten-probe attempt.','70 tries 0,2,6 and settles at 6. 90 tries 0,2,6,2,0,0,2,6,2,0, so it never reaches a free slot.')

P(14,'Double hashing and perfect-hashing motivation',ul('Different secondary hash values can give different probe sequences even when two keys have the same primary hash.','Expected constant lookup requires a suitable hashing model and controlled load; it is not guaranteed merely by naming the method “double hashing”.','Perfect hashing arranges no collisions for a fixed set, allowing worst-case constant lookup after suitable construction.'))
X('Repeat the six-key example with double hashing','M=10; h₁(k)=k mod 10; h₂(k)=1+(k mod 8). Insert 53,170,91,62,70,90.','Slots: 0=170, 1=91, 2=62, 3=53, 6=90, 7=70; other slots empty.','70 has step 7: 0→7. 90 has step 3: 0→3→6. The note’s intermediate arithmetic for 70 is inconsistent, but its final slot 7 agrees with the stated formula.')

P(15,'Perfect hashing, uniformity and expected probes',ul('Two-level perfect hashing gives each first-level bucket its own secondary table and hash function. Choose second-level functions without collisions among that bucket’s keys.','The source diagram shows buckets 1,4,6,9 pointing to secondary tables containing a…g. These are separate tables, not one shared probe sequence.','Uniform hashing means keys/probe sequences are distributed according to the stated uniform model. A hash function accepting several key types is not, by that fact alone, “uniform”.')+table(['Open addressing under uniform-hashing assumptions, α&lt;1','Expected probe bound'],[['Unsuccessful search / insertion','≤ 1/(1−α)'],['Successful search (usual averaging assumptions)','≤ (1/α) ln(1/(1−α))']])+lab('load','Explore load factor and expected probe bounds'))
X('Expected probes at half load','Using the page’s formulas, evaluate the unsuccessful and successful search bounds for α=1/2.','Unsuccessful: 2. Successful: 2 ln 2 ≈ 1.386.','These are model-based expected bounds, not deterministic per-search counts. Both grow as α approaches 1.')

P(16,'Arrays and 1D address calculation',ul('An array stores equal-sized elements contiguously. For lower bound lb, base BA, and element width c: loc(A[i])=BA+(i−lb)c.','C arrays have zero-based indices. An array expression commonly converts to a pointer to its first element, but the array itself cannot be reassigned.','The source initially assumes a 2-byte int; use the supplied width in address exercises, not a universal C size.')+lab('address','Calculate an array element’s address'))
X('Addresses in the ten-element example','int a[10]={10,20,…,100}; base=1000; int width=2. Find a, a+1, a+5, and the intended arithmetic address a+15.','1000; 1002; 1010; arithmetic address 1030.','a+15 is outside the array’s permitted pointer range, so forming that pointer is undefined in C. 1030 is only the arithmetic-model answer. a=a+3 is invalid because arrays are not assignable.')
X('Locate a[9]','Base=1000; lower bound=0; width=2.','1018','1000+(9−0)×2.')
X('Nonzero lower bound','A[55…500], BA=1000, width=10. Find loc(A[475]).','5200','1000+(475−55)×10=1000+4200.')
X('Negative lower bound','A[−275…+275], BA=0, width=1. Find loc(A[200]).','475','0+(200−(−275))×1.')

P(17,'2D arrays: row-major order',note('Let rows have bounds lb₁…ub₁, columns lb₂…ub₂, C=ub₂−lb₂+1, element width w. <strong>Row-major address = BA + [(i−lb₁)C+(j−lb₂)]w.</strong> All columns of one row come before the next row.')+table(['Row','Column 1','Column 2','Column 3'],[[1,10,20,30],[2,40,50,60],[3,70,80,90],[4,100,110,120]]))
X('4×3 row-major examples','For A[1…4][1…3], base 1000 and width 2, locate A[4][2] and A[1][3].','1020; 1004','Offsets: (3×3+1)×2=20; (0×3+2)×2=4.')
X('Large row-major array','A[75…500][92…700], BA=1000, w=10. Find A[450][600].','2289830','There are 609 columns. 1000+[(450−75)×609+(600−92)]×10 = 1000+2288830.')
X('A 100×100 character array','char a[100][100]; base=0. Find a[85][91] in row-major order.','8591','(85×100+91)×1. These are zero-based C subscripts.')

P(18,'2D arrays: column-major order',note('Let R=ub₁−lb₁+1. <strong>Column-major address = BA + [(j−lb₂)R+(i−lb₁)]w.</strong> All rows of the first column come before the next column. C’s built-in multidimensional arrays are row-major; column-major here is an abstract layout exercise.'))
X('4×3 column-major examples','Use A[1…4][1…3], base 1000 and width 2. Locate A[4][2] and A[1][3].','1014; 1016','1000+[(2−1)×4+(4−1)]×2; 1000+[(3−1)×4]×2.')
X('Large column-major array','A[75…500][92…700], BA=1000, w=10. Find A[450][600].','2168830','There are 426 rows. 1000+[(600−92)×426+(450−75)]×10.')

P(19,'3D array address calculations',ul('For A[lb₁…ub₁][lb₂…ub₂][lb₃…ub₃], let D₁,D₂,D₃ be the three inclusive dimension sizes and δ₁=i−lb₁, δ₂=j−lb₂, δ₃=k−lb₃.','Row-major offset in elements: δ₁D₂D₃+δ₂D₃+δ₃. Multiply once by element width and add BA.','The source’s “column-major” example keeps whole 2D planes together but stores columns within each plane: δ₁D₂D₃+δ₃D₂+δ₂. This is a mixed plane/column convention.','Fully column-major order makes the first index fastest: δ₁+D₁δ₂+D₁D₂δ₃. State the convention before using a 3D formula.'))
X('3D row-major example','A[5…13][9…25][2…7], BA=1000, width=2. Find A[11][20][5].','2362','Dimensions are 9×17×6. Offset=6×17×6+11×6+3=681 elements; address=1000+1362.')
X('Source’s column-within-plane example','Use the same array. Apply the source’s convention: planes stay together; columns are stored within each plane.','2348','Offset=6×17×6+3×17+11=674 elements. Under fully column-major order the address would instead be 1000+2×(6+9×11+9×17×3)=2128.')

P(20,'Lower triangular matrices: packed row order',ul('For a lower triangular matrix, only entries i≥j need explicit storage; entries above the diagonal are zero.','An N×N triangular part contains N(N+1)/2 elements.','With equal lower bounds lb and zero-based offsets I=i−lb, J=j−lb, row-major packed offset is I(I+1)/2+J.','loc(A[i][j])=BA+[I(I+1)/2+J]w for I≥J. Do not apply the packed formula to an implicit zero above the diagonal.')+table(['Matrix row','Stored values'],[[1,'10'],[2,'20,30'],[3,'40,50,60'],[4,'70,80,90,100']]))
X('Packed 4×4 lower triangle','Base=1000, width=2, bounds 1…4. Find A[4][3].','1016','I=3, J=2. There are 3×4/2=6 preceding elements; offset=8 elements.')
X('Packed row-major nonzero bounds','Lower-triangular A[75…150][75…150], BA=1000,w=10. Find A[130][92].','16570','I=55,J=17; offset=55×56/2+17=1557; address=1000+15570.')

P(21,'Lower triangular matrices: packed column order',note('In column-major packed order, column j has N−J stored values. With I=i−lb, J=j−lb: <strong>offset = JN−J(J−1)/2+(I−J)</strong>. Equivalent form: N(N+1)/2−(N−J)(N−J+1)/2+(I−J).'))
X('Packed 4×4 column order','Stored sequence is 10,20,40,70,30,50,80,60,90,100. Base=1000,w=2. Find A[4][3].','1016','For N=4,I=3,J=2, offset=2×4−2×1/2+(3−2)=8.')
X('Packed column-major nonzero bounds','A[75…250][75…250], BA=1000,w=10, lower triangular. Find A[230][220].','151900','N=176,I=155,J=145. Offset=145×176−145×144/2+10=15090; address=1000+150900.')

P(22,'Programming: static and dynamic scope',ul('A free occurrence of a name is resolved according to a language’s scoping rules. C uses lexical/static scope: look outward through the source’s enclosing scopes.','Hypothetical dynamic scope instead searches the active call chain for the nearest binding. This is a comparison model, not an alternative C compiler mode.','A declaration local to a function hides an outer declaration of the same name. File-scope objects have static storage duration and default to zero when not explicitly initialized.','Automatic local variables without initialization have indeterminate values; the usual stack diagram is an implementation model, not a language requirement.')+lab('scope','Compare lexical lookup with an active call chain'))
X('Four-function scope chain','Global a=5. main has a=10 and calls B; B has a=20 and calls C; C has a=30 and calls D. D prints a. First D declares a=40; then consider removing that declaration.','With D’s local: 40. Without it: static scope 5; hypothetical dynamic scope 30.','A caller’s local variables are not lexically enclosing bindings of a separately defined C function.')

P(23,'Scope tracing with shadowed parameters',note('Track <strong>one object per declaration</strong>. Parameter order matters: D(int b,int a) receives the first argument in b and the second in a. The first read of C’s uninitialized automatic a makes the original C program undefined; the trace below describes the intended teaching model only.'))
scope23='''int a=1,b=2;
void E(int b) { print(a,b); a=5; b=6; }
void D(int b,int a) {
    print(a,b); a=3; b=4; E(a); print(a,b);
}
void C(void) {
    int a; print(a,b); a=5; b=7; D(a,b); print(a,b);
}
int main(void) {
    int a=5,b=10; C(); print(a,b); E(b); print(a,b);
}'''
X('Static-scope trace','Trace the source’s C, D and E calls. print(x,y) means display both values.','Intended pairs: indeterminate,2; 7,5; 1,3; 3,4; 5,7; 5,10; 5,10; 5,10.','C’s local a is initially uninitialized. After setting it to 5 and global b to 7, D receives b=5,a=7. E changes global a to 5. main’s a,b remain 5,10. The original program has no defined complete output because of the first invalid read.',src=scope23)
X('Dynamic-scope comparison for the same call chain','Under the hypothetical nearest-active-binding model, trace the same declarations.','Intended pairs: indeterminate,10; 7,5; 3,3; 5,4; 5,7; 5,7; 5,7; 5,7.','C updates the nearest active b in main to 7. D’s parameters start b=5,a=7. In E, free a resolves to D’s a and changes it to 5. This is a model comparison, not valid dynamic-scoping behavior in C.')

P(24,'Static variables and recursive calls',ul('A block-scope static object is initialized once and exists throughout program execution, while its name remains block-scoped.','Without static, each recursive call gets its own automatic object; reinitializing that object to the same positive value may prevent termination.','Static initialization is not an assignment executed on every call. Describing actual memory placement as “created by the compiler at compile time” is an implementation shorthand.'))
X('Recursive call without changing the condition','Each call initializes var=5, then if(var) calls the same function and prints var after return. Does static alone fix this?','No. With or without static, var never changes, so the recursion does not reach a base case.','The rewritten pre-decrement version below is the terminating version. Using a helper rather than recursively calling main makes the teaching intent clearer.',src='''void recur(void) {
    static int var=5;
    if (var) { recur(); printf("%d",var); }
}''')
X('Pre-decrement shared static state','What does one initial call print?', '0000','The successful conditions see 4,3,2,1; the deepest --var becomes 0 and returns. Four waiting calls print the same final zero.',src='''void recur(void) {
    static int var=5;
    if (--var) { recur(); printf("%d",var); }
}''')

P(25,'Post-decrement static state and repeated calls',ul('Uninitialized static objects start at zero. Explicit static initialization happens once.','Post-decrement yields the previous value, then decreases the shared object. Count the base-case invocation as well as the invocations that recurse.'))
X('Post-decrement recursion','For the shown source arrangement, what is printed?', '-1 -1 -1 -1 -1 -1','Calls test old values 5,4,3,2,1,0. Even the last invocation executes the unconditional printf after the if. The shared value is then −1, so there are six prints; the handwritten five-value line misses the base invocation.',src='''void recur(void) {
    static int var=5;
    if (var--) recur();
    printf("%d ",var);
}''')
X('Two g calls per loop iteration','Find the two displayed y values.', '64; 135','g’s static y starts at 10 and rises by 3 on every call. The first pair of g results is 23 and 26; f adds another x=10, so main y becomes 5+33+26=64. The next pair is 29 and 32; main y becomes 64+39+32=135. Either order of the two function calls gives the same pair sum.',src='''int g(int x) { static int y=10; y+=3; return x+y; }
int f(int x) { int y=g(x); return x+y; }
int main(void) {
    int x=10,y=5;
    for(int i=1;i<=2;i++) { y+=f(x)+g(x); printf("%d ",y); }
}''')

P(26,'Recursion with a shared static r',note('When an expression combines a recursive function call with a read of state changed by that call, check operand evaluation order. C does not require the static value to be read only after the recursive call.'))
X('Trace f(6)','The source obtains 46. Is that a unique portable result?', 'Source trace: 46. Other permitted operand-evaluation choices can give 32 or 39.','The base call changes r from 5 to 12. f(2)=22. Each outer r+f(n−2) may read r before or after the recursive call; 5+5+22=32, 5+12+22=39, or 12+12+22=46. Function execution is not interleaved with that other evaluation, but the order is not specified.',src='''int f(int n) {
    static int r=5;
    if(n<1) { r=r+7; return 10; }
    if(n>3) return r+f(n-2);
    return f(n-1)+r;
}
/* main: printf("%d",f(6)); */''')

P(27,'Extern variables',ul('<code>extern int a;</code> normally declares an object defined elsewhere; it does not create a new automatic local a.','A used external object needs a definition in the linked program. Missing definitions are normally link errors, not runtime errors.','An unused extern declaration does not require an object definition.','At file scope, <code>extern int a=5;</code> is a definition. An extern declaration with an initializer at block scope violates C’s constraints.'))
X('Extern Example 1','Global a=5. A function declares extern int a, prints it, assigns 10, and prints it again.','5; 10','Both operations use the same global object.')
X('Extern Example 2','A function declares extern int a and prints a; no linked file defines a. What normally happens?','Linker error: undefined reference to a.','The declaration provides a type, not a definition.')
X('Extern Example 3','A function declares extern int a but only prints "hi". No definition of a exists.','hi','The external name is unused.')
X('Extern Example 4','Both file scope and a block declare extern int a; the block prints a, but no definition exists.','Linker error.','Repeating declarations does not supply the missing definition.')
X('Extern Example 5','File-scope int a; a function declares extern int a, prints it, assigns 10, and prints it again.','0; 10','The tentative file-scope definition provides a static-duration object initialized to zero.')

P(28,'Combined storage-class scope trace',note('Follow the global a,b, main’s automatic a, C’s static a, D’s explicit extern a, and E’s static a/register b as different bindings. <code>register</code> does not change the scoping rule.'))
X('Static-scope trace with extern, static and register','Trace the displayed calls. print(a,b) is the source’s shorthand for printing two integers.','15,10; 25,10; 5,10; 7,42; 23,65; 25,65; 15,9; 1,42.','D’s extern a refers to the global a, not C’s local static a. E’s a persists between its two calls; its automatic register b is reinitialized to 42 each time.',src='''int a=5,b=10;
void E(void) { static int a=7; register int b=42;
    print(a,b); a=1; b=2;
}
void D(void) { extern int a; print(a,b); a=23; b=65;
    E(); print(a,b);
}
void C(void) { static int a=25; print(a,b); D();
    print(a,b); a=7; b=9;
}
int main(void) { auto int a=15; print(a,b); C();
    print(a,b); E();
}''')
X('Dynamic-scope comparison in the handwritten solution','The source also draws a dynamic-scope trace, allowing D to see C’s a. Can this be treated as another valid output of the C program?','No. C uses lexical scope; an explicit extern binding must not be silently reinterpreted as nearest-caller lookup.','The source’s hypothetical dynamic table begins 15,10;25,10;25,10 and follows a separate binding model. Its contrast is retained, but the static C trace above is the applicable C interpretation.')

P(29,'Switch fall-through inside a for loop',ul('A switch jumps to the matching label and then continues through subsequent statements until break or the end.','default may appear anywhere. If execution reaches it by fall-through it runs even when another case matched.','A break after every case is optional: include it when fall-through is not intended. A last default needs no break to leave the switch.'))
X('Changing i inside the switch','Predict the values printed by the loop.','13 17 21 25','At i=1, case 1 adds 5, falls through case 2 adding 4, then default adds 3: print 13. Later loop entries take default, adding 3 before each print, and the for-step adds 1.',src='''int i=1;
for(i=1;i<=25;i++) {
    switch(i) {
    case 0: i+=3;
    case 1: i+=5;
    case 2: i+=4;
    default: i+=3; break;
    }
    printf("%d ",i);
}''')

P(30,'Logical short-circuiting',note('<code>&amp;&amp;</code> evaluates its right operand only if the left side is true; <code>||</code> only if the left side is false. Both yield 0 or 1. A negative integer is true.')+lab('logic','Step through the source short-circuit examples'))
X('All three AND operands are initially nonzero','i=j=k=−1, l=2. Evaluate m=(i++ && j++ && k++) || l++; give i,j,k,l,m.','0,0,0,2,1','Each old −1 is true; the AND expression is true, so l++ is skipped.')
X('Variant: k starts at zero','i=j=−1,k=0,l=2. Evaluate the same expression.','0,0,1,3,1','k++ yields false but increments k. OR then evaluates l++, whose old 2 is true.')
X('Variant: i starts at zero','i=0,j=k=−1,l=2. Evaluate the same expression.','1,−1,−1,3,1','i++ yields false; j++ and k++ are skipped. l++ is evaluated.')

P(31,'Pointers and double pointers',ul('A pointer stores an address; dereferencing it designates the pointed-to object. Pointer-object width and int width depend on the implementation.','For int a=10; int *b=&amp;a: a and *b are 10; b stores a’s address.','For int **c=&amp;b, *c is b and **c designates a.','Multiplying two pointer values is invalid; multiplying two dereferenced ints can be valid.'))
X('Pointer expressions for a=10','Let a be at model address 1000 and b=&a. Evaluate a,b,*b,a**b,a*b.','a=10; b=model address 1000; *b=10; a**b parses as a * (*b)=100; a*b is invalid.','Spaces and types distinguish multiplication from unary dereference. Print real object pointers with %p and a void * conversion.')
X('A double indirection','int a=10; int *b=&a; int **c=&b. Find **c.','10','c→b→a.')
X('Reassigning local pointer parameters','Find i,j after fun(&i,&j).','5,3','a=b makes both local pointers designate j. Then *b=5 changes j to 5, and *a=3 changes the same j to 3. i remains 5.',src='''void fun(int *a,int *b) { a=b; *b=5; *a=3; }
/* main */ int i=5,j=6;
fun(&i,&j); printf("%d %d",i,j);''')

P(32,'Aliasing through pointer parameters',note('C passes every parameter by value. A copied pointer still gives access to its live target; a copied ordinary int does not alias the caller’s int. Unary dereference binds more tightly than addition.'))
X('int, int *, and int ** refer to one caller value','c=4,b=&c,a=&b. Find f(c,b,a).','19','**ppz changes c to 5, so z=5. *py adds 2 to c, so y=7. x is a separate copy of 4 and becomes 7. Return 7+7+5.',src='''int f(int x,int *py,int **ppz) {
    int y,z; **ppz+=1; z=**ppz;
    *py+=2; y=*py; x+=3; return x+y+z;
}''')
X('Redirect a caller pointer through q','Find a,b at the end.','20,30','*p=20 first changes a. f(a,&b) sets b to 20. *q=&b then redirects p to b; *p=30 changes b.',src='''void f(int x,int *p) { *p=x; x=10; }
/* main */ int a=5,b=6;
int *p=&a, **q;
*p=20; q=&p; f(a,&b); *q=&b; *p=30;
printf("%d %d",a,b);''')

P(33,'Recursive array processing and indexing',ul('In modern C, specify function return types; the page’s implicit-int rule describes obsolete pre-C99 practice.','Subscript identity: a[i] = *(a+i) = *(i+a) = i[a].','For a true 2D array, a[i][j] = *(a[i]+j) = *(*(a+i)+j), with valid indices required at each level.'))
X('Recursive alternating operations by parity','Evaluate f(a,6) for a={12,7,13,4,11,6}.','15','Unwind from the end: 6; 11−6=5; 4+5=9; 13−9=4; 7−4=3; 12+3=15.',src='''int f(int *a,int n) {
    if(n<=0) return 0;
    if(*a%2==0) return *a+f(a+1,n-1);
    return *a-f(a+1,n-1);
}''')

P(34,'Array pointer strides and string formats',ul('For six 2-byte ints starting at 1000, a+1 has model address 1002; &amp;a+1 has model address 1012. The second points one past the entire array.','The stride comes from the pointed-to type, not from the width of a pointer object.','For a pointer a to "gotohell", %s expects a pointer to a null-terminated sequence; %c expects an int character code.'))
X('Character difference in "gotohell"','Predict the source’s intended printf("%s",a+a[3]-a[1]) for a="gotohell".','Intended: gotohell. Strictly: the original pointer expression is not portable.','a[3] and a[1] are both o, so the intended net offset is 0. But (a+a[3])-a[1] forms an invalid intermediate pointer; use a+(a[3]-a[1]).')
X('Seven string-format examples','With a="gotohell", evaluate each call or classify its format mismatch.','1 literal %s: gotohell\n2 %s,a: gotohell\n3 %s,a+5: ell\n4 %s,a+8: empty string\n5 %c,*(a+3): o\n6 %c,a+5: invalid format argument\n7 %s,*(a+5): invalid format argument','Call 6 passes a pointer where int is required; call 7 passes a promoted char where char * is required. Neither mismatch has a defined output.')

P(35,'String offsets and reversing into an array',ul('For %s, printf reads until a null character. On success printf returns the number of characters written, excluding the terminator; errors return a negative value.','Array contents not explicitly initialized are not generally zero. A terminator written at a[0], however, is sufficient for printing an empty string.'))
X('Character difference in "gatehell"','Find the intended suffix for a="gatehell" in printf("%s",a+a[3]-a[1]).','hell','ASCII e−a=4. Use a+(a[3]-a[1]) to obtain the intended suffix without the invalid intermediate pointer created by the original grouping.')
X('An off-by-one reverse loop','What does this print?', 'An empty string: no visible characters.','strlen("string")=6, so a[0]=b[6] stores the null terminator. printf stops immediately; the remaining loop copies g,n,i,r,t into later slots.',src='''char a[10];
char *b="string";
int length=(int)strlen(b);
for(int i=0;i<length;i++) a[i]=b[length-i];
printf("%s",a);''')

P(36,'Input through a pointer and string comparisons',ul('scanf("%d",b) writes an int through the supplied int pointer; when b=&amp;a it changes a. Always check scanf’s result before relying on the input.','Comparing separate character-array addresses does not compare their contents. Use strcmp for string equality.','a=b is invalid for array objects. *a=*b is an assignment to one character, not a string comparison.'))
X('Input plus 30','a=20,b=&a; scanf("%d",b); printf("%d",a+30). What prints after successful input x?','x+30','scanf writes into a through b; the original value 20 is replaced.')
X('Two arrays containing "hello"','char a[]="hello",b[]="hello"; if(a==b) print("hi"); else print("bye").','bye','They are distinct arrays. *a==*b compares their first characters and is true; a=b is invalid; (*a=*b) assigns h and its nonzero value makes the condition true.')
X('Move a format pointer, then move back','Predict the output.','300 followed by a newline','The increments move a two characters into the same literal; a−2 recovers its starting address.',src='''char *a="%d\n";
++a; ++a;
printf(a-2,300);''')

P(37,'Arrays of pointers: c++, *c++ and *++*c',note('Keep three levels separate: the pointer c, an entry in pointer array b, and an integer in a. Prefix and postfix operators group differently.')+lab('pointer','Step through the pointer-array example'))
X('Three stages of pointer-array movement','Give the triple (c−b,*c−a,**c) after each numbered operation.','After c++: (1,3,40)\nAfter *c++: (2,4,50)\nAfter *++*c: (2,5,60)','*c++ means *(c++); it advances c, and its dereferenced result is discarded. *++*c means *(++(*c)); it advances the pointer stored in b[2]. Use %td for pointer differences.',src='''int a[6]={10,20,30,40,50,60};
int *b[6]={a+2,a+3,a+4,a,a+1,a+5};
int **c=b;
c++;
/* print c-b, *c-a, **c */
*c++;
/* print the same triple */
*++*c;
/* print the same triple */''')

P(38,'Pointer-array trace: explanation continued',ul('After the first stage c points to b[1], whose value is a+3.','After the second stage c points to b[2], whose value remains a+4. The operation discarded the old *c.','At the third stage ++(*c) changes b[2] from a+4 to a+5, so **c is 60.','Pointer subtraction gives an index difference when both pointers belong to the same array (or its one-past position). It is not an unrestricted subtraction of unrelated addresses.')+table(['Operation','c−b','*c−a','**c'],[['c++',1,3,40],['*c++',2,4,50],['*++*c',2,5,60]])+correction('Postfix ++ has higher precedence than unary *. Prefix ++ and unary * share a precedence level and group right to left. The source’s blanket statement that * and every ++ have equal priority is too broad.'))

P(39,'A floating-point pointer-array trace',note('The element size changes byte strides but not index differences. The first operation changes a pointer entry; the next operations change float values.'))
X('Three float-pointer updates','For each print, give (b−a,*b−c,**b).','(1,2,70); (1,2,71); (1,2,71)','*++*++b first advances b to a[1], then advances that entry’s pointer from c+1 to c+2. ++**b changes c[2] from 70 to 71. ++**(b+2) changes c[0] from 60 to 61, leaving the current **b equal to 71.',src='''float c[]={60,20,70,40,10,50};
float *a[]={c+3,c+1,c+2,c,c+4,c+5};
float **b=a;
*++*++b;  /* print b-a, *b-c, **b */
++**b;    /* print again */
++**(b+2);/* print again */''')

P(40,'Legal pointer arithmetic',table(['Operation','Meaning / constraint'],[['p+k, p−k','k must be an integer; remain in the same array or its one-past position.'],['p−q','Same-array element-index difference of type ptrdiff_t.'],['p+q, p*q, p/q','Invalid pointer operand combinations.'],['p+2.5','Invalid: pointer arithmetic needs an integer offset.']])+note('If p₁≥p₂ within the same array, p₁−p₂ counts the number of element steps between them. It may be negative in the other direction. A one-past pointer may be formed but not dereferenced.'))
X('Pointer-distance rule','For p₂=&a[2] and p₁=&a[7], what are p₁−p₂ and p₂−p₁?','5; −5','The result counts elements, regardless of the element width.')

P(41,'Triple pointers and arrays of strings',note('A pointer to a string literal may be redirected; the literal’s characters must not be modified. The source example increments entries of pointer arrays and reads characters, rather than writing literal contents.'))
X('Trace three levels of string pointers','Predict the three outputs, treating each print as a separate statement.','upid; achi; w','After ++*++c, c=b+1 and b[1]=a+3. The first print increments b[1] to a+4 and prints "stupid"+2. The second increments a[3] to "hachi" and prints one character later. The third increments a[4] to "tupid", dereferences t, then adds 3 to produce w.',src='''char *a[]={"papa","break","chacha","chachi","stupid","bacha"};
char **b[]={a+1,a+2,a+4,a+3,a,a+5};
char ***c=b;
++*++c;
printf("%s",*++*c+2);
printf("%s",++**(c+2)+1);
printf("%c",*++**c+3);''')

P(42,'2D-array expressions and their types',ul('For int a[5][3], a ordinarily converts to a pointer to a three-int row; *a converts to a pointer to an int.','With the source’s 2-byte ints and base 1000: a+1 is 1006, a+3 is 1018, and *(a+3)+1 has address 1020. Dereferencing that last pointer yields a[3][1]=110.','Do not infer validity merely because an address calculation lands inside a larger allocation: row subarrays have their own bounds.'))
X('The source’s four 2D expression groups','For a[5][3]={10,20,…,150}, base=1000, width=2, examine the four groups continued on the next page.','Group 1 intended: 1022,1010,72.\nGroup 2 intended: 1034,45.\nGroup 3 intended: 1032,120.\nGroup 4 intended address-equality result: 1.','The raw groups contain out-of-row/one-past dereferences and incompatible pointer comparisons, so these are lecture arithmetic answers, not a guarantee that the original C program is valid. The next page classifies each group.',src='''/* group 1 */ a[3]+2, *a+5, *a[2]+2
/* group 2 */ *(a+5)+2, *(*a+3)+5
/* group 3 */ *((a+2)+3)+1, *(a[3]+2)
/* group 4 */ (a[0]==a) && (*a==a[0])''')

P(43,'2D expression solutions continued',table(['Source expression','Lecture calculation','C validity'],[['a[3]+2','1022','Valid pointer to a[3][2].'],['*a+5','1010','Crosses the first row’s permitted range.'],['*a[2]+2','70+2=72','Valid integer expression.'],['*(a+5)+2','1030+4=1034','Dereferences a one-past row pointer.'],['*(*a+3)+5','40+5=45','Dereferences one-past the first row.'],['*((a+2)+3)+1','1030+2=1032','Again dereferences a one-past row pointer.'],['*(a[3]+2)','120','Valid access to a[3][2].'],['a[0]==a','Both point at the same start','Types int * and int (*)[3] are incompatible in this comparison. Cast to void * to compare their starting addresses explicitly.']])+note('The source also traces (a+3)+1 to the next row, then adds one int to reach a[4][1]=140. The valid expression is *(*(a+4)+1).'))

P(44,'3D pointer-expression exercises',ul('For int a[5][3][4], a steps by 12 ints; *a steps by 4 ints; **a steps by one int.','The source uses base 1000 and 2-byte ints. Track the type at every dereference.','The array is uninitialized in this example: even an in-bounds value read has no initialized result to predict.'))
X('Four expressions on a 5×3×4 array','Explain the following source expressions.','1: *a[3]+2 has model address 1076.\n2: *(*a+3)+5 intends 1034 but dereferences a one-past row.\n3: *((a+2)+3)+10 intends 1200 but dereferences the one-past whole-array position.\n4: *(**a+5)+10 has no defined value; it crosses the first row and reads uninitialized storage.','For expression 1: skip 3 planes (3×3×4×2=72 bytes), select their first row, then add 2 ints (4 bytes). The source has crossed-out intermediate arithmetic; keep the type-based result.',src='''int a[5][3][4];
/* 1 */ *a[3]+2
/* 2 */ *(*a+3)+5
/* 3 */ *((a+2)+3)+10
/* 4 */ *(**a+5)+10''')

P(45,'Jagged arrays and writable pointer entries',ul('A pointer array can refer to arrays of unequal lengths; store the lengths separately when iterating.','A real 2D array has fixed-size row objects that cannot be assigned new addresses. Entries of an array of pointers are assignable.'))
X('Rows of unequal lengths','a={10,20,30}; b[7]={40,50,60,70,80,90}; c={100}; d={110,120,130,140,150}; e={a,b,c,d}. Find *(*(e+3)+2).','130','e[3] points to d, so e[3][2]=d[2]. The omitted final initializer of b[7] is zero.',src='''int a[3]={10,20,30};
int b[7]={40,50,60,70,80,90};
int c[]={100},d[5]={110,120,130,140,150};
int *e[]={a,b,c,d};''')
X('Which assignment is invalid?','int a[10][5]; int *b[10]; classify A a[5][3]=data; B a[5]=address; C b[5]=address; D b[5][3]=data.','B violates array assignment constraints. A is a scalar assignment. C is valid for a compatible pointer. D requires b[5] to point to enough live ints.','As declared without initialization, b[5] is indeterminate: evaluating D at that moment is undefined. “No compile error” is not the same as safe execution.',choices=['A','B','C','D'])

P(46,'Structures and structure pointers',ul('A structure groups members with separate storage. Use obj.member directly and ptr-&gt;member through a pointer; (*ptr).member is equivalent.','The source’s int=2,float=4,char=1 calculation gives 7 member bytes; actual sizeof(struct node) may be larger due to alignment and padding.','Use %p with (void *)&amp;object for a real object’s address, not %d.'))
X('Access a structure directly and indirectly','For d={10,20.5,\'g\'} and e=&d, find d.b,(*e).c,(*e).b; identify the model addresses.','20.5; g; 20.5. In the diagram &d and e both refer to model address 1000.','e is a separate pointer object; dereferencing it designates d.',src='''struct node { int a; float b; char c; };
struct node d={10,20.5f,'g'};
struct node *e=&d;''')

P(47,'Nested structures',note('Access chains follow containment: g.e.b means member b of the nested structure e in g. Through a pointer h=&amp;g, write h-&gt;e.b or (*h).e.b.'))
X('Nested structure initializer','For g={10.5,{20,30.5,\'d\'},40.5}, find g.e.b,g.d,(*h).e.b,(*h).f with h=&g.','30.5; 10.5; 30.5; 40.5','The source’s raw member sums are 7 bytes for S1 and 4+7+4=15 for S2, but neither is a portable sizeof guarantee.',src='''struct S1 { int a; float b; char c; };
struct S2 { float d; struct S1 e; float f; };
struct S2 g={10.5f,{20,30.5f,'d'},40.5f};
struct S2 *h=&g;''')

P(48,'Structures, unions and type conversion',ul('Structure members have separate storage; union members overlap the same storage region.','An explicit cast is written by the programmer: (type)expression. Implicit conversion/coercion is supplied by the language rules.','a=c, for int a and char c, converts the char value to int. c=b, for char c and float b, also performs an implicit conversion; it is not automatically a compiler error.','Floating-to-integer conversion discards the fraction. If the integral result is outside the destination range, behavior is undefined; a cast does not make such a value safe.')+correction('A conversion from a physically wider type to a narrower type may be permitted. Legality depends on the type rules and the value, not solely on byte width.'))
X('Implicit versus explicit forms','Classify a=c; a=(int)c; c=b; c=(char)b for int a,float b,char c.','a=c and c=b use implicit conversions; the two forms containing casts request explicit conversions.','c=b may warn about narrowing, but requires no mandatory error merely for being float-to-char. The value must be representable after truncation.')

P(49,'Pointer casts and byte representation',ul('The source uses 2-byte int values 300…309, starting at 1000, in little-endian order. 300=0x012C is stored as bytes 2C then 01.','int *b=a reads int elements; unsigned char *c=(unsigned char *)a may inspect the object representation one byte at a time.','void *e=a can hold an object pointer; standard C does not define *e as a readable void object or e+1 arithmetic.','Casting an int-array pointer to float * does not make float dereferences valid: alignment and effective-type rules still apply.')+lab('bytes','Inspect the source’s little-endian 300'))
X('Different pointer views of int 300','Use the source model: int width=2, float width=4, base=1000. Explain b,b+1,*b,c,c+1,*c,d,d+1 and e.','b=1000, b+1=1002, *b=300. c=1000,c+1=1001,*c=44 in an unsigned-byte view. A float-pointer byte-stride illustration gives d+1 at 1004; dereferencing d as float is not justified. e holds the same initial object address.','A pointer cast changes the pointer type, not the original stored bytes. Widths and endianness are explicitly supplied teaching assumptions.')

P(50,'Reading through a void pointer',note('Convert the generic object pointer to an appropriate pointer type before accessing its target. In C, assignment from void * to an object-pointer type is implicit; writing a cast is optional. Byte inspection through unsigned char * is the general object-representation tool.'))
X('One byte at a time from void *','Given void *e=a for the previous int array, show a valid way to obtain a byte view.','unsigned char *c=e; then c[0] reads the first representation byte.','An explicit (unsigned char *)e cast is also permitted. Directly reading *e or doing e+1 is not standard C.',src='''void *e=a;
unsigned char *c=e;
printf("%u",(unsigned)c[0]);''')

node_definition='''typedef struct Node {
    int data;
    struct Node *next;
} Node;'''
P(51,'Linked lists: creating and returning a list',ul('A singly linked node contains data and a pointer to the next node; the final next is NULL. A head pointer identifies the first node.','The diagram is 10→20→30→40→50→NULL, with model addresses 1000,2000,…,5000.','Use a helper with an appropriate return type, not a pointer-returning main. A returned list must outlive the helper; the corrected static example below retains its nodes.')+code(node_definition)+lab('list','Explore links, reverse, insert and delete'))
X('Create the five-node list and return its head','Recreate the diagram without returning pointers to expired automatic nodes.','Head data=10; head->next data=20; the last node contains 50.','The source links local nodes a…e. The helper below gives them static duration so the returned head remains valid. For a resizable independently owned list, allocate nodes dynamically instead.',src='''Node *create_demo(void) {
    static Node a={10,NULL},b={20,NULL},c={30,NULL};
    static Node d={40,NULL},e={50,NULL};
    a.next=&b; b.next=&c; c.next=&d; d.next=&e;
    e.next=NULL;
    return &a;
}''')

P(52,'Find the second-last node',note('A list with fewer than two nodes has no second-last node. Check that case before dereferencing next->next. A traversal is O(n); auxiliary storage is O(1).'))
X('Second-last by looking two links ahead','Return the second-last node, or NULL if it does not exist.','For 10→20→30→40→50, return the node containing 40.','This is the guarded form of the source’s first method.',src='''Node *second_last(Node *s) {
    if(!s || !s->next) return NULL;
    while(s->next->next) s=s->next;
    return s;
}''')
X('Second-last using a previous pointer','Give the alternate previous/current method.','Retain the previous node while current advances to the last.','For an empty or one-node list, previous stays NULL.',src='''Node *second_last_previous(Node *s) {
    Node *previous=NULL;
    while(s && s->next) { previous=s; s=s->next; }
    return previous;
}''')

P(53,'Search a linked list and trace a cycle',note('Search tests the current node before advancing. Include the last node; return NULL for an empty list or a missing value. To display a returned address, use printf("%p",(void *)p).'))
X('Return the address of the first node containing x','Write the source’s Find_x routine.','O(n) worst-case time, O(1) extra space; returns the first match.','The loop condition is s!=NULL, not merely s->next!=NULL, so the final node is included.',src='''Node *find_x(Node *s,int x) {
    while(s) {
        if(s->data==x) return s;
        s=s->next;
    }
    return NULL;
}''')
X('Long next-chain pointer trace','Initially a→b→c→d→e→f→g→h→NULL and s=a. Set p five links from s; set the third next link from p to the third node after s (h.next=d). Follow ten next links from p to update s, six from s to update p, and five more from p before reading data.','g','The edit creates the five-node cycle d→e→f→g→h→d. Initially p=f; ten links returns to f so s=f; six links gives p=g; another five links returns to g. This restates the source’s repeated l=next notation as explicit hop counts.')

P(54,'Insert a node at the end',ul('Allocate a new node, check allocation failure, initialize its data and NULL next, then link it.','If the list is empty, the new node becomes the head. Otherwise traverse to the tail and set tail->next.','With only a head pointer, append takes O(n) worst case. Keeping a tail pointer permits O(1) appends.')+note('All code that uses malloc/free needs &lt;stdlib.h&gt;. Size an allocation with sizeof *pointer; actual node size can include padding.'))
X('Append x and return the head','Complete the end-insertion algorithm, including empty lists and allocation failure.','Return the new head; on allocation failure the existing list is unchanged.','The caller must assign head=append(head,x) to retain a new head for an initially empty list.',src='''Node *append(Node *head,int x) {
    Node *p=malloc(sizeof *p);
    if(!p) return head;
    p->data=x; p->next=NULL;
    if(!head) return p;
    Node *tail=head;
    while(tail->next) tail=tail->next;
    tail->next=p;
    return head;
}''')

P(55,'Insert x before the first node containing y',note('Handle insertion at the head as well as in the middle. Find y before allocating, or free the unused new node if y is absent. The algorithm below uses a pointer to the link being updated to cover both cases.'))
X('Insert-before-y program','Insert a node containing x before the first matching y; leave the list unchanged if y is absent.','O(n) search, O(1) link update; the first matching node is used.','Node **link points to either the head variable or a previous node’s next field. The source’s previous/current approach performs the same update.',src='''Node *insert_before(Node *head,int x,int y) {
    Node **link=&head;
    while(*link && (*link)->data!=y) link=&(*link)->next;
    if(!*link) return head;
    Node *p=malloc(sizeof *p);
    if(!p) return head;
    p->data=x; p->next=*link; *link=p;
    return head;
}''')

P(56,'Move the last node to the first position',note('No allocation or copying is needed: detach the last node, link it before the old head, and return the new head. Empty and single-node lists remain unchanged.'))
X('Last-to-first program','Transform a→b→c→d into d→a→b→c.','O(n) time, O(1) extra space.','Track the previous node while reaching the tail; update both the old tail’s next and the new tail’s NULL link.',src='''Node *last_to_first(Node *head) {
    if(!head || !head->next) return head;
    Node *previous=NULL,*last=head;
    while(last->next) { previous=last; last=last->next; }
    previous->next=NULL;
    last->next=head;
    return last;
}''')

P(57,'Delete the last node and avoid memory leaks',ul('For an empty list return NULL. For a single dynamically allocated node, free it and return NULL.','Otherwise find the last node and its predecessor, unlink the last, then free it.','Setting the only pointer to NULL before freeing the allocation loses it and leaks memory. free(NULL) itself is harmless but cannot release the lost object.','A pointer left referring to an expired target is dangling. Nulling one pointer does not fix every alias.')+correction('Only free nodes allocated by a compatible allocation function. The static five-node demonstration on p. 51 is for link illustration and must not be passed to deletion functions that free nodes.'))
X('Delete-from-last program','Remove and deallocate the final node, returning the head.','O(n) time, O(1) auxiliary space.','The single-node branch must free the allocation too; simply setting head=NULL would leak it.',src='''Node *delete_last(Node *head) {
    if(!head) return NULL;
    if(!head->next) { free(head); return NULL; }
    Node *previous=head,*last=head->next;
    while(last->next) { previous=last; last=last->next; }
    previous->next=NULL;
    free(last);
    return head;
}''')
X('Swap free and NULL assignment','Why is p->next=NULL; s=NULL; free(s); wrong if s was the only pointer to the removed allocated node?','It leaks the removed node.','The pointer needed by free has been discarded. Save the allocation pointer until after free.')

P(58,'Delete the first node containing x',note('The first match may be the head, an interior node, or the tail. If x is absent, keep the original list. Unlink the node before freeing it and do not read it afterward.'))
X('Delete-by-value program','Delete only the first node whose data equals x.','O(n) worst-case search; O(1) unlinking.','The link-pointer technique covers the source’s separate empty, singleton, first-node and middle-node cases.',src='''Node *delete_x(Node *head,int x) {
    Node **link=&head;
    while(*link && (*link)->data!=x) link=&(*link)->next;
    if(*link) {
        Node *victim=*link;
        *link=victim->next;
        free(victim);
    }
    return head;
}''')

P(59,'Reverse a singly linked list',ul('Reverse by repeatedly removing the first node of the old list and placing it at the front of the new list: O(n).','Repeatedly finding and moving the last node costs O(n²) when only the head is maintained.','The standard previous/current/next algorithm reverses each link once: O(n) time and O(1) space.')+lab('reverse','Reverse links one step at a time'))
X('Three-pointer reversal','Reverse a→b→c→d→e→f without allocating nodes.','f→e→d→c→b→a→NULL','Save the next link before overwriting it, then advance both the previous and current pointers.',src='''Node *reverse(Node *head) {
    Node *previous=NULL;
    while(head) {
        Node *next=head->next;
        head->next=previous;
        previous=head;
        head=next;
    }
    return previous;
}''')

P(60,'Find the middle node',ul('Two-pass method: count n nodes, then advance (n−1)/2 links from the head to return the lower middle. Total work Θ(n).','One-pass method: advance slow by one and fast by two. Choose the stopping condition to define which middle is returned when n is even.','The source’s three-link guard returns the lower of the two middle nodes; the common while(fast && fast->next) variant returns the upper middle.'))
X('Middle by counting','Write the two-pass lower-middle routine.','For seven nodes, return the fourth; for six nodes, return the third.','Guard the empty list to avoid subtracting from a zero unsigned length.',src='''Node *middle_count(Node *head) {
    if(!head) return NULL;
    size_t n=0;
    for(Node *p=head;p;p=p->next) n++;
    for(size_t i=0;i<(n-1)/2;i++) head=head->next;
    return head;
}''')
X('Middle by slow and fast pointers','Write the one-pass lower-middle routine.','O(n) time, O(1) space.','The additional fast->next->next guard preserves the lower-middle convention needed when splitting a two-node list.',src='''Node *middle(Node *head) {
    if(!head) return NULL;
    Node *slow=head,*fast=head;
    while(fast->next && fast->next->next) {
        slow=slow->next; fast=fast->next->next;
    }
    return slow;
}''')

P(61,'Binary search on a sorted linked list',ul('Binary search can reduce value comparisons to O(log n), but finding each middle requires walking links.','The recurrence T(n)=T(n/2)+Θ(n) sums to Θ(n), not Θ(log n), for a singly linked list with repeated middle scans.','The source’s p->next=NULL edit destructively cuts the list. A safer search uses an exclusive end pointer and leaves all links intact.'))
X('Nondestructive linked-list binary search','Find x in the sorted half-open list interval [first,end).','Return a matching node or NULL; O(n) pointer traversal in the worst case.','The interval must shrink; exclude the tested middle when taking the right half.',src='''Node *binary_search_list(Node *first,Node *end,int x) {
    while(first!=end) {
        Node *slow=first,*fast=first;
        while(fast!=end && fast->next!=end) {
            slow=slow->next;
            fast=fast->next->next;
        }
        if(slow->data==x) return slow;
        if(x<slow->data) end=slow;
        else first=slow->next;
    }
    return NULL;
} /* call with end=NULL */''')

P(62,'Merge two sorted linked lists',ul('Compare the two heads, link the smaller node to the output tail, and advance that list.','Once a list is empty, attach the other list’s remaining suffix in one link update.','Worst-case time Θ(m+n). If attaching a complete remaining suffix costs one link write, the best comparison count is min(m,n), including zero when an input is empty.','Reuse the nodes instead of copying data; an iterative merge needs O(1) auxiliary storage.'))
X('Merge the source lists','L1=10→20→30→40; L2=11→21→31→41→50→60. Find the result and implement the merge.','10→11→20→21→30→31→40→41→50→60','Use <= to take equal values from the first input first, preserving stability.',src='''Node *merge(Node *a,Node *b) {
    Node dummy={0,NULL},*tail=&dummy;
    while(a && b) {
        if(a->data<=b->data) { tail->next=a; a=a->next; }
        else { tail->next=b; b=b->next; }
        tail=tail->next;
    }
    tail->next=a?a:b;
    return dummy.next;
}''')

P(63,'Merge sort on linked lists',note('Find the lower middle, split after it, sort both halves, and merge. T(n)=2T(n/2)+Θ(n)=Θ(n log n). No extra array of nodes is required, but top-down recursion still uses O(log n) call-stack space.'))
X('Linked-list merge-sort program','Implement the source’s split-sort-merge outline.','Stable Θ(n log n) sorting, reusing existing nodes.','The lower-middle convention ensures the left half of a two-node list has one node. An iterative bottom-up merge sort can additionally avoid the recursion stack.',src='''Node *merge_sort(Node *head) {
    if(!head || !head->next) return head;
    Node *mid=middle(head),*right=mid->next;
    mid->next=NULL;
    Node *a=merge_sort(head),*b=merge_sort(right);
    return merge(a,b);
}''')
H(correction('The source calls recursive list merge sort “in-place” because nodes are relinked. Under a strict O(1)-auxiliary-space definition the recursion stack must also be counted. Arrays and lists both admit Θ(n log n) merge sort; no universal performance ranking follows from asymptotic notation alone.'))

P(64,'Detect a cycle in a linked list',ul('Visited-mark method: mark each node on arrival; revisiting a marked node detects a cycle. Extra fields or a visited set require space and may modify the representation.','Floyd’s method: slow moves one link, fast moves two. Compare them only after advancing; otherwise both initially equal the head.','If fast or fast->next becomes NULL, the list is acyclic. If they meet, a cycle exists. Time O(n), extra space O(1).')+lab('cycle','Watch slow and fast meet in the source cycle'))
X('Cycle a…j with j.next=f','Trace Floyd’s method from a.','After steps 1…5: (b,c), (c,e), (d,g), (e,i), (f,f). A cycle is detected at f.','The source diagram has a five-node stem a…e and a five-node cycle f…j.',src='''int has_cycle(Node *head) {
    Node *slow=head,*fast=head;
    while(fast && fast->next) {
        slow=slow->next; fast=fast->next->next;
        if(slow==fast) return 1;
    }
    return 0;
}''')
