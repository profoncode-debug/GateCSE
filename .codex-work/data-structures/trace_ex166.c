#include <stdio.h>
void A(int n) {
    if(n<=1) return;
    A(n-2); printf("%d ",n); A(n-1);
}
int main(void){A(5);return 0;}