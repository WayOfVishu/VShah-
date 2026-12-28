#ifndef EXPENSE_TRACKER_H
#define EXPENSE_TRACKER_H

#include "expense.h"

#include <vector>

// Holds the expenses and the rules about them. It never uses std::cin or
// std::cout, which keeps it easy to test.
class ExpenseTracker
{
public:
    // Refuses an empty description or an amount that isn't positive.
    // Returns true if the expense was added.
    bool add(const Expense& expense);

    // Returns false if the index doesn't exist.
    bool remove(int index);

    long long getTotalCents() const;
    long long getTotalCents(Category category) const;

    const std::vector<Expense>& getExpenses() const;

private:
    std::vector<Expense> m_expenses{};
};

#endif
