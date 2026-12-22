#include <stdio.h>
int op_fn(int first, int second) {
    int out = first;
    out = out * second;
    return out;
}
int main(void) { printf("%d\n", op_fn(9, 4)); return 0; }
