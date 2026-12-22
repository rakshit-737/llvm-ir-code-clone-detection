#include <stdio.h>

/*
 * P4: Multiplication (Type-2 Clone of P3)
 * Same functionality with renamed identifiers, swapped commutative
 * operand order, separate declaration/assignment, and different formatting.
 */
int compute_product(int lhs, int rhs)
{
    int total_prod;
    total_prod = rhs * lhs;
    return total_prod;
}

int main(void)
{
    int alpha = 12;
    int beta = 5;
    int output;

    output = compute_product(alpha, beta);
    printf("Result = %d\n", output);

    return 0;
}
