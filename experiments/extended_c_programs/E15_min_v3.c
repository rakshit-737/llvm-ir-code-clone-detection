#include <stdio.h>
int op_fn(int left, int right) {
    return (left <= right) ? left : right;
}
int main(void) { printf("%d\n", op_fn(7, 3)); return 0; }
