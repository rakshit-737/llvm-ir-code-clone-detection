#include <stdio.h>

/*
 * P5: Subtraction (Baseline Implementation)
 * Computes the difference between two integers (minuend - subtrahend).
 */
int subtract_values(int minuend, int subtrahend) {
    int diff = minuend - subtrahend;
    return diff;
}

int main(void) {
    int first = 25;
    int second = 11;
    int difference = subtract_values(first, second);
    printf("Difference = %d\n", difference);
    return 0;
}
