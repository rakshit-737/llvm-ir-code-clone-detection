#include <stdio.h>
int op_fn(int p, int q) {
    return (p > q) ? (p - q) : (q - p);
}
int main(void) { printf("%d\n", op_fn(3, 11)); return 0; }
