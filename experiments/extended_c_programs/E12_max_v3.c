#include <stdio.h>
int op_fn(int first, int second) {
    return (first >= second) ? first : second;
}
int main(void) { printf("%d\n", op_fn(7, 3)); return 0; }
