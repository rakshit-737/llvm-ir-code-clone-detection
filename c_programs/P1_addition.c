#include <stdio.h>

/*
 * P1: Addition (Baseline / Reference Implementation)
 * Computes the sum of two integers and prints the result.
 */
int add_numbers(int first_value, int second_value) {
    int sum = first_value + second_value;
    return sum;
}

int main(void) {
    int num1 = 18;
    int num2 = 6;
    int result = add_numbers(num1, num2);
    printf("Sum = %d\n", result);
    return 0;
}
