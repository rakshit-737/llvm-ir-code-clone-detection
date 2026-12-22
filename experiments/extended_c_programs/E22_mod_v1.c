#include <stdio.h>
int op_fn(int a, int b) {
    int r = 0;
    if (b != 0) {
        r = a % b;
    }
    return r;
}
int main(void) { printf("%d\n", op_fn(20, 6)); return 0; }
