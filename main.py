
import sqlite3
import datetime
import os
import shutil

conn = sqlite3.connect('finance.db')
c = conn.cursor()

# Tables
c.execute('''CREATE TABLE IF NOT EXISTS users (username TEXT, password TEXT)''')
c.execute('''CREATE TABLE IF NOT EXISTS transactions 
(username TEXT, type TEXT, category TEXT, amount REAL, date TEXT)''')
c.execute('''CREATE TABLE IF NOT EXISTS budget 
(username TEXT, category TEXT, limit_amount REAL)''')

# Auth
def register():
    u = input("Username: ")
    p = input("Password: ")
    c.execute("INSERT INTO users VALUES (?,?)",(u,p))
    conn.commit()
    print("Registered!")

def login():
    u = input("Username: ")
    p = input("Password: ")
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (u,p))
    return u if c.fetchone() else None

# Transactions
def add_transaction(user):
    t = input("Type (income/expense): ")
    cat = input("Category: ")
    amt = float(input("Amount: "))
    date = datetime.datetime.now().strftime("%Y-%m-%d")
    c.execute("INSERT INTO transactions VALUES (?,?,?,?,?)",(user,t,cat,amt,date))
    conn.commit()
    print("Added!")

    # Budget alert
    if t == "expense":
        c.execute("SELECT limit_amount FROM budget WHERE username=? AND category=?",(user,cat))
        res = c.fetchone()
        if res:
            limit = res[0]
            c.execute("SELECT SUM(amount) FROM transactions WHERE username=? AND category=? AND type='expense'",(user,cat))
            total = c.fetchone()[0] or 0
            if total > limit:
                print("⚠️ Budget exceeded for", cat)

def view_report(user):
    print("\n--- Report ---")
    c.execute("SELECT type, SUM(amount) FROM transactions WHERE username=? GROUP BY type",(user,))
    for row in c.fetchall():
        print(row[0], ":", row[1])

def monthly_report(user):
    month = datetime.datetime.now().strftime("%Y-%m")
    print("\n--- Monthly Report ---")
    c.execute("SELECT type, SUM(amount) FROM transactions WHERE username=? AND date LIKE ? GROUP BY type",(user, month+"%"))
    for row in c.fetchall():
        print(row[0], ":", row[1])

# Budget
def set_budget(user):
    cat = input("Category: ")
    amt = float(input("Limit: "))
    c.execute("INSERT INTO budget VALUES (?,?,?)",(user,cat,amt))
    conn.commit()
    print("Budget set!")

# Backup
def backup():
    if os.path.exists("finance.db"):
        shutil.copy("finance.db", "backup.db")
        print("Backup created!")

def restore():
    if os.path.exists("backup.db"):
        shutil.copy("backup.db", "finance.db")
        print("Data restored!")

# Main
while True:
    print("\n1.Register 2.Login 3.Exit")
    ch = input("Choice: ")
    if ch == "1":
        register()
    elif ch == "2":
        user = login()
        if user:
            print("Login success")
            while True:
                print("\n1.Add 2.Report 3.Monthly 4.Budget 5.Backup 6.Restore 7.Logout")
                ch2 = input("Choice: ")
                if ch2 == "1":
                    add_transaction(user)
                elif ch2 == "2":
                    view_report(user)
                elif ch2 == "3":
                    monthly_report(user)
                elif ch2 == "4":
                    set_budget(user)
                elif ch2 == "5":
                    backup()
                elif ch2 == "6":
                    restore()
                else:
                    break
    else:
        break
