#include <stdio.h>
int op_fn(int x, int y)
{
    int total;
    total = y + x;
    return total;
}
int main(void) { printf("%d\n", op_fn(13, 9)); return 0; }
