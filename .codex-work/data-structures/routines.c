#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
typedef struct Node {
    int data;
    struct Node *next;
} Node;
typedef struct BTNode {
    struct BTNode *left;
    int data;
    struct BTNode *right;
} BTNode;
Node *second_last(Node *s) {
    if(!s || !s->next) return NULL;
    while(s->next->next) s=s->next;
    return s;
}
Node *second_last_previous(Node *s) {
    Node *previous=NULL;
    while(s && s->next) { previous=s; s=s->next; }
    return previous;
}
Node *find_x(Node *s,int x) {
    while(s) {
        if(s->data==x) return s;
        s=s->next;
    }
    return NULL;
}
Node *append(Node *head,int x) {
    Node *p=malloc(sizeof *p);
    if(!p) return head;
    p->data=x; p->next=NULL;
    if(!head) return p;
    Node *tail=head;
    while(tail->next) tail=tail->next;
    tail->next=p;
    return head;
}
Node *insert_before(Node *head,int x,int y) {
    Node **link=&head;
    while(*link && (*link)->data!=y) link=&(*link)->next;
    if(!*link) return head;
    Node *p=malloc(sizeof *p);
    if(!p) return head;
    p->data=x; p->next=*link; *link=p;
    return head;
}
Node *last_to_first(Node *head) {
    if(!head || !head->next) return head;
    Node *previous=NULL,*last=head;
    while(last->next) { previous=last; last=last->next; }
    previous->next=NULL;
    last->next=head;
    return last;
}
Node *delete_last(Node *head) {
    if(!head) return NULL;
    if(!head->next) { free(head); return NULL; }
    Node *previous=head,*last=head->next;
    while(last->next) { previous=last; last=last->next; }
    previous->next=NULL;
    free(last);
    return head;
}
Node *delete_x(Node *head,int x) {
    Node **link=&head;
    while(*link && (*link)->data!=x) link=&(*link)->next;
    if(*link) {
        Node *victim=*link;
        *link=victim->next;
        free(victim);
    }
    return head;
}
Node *reverse(Node *head) {
    Node *previous=NULL;
    while(head) {
        Node *next=head->next;
        head->next=previous;
        previous=head;
        head=next;
    }
    return previous;
}
Node *middle_count(Node *head) {
    if(!head) return NULL;
    size_t n=0;
    for(Node *p=head;p;p=p->next) n++;
    for(size_t i=0;i<(n-1)/2;i++) head=head->next;
    return head;
}
Node *middle(Node *head) {
    if(!head) return NULL;
    Node *slow=head,*fast=head;
    while(fast->next && fast->next->next) {
        slow=slow->next; fast=fast->next->next;
    }
    return slow;
}
Node *binary_search_list(Node *first,Node *end,int x) {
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
} /* call with end=NULL */
Node *merge(Node *a,Node *b) {
    Node dummy={0,NULL},*tail=&dummy;
    while(a && b) {
        if(a->data<=b->data) { tail->next=a; a=a->next; }
        else { tail->next=b; b=b->next; }
        tail=tail->next;
    }
    tail->next=a?a:b;
    return dummy.next;
}
Node *merge_sort(Node *head) {
    if(!head || !head->next) return head;
    Node *mid=middle(head),*right=mid->next;
    mid->next=NULL;
    Node *a=merge_sort(head),*b=merge_sort(right);
    return merge(a,b);
}
int has_cycle(Node *head) {
    Node *slow=head,*fast=head;
    while(fast && fast->next) {
        slow=slow->next; fast=fast->next->next;
        if(slow==fast) return 1;
    }
    return 0;
}
int leaves(BTNode *r) {
    if(!r) return 0;
    if(!r->left && !r->right) return 1;
    return leaves(r->left)+leaves(r->right);
}
int nonleaves(BTNode *r) {
    if(!r || (!r->left && !r->right)) return 0;
    return 1+nonleaves(r->left)+nonleaves(r->right);
}
int nodes(BTNode *r) {
    return r?1+nodes(r->left)+nodes(r->right):0;
}
int height(BTNode *r) {
    if(!r) return -1;
    int a=height(r->left),b=height(r->right);
    return 1+(a>b?a:b);
}
int strict_tree(BTNode *r) {
    if(!r || (!r->left && !r->right)) return 1;
    if(!r->left || !r->right) return 0;
    return strict_tree(r->left) && strict_tree(r->right);
}
BTNode *mirror(BTNode *r) {
    if(!r) return NULL;
    BTNode *old_left=r->left;
    r->left=mirror(r->right);
    r->right=mirror(old_left);
    return r;
}
int equal_trees(BTNode *a,BTNode *b) {
    if(!a || !b) return a==b;
    return a->data==b->data &&
           equal_trees(a->left,b->left) &&
           equal_trees(a->right,b->right);
}
int linked_push(Node **top,int x) {
    Node *p=malloc(sizeof *p);
    if(!p) return 0;
    p->data=x; p->next=*top; *top=p; return 1;
}
int linked_pop(Node **top,int *out) {
    if(!*top) return 0;
    Node *p=*top; *out=p->data; *top=p->next;
    free(p); return 1;
}
int linked_enqueue(Node **front,Node **rear,int x) {
    Node *p=malloc(sizeof *p);
    if(!p) return 0;
    p->data=x; p->next=NULL;
    if(*rear) (*rear)->next=p;
    else *front=p;
    *rear=p; return 1;
}
int linked_dequeue(Node **front,Node **rear,int *out) {
    if(!*front) return 0;
    Node *p=*front; *out=p->data;
    *front=p->next;
    if(!*front) *rear=NULL;
    free(p); return 1;
}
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
}