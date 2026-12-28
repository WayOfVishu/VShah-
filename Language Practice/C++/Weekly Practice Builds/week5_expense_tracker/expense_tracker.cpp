#include "expense_tracker.h"

bool ExpenseTracker::add(const Expense& expense)
{
    // TODO
    return false;
}

bool ExpenseTracker::remove(int index)
{
    // TODO
    return false;
}

long long ExpenseTracker::getTotalCents() const
{
    // TODO
    return 0;
}

long long ExpenseTracker::getTotalCents(Category category) const
{
    // TODO
    return 0;
}

const std::vector<Expense>& ExpenseTracker::getExpenses() const
{
    return m_expenses;
}
