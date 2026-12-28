#include "storage.h"

#include <fstream>

// Decide on a file format first. One expense per line is a good start, such as:
//   2027-01-30|food|1250|Lunch with Sam
// What happens if a description contains your separator character?
// Lessons 28.4 (string streams) and 28.6 (file I/O) will help.

bool saveExpenses(const ExpenseTracker& tracker, const std::string& filename)
{
    // TODO
    return false;
}

bool loadExpenses(ExpenseTracker& tracker, const std::string& filename)
{
    // TODO
    return false;
}
