from decimal import Decimal
from database import get_connection

# ==========================================
# 1. CREATE BANK ACCOUNT
# ==========================================
def create_account():
    print("\n--- Create Bank Account ---")
    name = input("Enter Customer Name: ").strip()
    if not name:
        print("Customer name is required.")
        return

    email = input("Enter Email: ").strip()
    phone = input("Enter Phone Number: ").strip()
    address = input("Enter Address: ").strip()
    account_type = input("Enter Account Type (Savings/Current): ").strip().capitalize()
    if account_type not in ("Savings", "Current"):
        account_type = "Savings"

    try:
        initial_deposit = Decimal(input("Enter Initial Deposit Amount: "))
        if initial_deposit < 0:
            print("Initial deposit cannot be negative.")
            return
    except Exception:
        print("Please enter a valid numeric amount.")
        return

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()

        # Insert customer
        cur.execute("""
            INSERT INTO customer (name, email, phone, address)
            VALUES (%s, %s, %s, %s)
            RETURNING customer_id
        """, (name, email, phone, address))
        customer_id = cur.fetchone()[0]

        # Insert account
        cur.execute("""
            INSERT INTO account (customer_id, account_type, balance)
            VALUES (%s, %s, %s)
            RETURNING account_no
        """, (customer_id, account_type, initial_deposit))
        account_no = cur.fetchone()[0]

        # Log initial deposit transaction if > 0
        if initial_deposit > 0:
            cur.execute("""
                INSERT INTO transactions (account_no, txn_type, amount, balance_after, description)
                VALUES (%s, 'Deposit', %s, %s, 'Initial account opening deposit')
            """, (account_no, initial_deposit, initial_deposit))

        conn.commit()
        print("----------------------------------------")
        print("Bank Account Created Successfully!")
        print(f"Customer ID    : {customer_id}")
        print(f"Account Number : {account_no}")
        print(f"Account Type   : {account_type}")
        print(f"Current Balance: {initial_deposit:.2f}")

    except Exception as e:
        conn.rollback()
        print("Error Creating Account:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


# ==========================================
# 2. DEPOSIT MONEY
# ==========================================
def deposit_money():
    print("\n--- Deposit Money ---")
    try:
        account_no = int(input("Enter Account Number: "))
        amount = Decimal(input("Enter Deposit Amount: "))
        if amount <= 0:
            print("Deposit amount must be greater than 0.")
            return
    except Exception:
        print("Please enter valid numeric values.")
        return

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("SELECT balance FROM account WHERE account_no = %s", (account_no,))
        row = cur.fetchone()
        if not row:
            print("Account Number not found!")
            return

        new_balance = row[0] + amount

        cur.execute("""
            UPDATE account
            SET balance = %s
            WHERE account_no = %s
        """, (new_balance, account_no))

        cur.execute("""
            INSERT INTO transactions (account_no, txn_type, amount, balance_after, description)
            VALUES (%s, 'Deposit', %s, %s, 'Cash Deposit')
        """, (account_no, amount, new_balance))

        conn.commit()
        print("Deposit Successful!")
        print(f"Updated Balance: {new_balance:.2f}")

    except Exception as e:
        conn.rollback()
        print("Error Depositing Money:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


# ==========================================
# 3. WITHDRAW MONEY
# ==========================================
def withdraw_money():
    print("\n--- Withdraw Money ---")
    try:
        account_no = int(input("Enter Account Number: "))
        amount = Decimal(input("Enter Withdrawal Amount: "))
        if amount <= 0:
            print("Withdrawal amount must be greater than 0.")
            return
    except Exception:
        print("Please enter valid numeric values.")
        return

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("SELECT balance FROM account WHERE account_no = %s", (account_no,))
        row = cur.fetchone()
        if not row:
            print("Account Number not found!")
            return

        current_balance = row[0]
        if amount > current_balance:
            print(f"Insufficient balance! Available Balance: {current_balance:.2f}")
            return

        new_balance = current_balance - amount

        cur.execute("""
            UPDATE account
            SET balance = %s
            WHERE account_no = %s
        """, (new_balance, account_no))

        cur.execute("""
            INSERT INTO transactions (account_no, txn_type, amount, balance_after, description)
            VALUES (%s, 'Withdrawal', %s, %s, 'Cash Withdrawal')
        """, (account_no, amount, new_balance))

        conn.commit()
        print("Withdrawal Successful!")
        print(f"Remaining Balance: {new_balance:.2f}")

    except Exception as e:
        conn.rollback()
        print("Error Withdrawing Money:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


# ==========================================
# 4. FUND TRANSFER
# ==========================================
def fund_transfer():
    print("\n--- Fund Transfer ---")
    try:
        from_acc = int(input("Enter Sender Account Number: "))
        to_acc = int(input("Enter Receiver Account Number: "))
        if from_acc == to_acc:
            print("Sender and receiver account numbers cannot be the same.")
            return
        amount = Decimal(input("Enter Transfer Amount: "))
        if amount <= 0:
            print("Transfer amount must be greater than 0.")
            return
    except Exception:
        print("Please enter valid numeric values.")
        return

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()

        # Check sender account
        cur.execute("SELECT balance FROM account WHERE account_no = %s", (from_acc,))
        sender = cur.fetchone()
        if not sender:
            print("Sender Account Number not found!")
            return

        # Check receiver account
        cur.execute("SELECT balance FROM account WHERE account_no = %s", (to_acc,))
        receiver = cur.fetchone()
        if not receiver:
            print("Receiver Account Number not found!")
            return

        if amount > sender[0]:
            print(f"Insufficient balance in sender account! Available: {sender[0]:.2f}")
            return

        sender_new_bal = sender[0] - amount
        receiver_new_bal = receiver[0] + amount

        # Deduct from sender
        cur.execute("UPDATE account SET balance = %s WHERE account_no = %s", (sender_new_bal, from_acc))
        cur.execute("""
            INSERT INTO transactions (account_no, txn_type, amount, balance_after, description)
            VALUES (%s, 'Transfer Out', %s, %s, %s)
        """, (from_acc, amount, sender_new_bal, f"Transferred to Account #{to_acc}"))

        # Credit to receiver
        cur.execute("UPDATE account SET balance = %s WHERE account_no = %s", (receiver_new_bal, to_acc))
        cur.execute("""
            INSERT INTO transactions (account_no, txn_type, amount, balance_after, description)
            VALUES (%s, 'Transfer In', %s, %s, %s)
        """, (to_acc, amount, receiver_new_bal, f"Received from Account #{from_acc}"))

        conn.commit()
        print("----------------------------------------")
        print("Fund Transfer Successful!")
        print(f"Amount Transferred   : {amount:.2f}")
        print(f"Sender New Balance   : {sender_new_bal:.2f}")

    except Exception as e:
        conn.rollback()
        print("Error During Fund Transfer:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


# ==========================================
# 5. CHECK ACCOUNT BALANCE
# ==========================================
def check_balance():
    print("\n--- Check Account Balance ---")
    try:
        account_no = int(input("Enter Account Number: "))
    except ValueError:
        print("Please enter a valid numeric Account Number.")
        return

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT a.account_no, c.name, a.account_type, a.balance, a.created_date
            FROM account a
            JOIN customer c ON a.customer_id = c.customer_id
            WHERE a.account_no = %s
        """, (account_no,))

        row = cur.fetchone()
        if not row:
            print("Account Number not found!")
        else:
            print("----------------------------------------")
            print(f"Account Number : {row[0]}")
            print(f"Account Holder : {row[1]}")
            print(f"Account Type   : {row[2]}")
            print(f"Opened On      : {row[4]}")
            print(f"Current Balance: {row[3]:.2f}")

    except Exception as e:
        print("Error Checking Balance:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


# ==========================================
# 6. TRANSACTION HISTORY
# ==========================================
def transaction_history():
    print("\n--- Full Transaction History ---")
    try:
        account_no = int(input("Enter Account Number: "))
    except ValueError:
        print("Please enter a valid numeric Account Number.")
        return

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT txn_id, txn_type, amount, balance_after, txn_date, description
            FROM transactions
            WHERE account_no = %s
            ORDER BY txn_id DESC
        """, (account_no,))

        records = cur.fetchall()
        if not records:
            print("No transactions found for this account.")
        else:
            for t in records:
                date_str = t[4].strftime("%Y-%m-%d %H:%M")
                print(f"Txn ID: {t[0]} | {date_str} | {t[1]} | Amount: {t[2]:.2f} | Bal: {t[3]:.2f} | {t[5]}")

    except Exception as e:
        print("Error Fetching Transaction History:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


# ==========================================
# 7. MINI STATEMENT (LAST 5 TRANSACTIONS)
# ==========================================
def mini_statement():
    print("\n--- Mini Statement ---")
    try:
        account_no = int(input("Enter Account Number: "))
    except ValueError:
        print("Please enter a valid numeric Account Number.")
        return

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT a.account_no, c.name, a.account_type, a.balance
            FROM account a
            JOIN customer c ON a.customer_id = c.customer_id
            WHERE a.account_no = %s
        """, (account_no,))

        acc = cur.fetchone()
        if not acc:
            print("Account Number not found!")
            return

        print("========================================")
        print(f"Account No : {acc[0]} | Holder: {acc[1]}")
        print(f"Type       : {acc[2]} | Available Balance: {acc[3]:.2f}")
        print("========================================")
        print("Last 5 Transactions:")

        cur.execute("""
            SELECT txn_date, txn_type, amount, balance_after, description
            FROM transactions
            WHERE account_no = %s
            ORDER BY txn_id DESC
            LIMIT 5
        """, (account_no,))

        txns = cur.fetchall()
        if not txns:
            print("No recent transactions.")
        else:
            for t in txns:
                date_str = t[0].strftime("%Y-%m-%d %H:%M")
                print(f"{date_str} | {t[1]:<12} | {t[2]:>10.2f} | Bal: {t[3]:.2f} | {t[4]}")
        print("========================================")

    except Exception as e:
        print("Error Generating Mini Statement:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()