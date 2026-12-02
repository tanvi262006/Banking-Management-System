import psycopg2

def get_connection():
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="banking_db",
            user="postgres",
            password="Tanvi2005",  # Replace with your actual PostgreSQL password
            port="5432"
        )
        return conn
    except psycopg2.Error as e:
        print("Database Connection Error:", e)
        return None

def create_tables():
    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()

        # 1. Customer Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS customer (
                customer_id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(100),
                phone VARCHAR(20),
                address VARCHAR(200)
            )
        """)

        # 2. Account Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS account (
                account_no SERIAL PRIMARY KEY,
                customer_id INT REFERENCES customer(customer_id) ON DELETE CASCADE,
                account_type VARCHAR(30) NOT NULL,
                balance NUMERIC(12, 2) DEFAULT 0.00,
                created_date DATE DEFAULT CURRENT_DATE
            )
        """)

        # 3. Transactions Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                txn_id SERIAL PRIMARY KEY,
                account_no INT REFERENCES account(account_no) ON DELETE CASCADE,
                txn_type VARCHAR(30) NOT NULL,
                amount NUMERIC(12, 2) NOT NULL,
                balance_after NUMERIC(12, 2) NOT NULL,
                txn_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                description VARCHAR(200)
            )
        """)

        conn.commit()
        print("All banking tables are ready.")

    except psycopg2.Error as e:
        conn.rollback()
        print("Table Creation Error:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()