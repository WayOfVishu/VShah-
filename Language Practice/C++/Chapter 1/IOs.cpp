#include <iostream>

int main()
{
    int x {5};

    std::cout << "x is " << x << '\n';          // chain as many << as you like
    std::cout << "twice x is " << x*2 << '\n';  // You can use operations in <<

    std::cout << "Enter two numbers: ";

    int a {};
    int b {};
    std::cin >> a >> b;     // reads two values, separated by whitespace

    return 0;
}