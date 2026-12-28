#ifndef BANK_ACCOUNT_H
#define BANK_ACCOUNT_H

#include <string>
#include <string_view>

enum class TransactionResult
{
    success,
    invalidAmount,     // the amount was zero or negative
    insufficientFunds, // the account doesn't hold enough
};

// Money is stored as whole cents. Think about it: why not a double?
// (lesson 4.8)
class BankAccount
{
public:
    // A negative starting balance is treated as 0.
    explicit BankAccount(std::string_view owner, long long startingCents = 0);

    const std::string& getOwner() const;
    long long getBalanceCents() const;
    int getId() const;

    // Both of these leave the balance alone unless they return success.
    TransactionResult deposit(long long cents);
    TransactionResult withdraw(long long cents);

private:
    std::string m_owner{};
    long long m_balanceCents{ 0 };
    int m_id{ 0 };

    // Shared by all accounts: the ID the next new account will get.
    static inline int s_nextId{ 1 };
};

// Moves money between accounts. If it fails, neither account changes.
// Think about it: this is not a member or a friend. Why doesn't it need to be?
TransactionResult transfer(BankAccount& from, BankAccount& to, long long cents);

#endif
