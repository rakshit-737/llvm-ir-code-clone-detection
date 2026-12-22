#include <stdio.h>
int op_fn(int num, int den) {
    if (den == 0) {
        return 0;
    } else {
        return num / den;
    }
}
int main(void) { printf("%d\n", op_fn(27, 3)); return 0; }
