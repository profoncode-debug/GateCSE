#include <stdio.h>
int main(void){ extern int i; printf("%d",i); int i=50; }
int i=100;