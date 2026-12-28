#ifndef EXPENSE_H
#define EXPENSE_H

#include <string>

enum class Category
{
    food,
    transport,
    housing,
    fun,
    other,
};

struct Expense
{
    std::string description{};
    long long amountCents{ 0 };
    Category category{ Category::other };
    std::string date{}; // YYYY-MM-DD. Why does this format sort correctly as text?
};

// TODO: you will need to turn a Category into text and back again
//       (lesson 13.4), and probably an operator<< for Expense (lesson 21.4).

#endif
