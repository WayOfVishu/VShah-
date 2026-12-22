#include <iostream>

int main()
{
    int x;          // define an integer variable named x (preferred)
    int y, z;       // define two integer variables, named y and z
    
    double width;   // define an variable with type double named width
    
    width = 5.0; // copy assignment of value 5 into variable width

	std::cout << width; // prints 5.0

    width = 7; // change value stored in variable width to 7

	std::cout << width; // prints 7

    [[maybe_unused]] double pi { 3.14159 };  // Don't complain if pi is unused
    [[maybe_unused]] double gravity { 9.8 }; // Don't complain if gravity is unused
    [[maybe_unused]] double phi { 1.61803 }; // Don't complain if phi is unused

    std::cout << pi << '\n';
    std::cout << phi << '\n';

    // The compiler will no longer warn about gravity not being used

    return 0;
}