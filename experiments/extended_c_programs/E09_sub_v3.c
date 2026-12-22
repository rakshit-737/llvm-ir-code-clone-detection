#include <stdio.h>
int op_fn(int minuend, int subtrahend) {
    int res = minuend;
    res = res - subtrahend;
    return res;
}
int main(void) { printf("%d\n", op_fn(15, 8)); return 0; }
