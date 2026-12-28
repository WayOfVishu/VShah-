#include "bank_account.h"

BankAccount::BankAccount(std::string_view owner, long long startingCents)
// TODO: use a member initializer list here (lesson 14.10).
//       Each account takes the current s_nextId, which then goes up by 1.
{
}

const std::string& BankAccount::getOwner() const
{
    return m_owner;
}

long long BankAccount::getBalanceCents() const
{
    // TODO
    return -1;
}

int BankAccount::getId() const
{
    // TODO
    return 0;
}

TransactionResult BankAccount::deposit(long long cents)
{
    // TODO
    return TransactionResult::invalidAmount;
}

TransactionResult BankAccount::withdraw(long long cents)
{
    // TODO
    return TransactionResult::invalidAmount;
}

TransactionResult transfer(BankAccount& from, BankAccount& to, long long cents)
{
    // TODO: build this from withdraw() and deposit(). Which must go first?
    return TransactionResult::invalidAmount;
}
