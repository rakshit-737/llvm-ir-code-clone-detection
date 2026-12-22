#include <stdio.h>
int op_fn(int a, int b) {
    int q = 0;
    if (b != 0) {
        q = a / b;
    }
    return q;
}
int main(void) { printf("%d\n", op_fn(20, 4)); return 0; }
