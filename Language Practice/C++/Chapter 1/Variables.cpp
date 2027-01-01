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

    return 0;
}