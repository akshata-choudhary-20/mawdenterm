from re import U
import sqlite3
import os



def init_db(db_name: str = "library.db") :
    conn = sqlite3.connect(db_name)
    conn.execute("PRAGMA foreign_keys = ON;")
    with conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                copies INTEGER NOT NULL CHECK (copies >= 0)
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS issues (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER NOT NULL,
                student_name TEXT NOT NULL,
                issue_date TEXT NOT NULL DEFAULT (DATE('now')),
                returned INTEGER NOT NULL DEFAULT 0 CHECK (returned IN (0, 1)),
                FOREIGN KEY (book_id) REFERENCES books(id)
            )
            """
        )
    return conn

#b
def add_book(conn: sqlite3.Connection, title: str, author: str, copies: int) :
    with conn:
        conn.execute(
            "INSERT INTO books (title, author, copies) VALUES (?, ?, ?)",
            (title, author, copies),
        )

 #c
    def issue_book(conn: sqlite3.Connection, book_id: int, student_name: str) :
     with conn:
        row = conn.execute(
            "SELECT title, copies FROM books WHERE id = ?",
            (book_id,),
        ).fetchone()

        if row is None:
            print(f"Book not found: id={book_id}")
            return

        title, copies = row
        if copies <= 0:
            print(f"not availaible :{title}")
            return

        conn.execute(
            "UPDATE books SET copies = copies - 1 WHERE id = ? AND copies > 0",
            (book_id,),
        )
        cursor = conn.execute(
            "INSERT INTO issues (book_id, student_name, returned) VALUES (?, ?, 0)",
            (book_id, student_name),
        )
        print(cursor.lastrowid)


    #d
def return_book(conn: sqlite3.Connection, issue_id: int) :
    with conn:
        row = conn.execute(
            "SELECT book_id, returned FROM issues WHERE id = ?",
            (issue_id,),
        ).fetchone()

        if row is None or row[1] == 1:
            return

        book_id = row[0]
        conn.execute(
            "UPDATE issues SET returned = 1 WHERE id = ? AND returned = 0",
            (issue_id,),
        )
        conn.execute(
            "UPDATE books SET copies = copies + 1 WHERE id = ?",
            (book_id,),
        )

    #E
    def report(conn: sqlite3.Connection) :
     print(" Books ")
    for title, copies in conn.execute("SELECT title, copies FROM books ORDER BY id"):
        print(f"{title}: {copies} available")

    print("Unreturned Issues")
    rows = conn.execute(
        """
        SELECT i.student_name, b.title
        FROM issues i
        JOIN books b ON i.book_id = b.id
        WHERE i.returned = 0
        ORDER BY i.id
        """
    ).fetchall()
    for student_name, title in rows:
        print(f"{student_name}-{title}")     

 #f
        import os
import sqlite3

DB_FILE = "library.db"


def main() :
 if os.path.exists(DB_FILE):
    os.remove(DB_FILE)

    conn = init_db(DB_FILE)

    add_book(conn, "Python Basics", "Rao", 2)
    add_book(conn, "SQL Guide", "Mehta", 1)
    add_book(conn, "Wb Dev", "Khan", 3)

    issue_book(conn, 1, "Aman")
    issue_book(conn, 2, "Priya")
    issue_book(conn, 2, "Rahul")
    issue_book(conn, 1, "Sneha")

    return_book(conn, 1)
    return_book(conn, 1)

    report(conn)
    conn.close()


if __name__ == "__main__":
    main()     