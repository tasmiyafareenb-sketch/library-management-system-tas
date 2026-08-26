"""
Library Management System
A simple terminal-based application to manage books, members, and issue/return records.
Built with Python + SQLite.
"""

import sqlite3
from datetime import datetime, timedelta

DB_NAME = "library.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create tables if they don't already exist."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS books (
            book_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            isbn TEXT UNIQUE,
            total_copies INTEGER NOT NULL,
            available_copies INTEGER NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS members (
            member_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS issued_books (
            issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            member_id INTEGER NOT NULL,
            issue_date TEXT NOT NULL,
            due_date TEXT NOT NULL,
            return_date TEXT,
            FOREIGN KEY (book_id) REFERENCES books (book_id),
            FOREIGN KEY (member_id) REFERENCES members (member_id)
        )
    """)

    conn.commit()
    conn.close()


# ---------------- BOOK FUNCTIONS ----------------

def add_book():
    title = input("Enter book title: ").strip()
    author = input("Enter author name: ").strip()
    isbn = input("Enter ISBN: ").strip()
    try:
        copies = int(input("Enter number of copies: ").strip())
    except ValueError:
        print("Invalid number. Cancelling.")
        return

    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO books (title, author, isbn, total_copies, available_copies) VALUES (?, ?, ?, ?, ?)",
            (title, author, isbn, copies, copies)
        )
        conn.commit()
        print(f"✅ Book '{title}' added successfully.")
    except sqlite3.IntegrityError:
        print("❌ A book with this ISBN already exists.")
    finally:
        conn.close()


def view_books():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT book_id, title, author, isbn, total_copies, available_copies FROM books")
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("No books in the library yet.")
        return

    print("\n{:<5} {:<25} {:<20} {:<15} {:<8} {:<10}".format(
        "ID", "Title", "Author", "ISBN", "Total", "Available"))
    print("-" * 90)
    for row in rows:
        print("{:<5} {:<25} {:<20} {:<15} {:<8} {:<10}".format(*row))


def search_book():
    keyword = input("Enter title or author to search: ").strip()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT book_id, title, author, available_copies FROM books WHERE title LIKE ? OR author LIKE ?",
        (f"%{keyword}%", f"%{keyword}%")
    )
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("No matching books found.")
        return

    print("\n{:<5} {:<25} {:<20} {:<10}".format("ID", "Title", "Author", "Available"))
    print("-" * 65)
    for row in rows:
        print("{:<5} {:<25} {:<20} {:<10}".format(*row))


# ---------------- MEMBER FUNCTIONS ----------------

def add_member():
    name = input("Enter member name: ").strip()
    email = input("Enter member email: ").strip()

    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO members (name, email) VALUES (?, ?)", (name, email))
        conn.commit()
        print(f"✅ Member '{name}' added successfully.")
    except sqlite3.IntegrityError:
        print("❌ A member with this email already exists.")
    finally:
        conn.close()


def view_members():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT member_id, name, email FROM members")
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("No members registered yet.")
        return

    print("\n{:<5} {:<25} {:<30}".format("ID", "Name", "Email"))
    print("-" * 65)
    for row in rows:
        print("{:<5} {:<25} {:<30}".format(*row))


# ---------------- ISSUE / RETURN FUNCTIONS ----------------

def issue_book():
    try:
        book_id = int(input("Enter Book ID to issue: ").strip())
        member_id = int(input("Enter Member ID: ").strip())
    except ValueError:
        print("Invalid ID entered.")
        return

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT available_copies FROM books WHERE book_id = ?", (book_id,))
    book = cur.fetchone()
    if not book:
        print("❌ Book not found.")
        conn.close()
        return
    if book[0] <= 0:
        print("❌ No available copies to issue.")
        conn.close()
        return

    cur.execute("SELECT * FROM members WHERE member_id = ?", (member_id,))
    if not cur.fetchone():
        print("❌ Member not found.")
        conn.close()
        return

    issue_date = datetime.now().strftime("%Y-%m-%d")
    due_date = (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d")

    cur.execute(
        "INSERT INTO issued_books (book_id, member_id, issue_date, due_date) VALUES (?, ?, ?, ?)",
        (book_id, member_id, issue_date, due_date)
    )
    cur.execute(
        "UPDATE books SET available_copies = available_copies - 1 WHERE book_id = ?",
        (book_id,)
    )
    conn.commit()
    conn.close()
    print(f"✅ Book issued successfully. Due date: {due_date}")


def return_book():
    try:
        issue_id = int(input("Enter Issue ID (see 'view issued books'): ").strip())
    except ValueError:
        print("Invalid ID entered.")
        return

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT book_id, return_date FROM issued_books WHERE issue_id = ?", (issue_id,))
    record = cur.fetchone()
    if not record:
        print("❌ Issue record not found.")
        conn.close()
        return
    if record[1] is not None:
        print("❌ This book has already been returned.")
        conn.close()
        return

    book_id = record[0]
    return_date = datetime.now().strftime("%Y-%m-%d")

    cur.execute("UPDATE issued_books SET return_date = ? WHERE issue_id = ?", (return_date, issue_id))
    cur.execute("UPDATE books SET available_copies = available_copies + 1 WHERE book_id = ?", (book_id,))
    conn.commit()
    conn.close()
    print("✅ Book returned successfully.")


def view_issued_books():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT ib.issue_id, b.title, m.name, ib.issue_date, ib.due_date
        FROM issued_books ib
        JOIN books b ON ib.book_id = b.book_id
        JOIN members m ON ib.member_id = m.member_id
        WHERE ib.return_date IS NULL
    """)
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("No books currently issued.")
        return

    print("\n{:<10} {:<25} {:<20} {:<12} {:<12}".format(
        "IssueID", "Title", "Member", "Issued", "Due"))
    print("-" * 85)
    for row in rows:
        print("{:<10} {:<25} {:<20} {:<12} {:<12}".format(*row))


# ---------------- MAIN MENU ----------------

def main_menu():
    init_db()
    menu = """
========== LIBRARY MANAGEMENT SYSTEM ==========
1. Add Book
2. View All Books
3. Search Book
4. Add Member
5. View All Members
6. Issue Book
7. Return Book
8. View Currently Issued Books
9. Exit
================================================
"""
    actions = {
        "1": add_book,
        "2": view_books,
        "3": search_book,
        "4": add_member,
        "5": view_members,
        "6": issue_book,
        "7": return_book,
        "8": view_issued_books,
    }

    while True:
        print(menu)
        choice = input("Enter your choice (1-9): ").strip()
        if choice == "9":
            print("Goodbye!")
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main_menu()
