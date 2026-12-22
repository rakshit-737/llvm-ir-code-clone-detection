#include <stdio.h>
int op_fn(int a, int b) {
    int p = a * b;
    return p;
}
int main(void) { printf("%d\n", op_fn(6, 7)); return 0; }
