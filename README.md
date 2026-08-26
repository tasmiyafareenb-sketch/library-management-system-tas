# Library Management System

A terminal-based Library Management System built with **Python** and **SQLite**.

## Features
- Add, view, and search books by title or author
- Add and view members
- Issue books to members (with automatic due date, 14 days from issue)
- Return books (auto-updates available copies)
- View all currently issued (not yet returned) books
- Data persisted in a local SQLite database (`library.db`)

## Tech Stack
- Python 3
- SQLite3 (built-in, no external DB setup needed)

## How to Run
```bash
python3 library.py
```

The database file (`library.db`) is created automatically on first run.

## Database Schema
- **books**: book_id, title, author, isbn, total_copies, available_copies
- **members**: member_id, name, email
- **issued_books**: issue_id, book_id, member_id, issue_date, due_date, return_date

## Example Usage
1. Add a book (title, author, ISBN, number of copies)
2. Add a member (name, email)
3. Issue the book to the member using their IDs
4. View currently issued books to track due dates
5. Return the book once it's back — available copies update automatically

## Possible Future Improvements
- Add a Flask web interface
- Add fine calculation for overdue books
- Add user authentication for librarian login
