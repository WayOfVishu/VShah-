#ifndef STORAGE_H
#define STORAGE_H

#include "expense_tracker.h"

#include <string>

// Writes every expense to the file. Returns false if that fails.
bool saveExpenses(const ExpenseTracker& tracker, const std::string& filename);

// Adds the expenses in the file to tracker. Returns false if the file can't
// be opened. Skips damaged lines instead of crashing.
bool loadExpenses(ExpenseTracker& tracker, const std::string& filename);

#endif
