import sqlite3
import sys

DB_FILE = 'loan_management.db'

def connect_db():
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error as e:
        print(f"Error connecting to database: {e}")
        print("Make sure the database file exists and the name above is correct.")
        sys.exit(1)

def print_header(title):
    print("\n" + "="*80)
    print(f"  {title.upper()}")
    print("="*80)

def print_results(rows, headers):
    if not rows:
        print("No records found.")
        return
    print(f"{' | '.join(headers)}")
    print("-" * (sum(len(h) for h in headers) + 3 * (len(headers) - 1)))
    for row in rows:
        print(" | ".join(str(row[h]) if row[h] is not None else "NULL" for h in headers))
    print(f"\nTotal records: {len(rows)}")

def main():
    conn = connect_db()
    cursor = conn.cursor()
    
    print("\nLoan Application and Risk Management System (LMS)")
    print("Python Application - Part E Deliverable")
    print(f"Connected to: {DB_FILE}\n")
    
    while True:
        print("\n" + "="*60)
        print("MAIN MENU")
        print("="*60)
        print("1. View Customer Profile + All Loan Applications")
        print("2. View Approved Loans within a Date Range")
        print("3. View Total Amount Paid by a Customer")
        print("4. View Customers by Minimum Credit Score")
        print("5. View Complete Payment History for a Customer")
        print("6. Exit")
        print("-"*60)
        
        choice = input("Enter your choice (1-6): ").strip()
        
        if choice == '1':
            print_header("Feature 1: Customer Profile & Loan Applications")
            cust_id = input("Enter Customer ID (CUSTID): ").strip()
            if not cust_id.isdigit():
                print("Invalid Customer ID")
                continue
            
            query = """
                SELECT 
                    c.CUSTID,
                    c.GENDER,
                    c.MARRIED,
                    c.EDUCATION,
                    c.INCOME,
                    c.CREDIT_SCORE,
                    la.LOAN_APP_ID,
                    la.LOAN_AMOUNT,
                    la.APPLICATION_DATE,
                    la.APP_STATUS
                FROM CUSTOMER c
                JOIN LOAN_APP la ON c.CUSTID = la.CUSTID
                WHERE c.CUSTID = :cust_id
                ORDER BY la.APPLICATION_DATE DESC;
            """
            try:
                cursor.execute(query, {"cust_id": int(cust_id)})
                rows = cursor.fetchall()
                headers = ["CUSTID", "GENDER", "MARRIED", "EDUCATION", "INCOME", 
                          "CREDIT_SCORE", "LOAN_APP_ID", "LOAN_AMOUNT", 
                          "APPLICATION_DATE", "APP_STATUS"]
                print_results(rows, headers)
            except Exception as e:
                print(f"Error: {e}")
        
        elif choice == '2':
            print_header("Feature 2: Approved Loans in Date Range")
            start_date = input("Enter Start Date (YYYY-MM-DD): ").strip()
            end_date = input("Enter End Date (YYYY-MM-DD): ").strip()
            
            query = """
                SELECT 
                    l.LOANID,
                    l.APPROVED_AMOUNT,
                    l.INTEREST_RATE,
                    l.START_DATE,
                    r.RISK_SCORE,
                    r.APPROVE,
                    la.LOAN_AMOUNT AS REQUESTED_AMOUNT,
                    la.APP_STATUS
                FROM LOAN l
                JOIN RISK r ON l.LOANID = r.LOANID
                JOIN LOAN_APP la ON l.LOAN_APP_ID = la.LOAN_APP_ID
                WHERE l.START_DATE BETWEEN :start_date AND :end_date
                  AND r.APPROVE = 'Y'
                ORDER BY l.START_DATE DESC;
            """
            try:
                cursor.execute(query, {"start_date": start_date, "end_date": end_date})
                rows = cursor.fetchall()
                headers = ["LOANID", "APPROVED_AMOUNT", "INTEREST_RATE", "START_DATE",
                          "RISK_SCORE", "APPROVE", "REQUESTED_AMOUNT", "APP_STATUS"]
                print_results(rows, headers)
            except Exception as e:
                print(f"Error: {e}")
        
        elif choice == '3':
            print_header("Feature 3: Total Amount Paid by Customer")
            cust_id = input("Enter Customer ID (CUSTID): ").strip()
            if not cust_id.isdigit():
                print("Invalid Customer ID")
                continue
            
            query = """
                SELECT 
                    c.CUSTID,
                    SUM(lp.AMOUNT_PAID) AS TOTAL_PAID,
                    COUNT(lp.PAYMENT_DATE) AS NUMBER_OF_PAYMENTS
                FROM CUSTOMER c
                JOIN LOAN_APP la ON c.CUSTID = la.CUSTID
                JOIN LOAN l ON la.LOAN_APP_ID = l.LOAN_APP_ID
                JOIN LOAN_PAYMENT lp ON l.LOANID = lp.LOANID
                WHERE c.CUSTID = :cust_id
                GROUP BY c.CUSTID;
            """
            try:
                cursor.execute(query, {"cust_id": int(cust_id)})
                rows = cursor.fetchall()
                headers = ["CUSTID", "TOTAL_PAID", "NUMBER_OF_PAYMENTS"]
                print_results(rows, headers)
            except Exception as e:
                print(f"Error: {e}")
        
        elif choice == '4':
            print_header("Feature 4: Customers by Minimum Credit Score")
            try:
                min_score = float(input("Enter Minimum Credit Score: ").strip())
            except ValueError:
                print("Please enter a valid number")
                continue
            
            query = """
                SELECT 
                    c.CUSTID,
                    c.CREDIT_SCORE,
                    c.INCOME,
                    la.LOAN_APP_ID,
                    la.APP_STATUS,
                    l.LOANID,
                    l.APPROVED_AMOUNT,
                    r.RISK_SCORE
                FROM CUSTOMER c
                LEFT JOIN LOAN_APP la ON c.CUSTID = la.CUSTID
                LEFT JOIN LOAN l ON la.LOAN_APP_ID = l.LOAN_APP_ID
                LEFT JOIN RISK r ON l.LOANID = r.LOANID
                WHERE c.CREDIT_SCORE >= :min_credit_score
                ORDER BY c.CREDIT_SCORE DESC, l.START_DATE DESC;
            """
            try:
                cursor.execute(query, {"min_credit_score": min_score})
                rows = cursor.fetchall()
                headers = ["CUSTID", "CREDIT_SCORE", "INCOME", "LOAN_APP_ID",
                          "APP_STATUS", "LOANID", "APPROVED_AMOUNT", "RISK_SCORE"]
                print_results(rows, headers)
            except Exception as e:
                print(f"Error: {e}")
        
        elif choice == '5':
            print_header("Feature 5: Payment History for Customer")
            cust_id = input("Enter Customer ID (CUSTID): ").strip()
            if not cust_id.isdigit():
                print("Invalid Customer ID")
                continue
            
            query = """
                SELECT 
                    c.CUSTID,
                    la.LOAN_APP_ID,
                    l.LOANID,
                    lp.PAYMENT_DATE,
                    lp.AMOUNT_PAID,
                    l.APPROVED_AMOUNT,
                    l.INTEREST_RATE
                FROM CUSTOMER c
                JOIN LOAN_APP la ON c.CUSTID = la.CUSTID
                JOIN LOAN l ON la.LOAN_APP_ID = l.LOAN_APP_ID
                JOIN LOAN_PAYMENT lp ON l.LOANID = lp.LOANID
                WHERE c.CUSTID = :cust_id
                ORDER BY l.LOANID, lp.PAYMENT_DATE DESC;
            """
            try:
                cursor.execute(query, {"cust_id": int(cust_id)})
                rows = cursor.fetchall()
                headers = ["CUSTID", "LOAN_APP_ID", "LOANID", "PAYMENT_DATE",
                          "AMOUNT_PAID", "APPROVED_AMOUNT", "INTEREST_RATE"]
                print_results(rows, headers)
            except Exception as e:
                print(f"Error: {e}")
        
        elif choice == '6':
            print("\nExiting application. Goodbye!")
            break
        
        else:
            print("Invalid choice. Please enter 1-6.")
    
    conn.close()

if __name__ == "__main__":
    main()