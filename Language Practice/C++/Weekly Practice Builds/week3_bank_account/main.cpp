// WEEK 3: A BankAccount that can't enter an invalid state
//
// Goal: make every check below print PASS.
// Practises: classes, constructors, const member functions, enum class,
// static members, passing objects by reference.
//
// The rule your class must protect: the balance is never negative, no matter
// what the caller does. This is called a class invariant.
//
// Suggested order: constructor, getters, deposit, withdraw, transfer.
//
// Stretch goals:
//   - Copying an account would give two accounts the same ID. Prevent copying.
//     (lessons 11.4 and 14.14)
//   - Write a function that prints a balance of 12345 cents as $123.45, and
//     check that 5 cents prints as $0.05.

#include "bank_account.h"
#include "check.h"

int main()
{
    BankAccount alice{ "Alice", 10'000 };
    BankAccount bob{ "Bob" };

    check(alice.getOwner() == "Alice", "owner name is stored");
    check(alice.getBalanceCents() == 10'000, "starting balance is stored");
    check(bob.getBalanceCents() == 0, "starting balance defaults to 0");
    check(alice.getId() != bob.getId(), "every account gets its own ID");

    const BankAccount broken{ "Broken", -500 };
    check(broken.getBalanceCents() == 0, "negative starting balance becomes 0");

    check(alice.deposit(2'500) == TransactionResult::success, "deposit succeeds");
    check(alice.getBalanceCents() == 12'500, "deposit changes the balance");
    check(alice.deposit(-1) == TransactionResult::invalidAmount, "negative deposit is refused");
    check(alice.deposit(0) == TransactionResult::invalidAmount, "zero deposit is refused");

    check(alice.withdraw(500) == TransactionResult::success, "withdrawal succeeds");
    check(alice.withdraw(-500) == TransactionResult::invalidAmount, "negative withdrawal is refused");
    check(alice.withdraw(999'999) == TransactionResult::insufficientFunds, "overdraft is refused");
    check(alice.getBalanceCents() == 12'000, "refused transactions change nothing");

    check(transfer(alice, bob, 2'000) == TransactionResult::success, "transfer succeeds");
    check(alice.getBalanceCents() == 10'000 && bob.getBalanceCents() == 2'000, "transfer moves the money");
    check(transfer(bob, alice, 5'000) == TransactionResult::insufficientFunds, "transfer can't overdraw");
    check(alice.getBalanceCents() == 10'000 && bob.getBalanceCents() == 2'000, "failed transfer moves nothing");

    // Uncomment this line. It should NOT compile. Read the error, work out why,
    // then comment it out again.
    // alice.m_balanceCents = -1;

    return 0;
}
