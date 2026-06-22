import sqlite3

DB_FILE = "db_hw.sqlite"

def connect_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def execute_script(conn, script):
    conn.executescript(script)
    conn.commit()

def setup_database(conn):
    sql = """
    DROP VIEW IF EXISTS active_loans;
    DROP TRIGGER IF EXISTS log_new_loan;
    DROP INDEX IF EXISTS idx_books_title;
    DROP TABLE IF EXISTS loan_audit;
    DROP TABLE IF EXISTS loans;
    DROP TABLE IF EXISTS members;
    DROP TABLE IF EXISTS books;

    CREATE TABLE books (
        book_id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        author TEXT NOT NULL,
        published_year INTEGER NOT NULL CHECK (published_year > 0),
        genre TEXT NOT NULL
    );

    CREATE TABLE members (
        member_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        join_date TEXT NOT NULL CHECK (join_date > '1900-01-01')
    );

    CREATE TABLE loans (
        loan_id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER NOT NULL,
        member_id INTEGER NOT NULL,
        loan_date TEXT NOT NULL,
        return_date TEXT NOT NULL CHECK (return_date >= loan_date),
        FOREIGN KEY (book_id) REFERENCES books(book_id),
        FOREIGN KEY (member_id) REFERENCES members(member_id)
    );

    CREATE TABLE loan_audit (
        audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
        loan_id INTEGER NOT NULL,
        action TEXT NOT NULL,
        log_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (loan_id) REFERENCES loans(loan_id) ON DELETE CASCADE
    );

    CREATE INDEX idx_books_title ON books(title);

    CREATE VIEW active_loans AS
    SELECT
        l.loan_id,
        b.title AS book_title,
        m.name AS member_name,
        l.loan_date,
        l.return_date
    FROM loans AS l
    JOIN books AS b ON l.book_id = b.book_id
    JOIN members AS m ON l.member_id = m.member_id;

    CREATE TRIGGER log_new_loan
    AFTER INSERT ON loans
    BEGIN
        INSERT INTO loan_audit (loan_id, action)
        VALUES (NEW.loan_id, 'INSERT');
    END;
    """
    execute_script(conn, sql)

def insert_sample_data(conn):
    sql = """
    INSERT INTO books (title, author, published_year, genre) VALUES
        ('To Kill a Mockingbird', 'Harper Lee', 1960, 'Fiction'),
        ('1984', 'George Orwell', 1949, 'Dystopian'),
        ('The Great Gatsby', 'F. Scott Fitzgerald', 1925, 'Fiction'),
        ('The Hobbit', 'J.R.R. Tolkien', 1937, 'Fantasy'),
        ('Pride and Prejudice', 'Jane Austen', 1813, 'Classic');

    INSERT INTO members (name, email, join_date) VALUES
        ('Alice Johnson', 'alice.johnson@example.com', '2020-01-15'),
        ('Bob Smith', 'bob.smith@example.com', '2020-02-20'),
        ('Charlie Brown', 'charlie.brown@example.com', '2020-03-25');

    INSERT INTO loans (book_id, member_id, loan_date, return_date) VALUES
        (1, 1, '2024-01-05', '2024-01-12'),
        (2, 1, '2024-01-10', '2024-01-17'),
        (3, 2, '2024-02-01', '2024-02-08'),
        (4, 2, '2024-02-15', '2024-02-22'),
        (5, 3, '2024-03-01', '2024-03-08');
    """
    execute_script(conn, sql)

def update_loan_and_delete_sample(conn):
    sql = """
    UPDATE loans
    SET return_date = '2024-01-15'
    WHERE loan_id = 1;

    DELETE FROM loans
    WHERE loan_id = 5;
    """
    execute_script(conn, sql)
    print("Updated loan 1 as returned.")
    print("Deleted loan record with loan_id = 5.")

def create_reports(conn):
    print("Member-book loan report:")
    rows = conn.execute("""
        SELECT
            m.member_id,
            m.name AS member_name,
            m.email,
            b.book_id,
            b.title AS book_title,
            b.author,
            l.loan_date,
            l.return_date
        FROM loans AS l
        JOIN members AS m ON l.member_id = m.member_id
        JOIN books AS b ON l.book_id = b.book_id
        ORDER BY l.loan_date
    """).fetchall()

    for row in rows:
        print(dict(row))

    print("\nActive loans view:")
    view_rows = conn.execute("SELECT * FROM active_loans ORDER BY loan_id").fetchall()
    for row in view_rows:
        print(dict(row))

    print("\nLoan audit log:")
    audit_rows = conn.execute(
        "SELECT audit_id, loan_id, action, log_time FROM loan_audit ORDER BY audit_id"
    ).fetchall()
    for row in audit_rows:
        print(dict(row))


def main():
    conn = connect_db()

    try:
        setup_database(conn)
        insert_sample_data(conn)
        update_loan_and_delete_sample(conn)
        create_reports(conn)
    finally:
        conn.close()

if __name__ == "__main__":
    main()

        