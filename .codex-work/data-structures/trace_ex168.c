#include <stdio.h>
void B(int n);
void A(int n) {
    if(n<=1) return;
    B(n-2); printf("%d ",n); B(n-1);
}
void B(int n) {
    if(n<=1) return;
    printf("%d ",n); A(n-1);
    printf("%d ",n-1); A(n-2);
}
int main(void){A(5);return 0;}