#include <stdio.h>
int op_fn(int lhs, int rhs) {
    int acc = lhs;
    acc = acc + rhs;
    return acc;
}
int main(void) { printf("%d\n", op_fn(21, 7)); return 0; }
