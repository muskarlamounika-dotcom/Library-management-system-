import sqlite3
from datetime import datetime

conn = sqlite3.connect("library.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS books(
    book_id INTEGER PRIMARY KEY,
    title TEXT,
    author TEXT,
    category TEXT,
    quantity INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS members(
    member_id INTEGER PRIMARY KEY,
    name TEXT,
    phone TEXT,
    address TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS book_issues(
    issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER,
    member_id INTEGER,
    issue_date TEXT,
    return_date TEXT,
    fine REAL DEFAULT 0
)
""")

conn.commit()


def add_book():
    book_id = int(input("Enter Book ID: "))
    title = input("Enter Title: ")
    author = input("Enter Author: ")
    category = input("Enter Category: ")
    quantity = int(input("Enter Quantity: "))

    cursor.execute(
        "INSERT INTO books VALUES(?,?,?,?,?)",
        (book_id, title, author, category, quantity)
    )

    conn.commit()
    print("Book Added Successfully")


def search_book():
    title = input("Enter Book Title: ")

    cursor.execute(
        "SELECT * FROM books WHERE title LIKE ?",
        ('%' + title + '%',)
    )

    books = cursor.fetchall()

    if books:
        print("\nBooks Found:")
        for book in books:
            print(book)
    else:
        print("No Book Found")


def register_member():
    member_id = int(input("Enter Member ID: "))
    name = input("Enter Name: ")
    phone = input("Enter Phone: ")
    address = input("Enter Address: ")

    cursor.execute(
        "INSERT INTO members VALUES(?,?,?,?)",
        (member_id, name, phone, address)
    )

    conn.commit()
    print("Member Registered Successfully")


def issue_book():
    book_id = int(input("Enter Book ID: "))
    member_id = int(input("Enter Member ID: "))

    cursor.execute(
        "SELECT quantity FROM books WHERE book_id=?",
        (book_id,)
    )

    result = cursor.fetchone()

    if result and result[0] > 0:

        issue_date = datetime.now().strftime("%Y-%m-%d")

        cursor.execute("""
        INSERT INTO book_issues
        (book_id, member_id, issue_date)
        VALUES (?,?,?)
        """, (book_id, member_id, issue_date))

        cursor.execute("""
        UPDATE books
        SET quantity = quantity - 1
        WHERE book_id = ?
        """, (book_id,))

        conn.commit()

        print("Book Issued Successfully")

    else:
        print("Book Not Available")


def return_book():
    issue_id = int(input("Enter Issue ID: "))

    cursor.execute("""
    SELECT issue_date, book_id
    FROM book_issues
    WHERE issue_id = ?
    """, (issue_id,))

    record = cursor.fetchone()

    if record:

        issue_date = datetime.strptime(record[0], "%Y-%m-%d")
        return_date = datetime.now()

        days = (return_date - issue_date).days

        fine = 0

        if days > 15:
            fine = (days - 15) * 5

        cursor.execute("""
        UPDATE book_issues
        SET return_date=?, fine=?
        WHERE issue_id=?
        """, (
            return_date.strftime("%Y-%m-%d"),
            fine,
            issue_id
        ))

        cursor.execute("""
        UPDATE books
        SET quantity = quantity + 1
        WHERE book_id = ?
        """, (record[1],))

        conn.commit()

        print("Book Returned Successfully")
        print("Fine Amount: ₹", fine)

    else:
        print("Invalid Issue ID")


def reports():

    print("\n------ REPORTS ------")
    print("1. All Books")
    print("2. All Members")
    print("3. Issued Books")

    choice = input("Enter Choice: ")

    if choice == "1":
        cursor.execute("SELECT * FROM books")
        rows = cursor.fetchall()

        for row in rows:
            print(row)

    elif choice == "2":
        cursor.execute("SELECT * FROM members")
        rows = cursor.fetchall()

        for row in rows:
            print(row)

    elif choice == "3":
        cursor.execute("SELECT * FROM book_issues")
        rows = cursor.fetchall()

        for row in rows:
            print(row)


while True:

    print("\n===== LIBRARY MANAGEMENT SYSTEM =====")
    print("1. Add Book")
    print("2. Search Book")
    print("3. Register Member")
    print("4. Issue Book")
    print("5. Return Book")
    print("6. Reports")
    print("7. Exit")

    choice = input("Enter Choice: ")

    if choice == "1":
        add_book()

    elif choice == "2":
        search_book()

    elif choice == "3":
        register_member()

    elif choice == "4":
        issue_book()

    elif choice == "5":
        return_book()

    elif choice == "6":
        reports()

    elif choice == "7":
        print("Thank You")
        break

    else:
        print("Invalid Choice")

conn.close()