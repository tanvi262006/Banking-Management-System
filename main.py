from database import create_tables
from bank import (
    create_account,
    deposit_money,
    withdraw_money,
    fund_transfer,
    check_balance,
    transaction_history,
    mini_statement
)

def main():
    create_tables()

    while True:
        print("\n========================================")
        print("       BANKING MANAGEMENT SYSTEM")
        print("========================================")
        print("1. Create Bank Account")
        print("2. Deposit Money")
        print("3. Withdraw Money")
        print("4. Fund Transfer")
        print("5. Check Account Balance")
        print("6. Transaction History")
        print("7. Mini Statement")
        print("8. Exit")

        choice = input("Enter Your Choice (1-8): ").strip()

        if choice == "1":
            create_account()
        elif choice == "2":
            deposit_money()
        elif choice == "3":
            withdraw_money()
        elif choice == "4":
            fund_transfer()
        elif choice == "5":
            check_balance()
        elif choice == "6":
            transaction_history()
        elif choice == "7":
            mini_statement()
        elif choice == "8":
            print("Thank You for Using Banking Management System!")
            break
        else:
            print("Invalid Choice! Please Select 1 to 8.")

if __name__ == "__main__":
    main()