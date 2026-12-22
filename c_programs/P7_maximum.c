#include <stdio.h>

/*
 * P7: Maximum of Two Integers (Baseline Implementation)
 * Determines the larger integer using a full if-else branch structure
 * (diamond-shaped Control Flow Graph).
 */
int find_maximum(int first_val, int second_val) {
    int max_val;
    if (first_val > second_val) {
        max_val = first_val;
    } else {
        max_val = second_val;
    }
    return max_val;
}

int main(void) {
    int a = 19;
    int b = 32;
    int largest = find_maximum(a, b);
    printf("Maximum = %d\n", largest);
    return 0;
}
