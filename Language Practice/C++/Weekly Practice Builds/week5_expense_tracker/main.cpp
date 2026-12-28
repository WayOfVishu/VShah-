// WEEK 5: Capstone - expense tracker
//
// Goal: add, list, remove and total expenses, and still have them after
// restarting the program. This scaffold is deliberately thin. The design is
// yours, so change any file, function or name you like.
//
// Done means:
//   [ ] Add an expense with a description, amount, category and date
//   [ ] List all expenses, numbered
//   [ ] Remove an expense by its number
//   [ ] Show the total, and the total for each category
//   [ ] Save on exit and load on start
//   [ ] Bad input never crashes it or corrupts the data
//   [ ] A missing or damaged save file never crashes it
//
// Suggested order: get add + list working from start to finish first. Then
// remove, totals, and saving last.
//
// Keep a list of everything you have to look up. That is your review list.
//
// Stretch goals:
//   - Sort by date or amount using std::sort and a lambda.
//   - Monthly totals.
//   - Write your own checks for ExpenseTracker, like the ones in weeks 3 and 4.

#include "expense_tracker.h"
#include "storage.h"

#include <iostream>
#include <string>

int main()
{
    const std::string saveFile{ "expenses.txt" };

    ExpenseTracker tracker{};
    if (!loadExpenses(tracker, saveFile))
        std::cout << "No saved expenses loaded. Starting fresh.\n";

    // TODO: the menu loop. Consider an enum class for the options, and one
    //       small function for each one.

    if (!saveExpenses(tracker, saveFile))
        std::cout << "Warning: your expenses were not saved.\n";

    return 0;
}
