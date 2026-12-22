#include <stdio.h>

// P2: Addition (Type-1 Clone of P1)
// Identical logic and identifiers with altered formatting, spacing,
// brace style (Allman), and comments.

int add_numbers( int first_value , int second_value )
{
    int sum = first_value + second_value ;

    return sum ;
}


int main( void )
{
    int num1 = 18 ;
    int num2 = 6 ;

    int result = add_numbers( num1 , num2 ) ;

    printf( "Sum = %d\n" , result ) ;

    return 0 ;
}
