#include <stdio.h>
int op_fn(int a, int b) {
    int m;
    if (a > b) {
        m = a;
    } else {
        m = b;
    }
    return m;
}
int main(void) { printf("%d\n", op_fn(12, 19)); return 0; }
