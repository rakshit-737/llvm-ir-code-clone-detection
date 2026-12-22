#include <stdio.h>
int op_fn(int x, int y) {
    return (y != 0) ? (x % y) : 0;
}
int main(void) { printf("%d\n", op_fn(17, 4)); return 0; }
