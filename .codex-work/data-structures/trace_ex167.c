#include <stdio.h>
void A(int n) {
    if(n<=1) return;
    printf("%d ",n); A(n-1);
    printf("%d ",n-2); A(n-3);
    printf("%d ",n-1);
}
int main(void){A(5);return 0;}