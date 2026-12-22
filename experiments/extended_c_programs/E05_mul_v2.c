#include <stdio.h>
int op_fn(int m1, int m2)
{
    int prod;
    prod = m2 * m1;
    return prod;
}
int main(void) { printf("%d\n", op_fn(8, 5)); return 0; }
