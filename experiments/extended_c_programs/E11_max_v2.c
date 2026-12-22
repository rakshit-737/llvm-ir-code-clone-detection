#include <stdio.h>
int op_fn(int x, int y) {
    int best = x;
    if (y > best) {
        best = y;
    }
    return best;
}
int main(void) { printf("%d\n", op_fn(25, 11)); return 0; }
