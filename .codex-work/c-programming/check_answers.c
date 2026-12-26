#include <stdio.h>
#include <stdlib.h>

static void zeros(void) {
    static int i=4;
    if (--i) { zeros(); printf("%d",i); }
}
static int gate2004(int n) {
    static int i=1;
    if(n>=5) return n;
    n+=i; i++; return gate2004(n);
}
static int gate2007(int n) {
    static int r=0;
    if(n<=0) return 1;
    if(n>3) { r=n; return gate2007(n-2)+2; }
    return gate2007(n-1)+r;
}
int main(void) {
    unsigned int a=1000; int b=-1;
    printf("mixed=%s\n",a>b?"BIG":"SMALL");
    int j=2,count=0;
    for(int i=0;j>=0,i<=5;i++) {j--;count++;}
    printf("comma=%d\n",count);
    printf("zeros=");zeros();puts("");
    printf("gate2004=%d\n",gate2004(1));
    printf("gate2007=%d\n",gate2007(5));
    int i,k=0,prints=0;
    j=2*3/4+2.0/5+8/5;
    k-=--j;
    for(i=0;i<5;i++) {
        switch(i+k) {
        case 1:
        case 2: prints++;
        case 3: prints++;
        default: prints++;
        }
    }
    printf("switch=%d\n",prints);
    int x=7,y=10,z=5,result=0;
    result=++y-10||z-5&&x++;
    result+=y++-11||z++-5&&x++;
    result+=y+1>11&&(z++>=6||x++);
    printf("logical=%d,%d,%d,%d\n",result,x,y,z);
    int ai[]={1,2,4,8};
    int *bp=ai+2;
    int *cp=bp--+1;
    printf("pointer=%d,%d\n",*bp,*cp);
    char data='a';char *ptr=&data;
    printf("increment=%c\n",++*ptr++);
    struct Student {int x;} s[2]={{10},{1}};
    struct Student *m=s;
    printf("struct=");
    printf("%d,",m->x++);printf("%d,",m->x);
    printf("%d,",m++->x);printf("%d,",m->x);
    printf("%d,",++m->x);printf("%d\n",m->x);
    return 0;
}
