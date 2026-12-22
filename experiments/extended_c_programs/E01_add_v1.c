#include <stdio.h>
int op_fn(int a, int b) {
    int s = a + b;
    return s;
}
int main(void) { printf("%d\n", op_fn(10, 4)); return 0; }
