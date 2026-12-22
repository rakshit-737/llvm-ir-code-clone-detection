#include <stdio.h>
int op_fn(int x, int y) {
    if (x >= y) {
        return x - y;
    } else {
        return y - x;
    }
}
int main(void) { printf("%d\n", op_fn(14, 5)); return 0; }
