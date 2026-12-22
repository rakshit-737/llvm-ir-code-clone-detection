#include <stdio.h>
int op_fn(int a, int b) {
    int d = a - b;
    return d;
}
int main(void) { printf("%d\n", op_fn(20, 6)); return 0; }
