#include <stdio.h>
int op_fn(int x, int y)
{
    int diff = 0;
    diff = x - y;
    return diff;
}
int main(void) { printf("%d\n", op_fn(30, 12)); return 0; }
