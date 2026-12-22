#include <stdio.h>
int op_fn(int num, int den) {
    if (den == 0) {
        return 0;
    } else {
        return num % den;
    }
}
int main(void) { printf("%d\n", op_fn(29, 5)); return 0; }
