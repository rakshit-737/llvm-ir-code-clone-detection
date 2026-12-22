#include <stdio.h>
int op_fn(int x, int y) {
    int smallest = x;
    if (y < smallest) {
        smallest = y;
    }
    return smallest;
}
int main(void) { printf("%d\n", op_fn(25, 11)); return 0; }
