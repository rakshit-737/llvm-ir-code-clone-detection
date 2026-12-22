#include <stdio.h>

/*
 * P3: Multiplication (Baseline Implementation)
 * Computes the product of two integers using a helper function.
 */
int multiply_values(int factor_a, int factor_b) {
    int product = factor_a * factor_b;
    return product;
}

int main(void) {
    int x = 7;
    int y = 9;
    int answer = multiply_values(x, y);
    printf("Product = %d\n", answer);
    return 0;
}
