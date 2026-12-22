#include <stdio.h>

/*
 * P8: Maximum of Two Integers (Type-3 Clone of P7)
 * Implements the exact same maximum functionality using an
 * initialize-then-conditionally-update structure (single if without else,
 * creating a triangle-shaped Control Flow Graph) and renamed identifiers.
 */
int get_larger(int num_a, int num_b)
{
    int best = num_a;
    if (num_b > best)
    {
        best = num_b;
    }
    return best;
}

int main(void)
{
    int p = 45;
    int q = 28;
    int highest = get_larger(p, q);
    printf("Largest = %d\n", highest);
    return 0;
}
