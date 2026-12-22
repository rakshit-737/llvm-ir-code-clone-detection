#include <stdio.h>
int op_fn(int a, int b) {
    int diff = a - b;
    if (diff < 0) {
        diff = -diff;
    }
    return diff;
}
int main(void) { printf("%d\n", op_fn(5, 14)); return 0; }
