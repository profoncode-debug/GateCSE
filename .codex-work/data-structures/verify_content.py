from pathlib import Path
import re,subprocess
import content as c
import content_65_80 as bt
import content_81_96,content_97_112,content_113_131

W=Path(__file__).resolve().parent
by_title={e['title']:e for e in c.examples}

def compiled(name,source):
    file=W/(name+'.c');exe=W/(name+'.exe')
    file.write_text(source,encoding='utf-8')
    subprocess.run(['C:/MinGW/bin/gcc.exe','-std=c11','-Wall','-Wextra','-Werror',str(file),'-o',str(exe)],check=True,capture_output=True,text=True)
    return subprocess.run([str(exe)],check=True,capture_output=True,text=True).stdout.strip()

for title in ['First recursion-output example','Second recursion-output example','Mutually recursive A and B']:
    ex=by_title[title]
    got=compiled('trace_'+ex['id'],'#include <stdio.h>\n'+ex['code']+'\nint main(void){A(5);return 0;}')
    print(title,got,'MATCH' if got.split()==ex['answer'].split() else 'MISMATCH')

for i in range(1,4):
    ex=by_title['Prefix example '+str(i)]
    prefix=ex['prompt'].removeprefix('Convert ').removesuffix(' to postfix and infix.').removesuffix('.')
    tokens=iter(prefix.split())
    def parse():
        t=next(tokens)
        if t in '+-*/^':
            left=parse();right=parse()
            return left+' '+right+' '+t
        return t
    got=parse()
    assert next(tokens,None) is None
    expected=ex['answer'].split('\n')[0].removeprefix('Postfix: ')
    assert got==expected,(i,got,expected)
print('All three prefix conversions match')

names=['second_last','second_last_previous','find_x','append','insert_before','last_to_first','delete_last','delete_x','reverse','middle_count','middle','binary_search_list','merge','merge_sort','has_cycle','linked_push','linked_pop','linked_enqueue','linked_dequeue','leaves','nonleaves','nodes','height','strict_tree','mirror','equal_trees']
snippets=[]
for ex in c.examples:
    if any(re.search(r'\b'+n+r'\s*\(',ex['code']) and re.search(r'\b'+n+r'\s*\([^)]*\)\s*\{',ex['code']) for n in names):
        snippets.append(ex['code'])
source='#include <stdio.h>\n#include <stdlib.h>\n#include <assert.h>\n'+c.node_definition+'\n'+bt.bt_definition+'\n'+'\n'.join(snippets)+r'''
void clear(Node *p){while(p){Node *next=p->next;free(p);p=next;}}
void values(Node *p,const int *a,size_t n){for(size_t i=0;i<n;i++){assert(p&&p->data==a[i]);p=p->next;}assert(!p);}
int main(void){
  Node *p=NULL;assert(!second_last(p)&&!second_last_previous(p)&&!middle(p)&&!middle_count(p));
  assert(!has_cycle(p)&&!binary_search_list(p,NULL,7));
  p=append(p,10);assert(!second_last(p));assert(middle(p)==p);p=delete_last(p);assert(!p);
  p=insert_before(p,5,10);assert(!p);
  for(int x=10;x<=50;x+=10)p=append(p,x);
  assert(second_last(p)->data==40&&second_last_previous(p)->data==40);
  assert(middle(p)->data==30&&middle_count(p)->data==30);
  assert(find_x(p,50)&&!find_x(p,99));
  p=insert_before(p,5,10);p=insert_before(p,25,30);p=insert_before(p,99,999);
  int a[]={5,10,20,25,30,40,50};values(p,a,7);
  p=delete_x(p,5);p=delete_x(p,25);p=delete_x(p,50);p=delete_x(p,999);
  int b[]={10,20,30,40};values(p,b,4);assert(middle(p)->data==20&&middle_count(p)->data==20);
  p=last_to_first(p);int d[]={40,10,20,30};values(p,d,4);
  p=reverse(p);int e[]={30,20,10,40};values(p,e,4);
  p=append(p,20);p=merge_sort(p);int f[]={10,20,20,30,40};values(p,f,5);
  for(int x=0;x<=50;x++){Node *found=binary_search_list(p,NULL,x);assert(!!found==(x==10||x==20||x==30||x==40));}
  values(p,f,5);Node *tail=p;while(tail->next)tail=tail->next;tail->next=p->next;assert(has_cycle(p));tail->next=NULL;assert(!has_cycle(p));clear(p);
  p=NULL;int out=0;assert(!linked_pop(&p,&out));assert(linked_push(&p,12));assert(linked_pop(&p,&out)&&out==12&&!p);
  Node *front=NULL,*rear=NULL;assert(!linked_dequeue(&front,&rear,&out));assert(linked_enqueue(&front,&rear,7));assert(linked_enqueue(&front,&rear,8));assert(linked_dequeue(&front,&rear,&out)&&out==7);assert(linked_dequeue(&front,&rear,&out)&&out==8&&!front&&!rear);
  BTNode x={NULL,1,NULL},y={NULL,2,NULL},z={&x,3,&y};
  assert(leaves(&z)==2&&nonleaves(&z)==1&&nodes(&z)==3&&height(&z)==1&&strict_tree(&z));
  assert(nodes(NULL)==0&&leaves(NULL)==0&&height(NULL)==-1&&strict_tree(NULL));
  BTNode xx={NULL,1,NULL},yy={NULL,2,NULL},zz={&xx,3,&yy};assert(equal_trees(&z,&zz));
  mirror(&z);assert(z.left==&y&&z.right==&x&&!equal_trees(&z,&zz));mirror(&z);assert(equal_trees(&z,&zz));
  z.right=NULL;assert(!strict_tree(&z)&&!equal_trees(&z,&zz));
  puts("Linked-list empty/singleton/insertion/deletion/reverse/sort/search/cycle, linked stack/queue and binary-tree routines passed");return 0;
}'''
print(compiled('routines',source))
