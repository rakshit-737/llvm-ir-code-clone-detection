#include <stdio.h>

// P6: Subtraction (Type-2 Clone of P5)
// Implements identical subtraction with renamed variables, different
// layout, and an explicit zero-initialization prior to assignment.
int find_difference(int left_operand, int right_operand)
{
    int result_val = 0;
    result_val = left_operand - right_operand;
    return result_val;
}

int main(void)
{
    int value_a = 40;
    int value_b = 17;
    int final_out = 0;

    final_out = find_difference(value_a, value_b);
    printf("Output = %d\n", final_out);

    return 0;
}
