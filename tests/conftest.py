import pytest
import sqlite3

@pytest.fixture
def test_db():
    # Create an in-memory SQLite database
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()

    # Create customers table
    cursor.execute("""
        CREATE TABLE customers (
            id INTEGER PRIMARY KEY,
            name TEXT,
            region TEXT
        )
    """)
    cursor.executemany("INSERT INTO customers VALUES (?, ?, ?)", [
        (1, "Alice", "North"),
        (2, "Bob", "South"),
        (3, "Charlie", "East"),
    ])

    # Create sales table
    cursor.execute("""
        CREATE TABLE sales (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            amount REAL,
            FOREIGN KEY(customer_id) REFERENCES customers(id)
        )
    """)
    cursor.executemany("INSERT INTO sales VALUES (?, ?, ?)", [
        (1, 1, 100.0),
        (2, 2, 200.0),
        (3, 3, 150.0),
    ])
    conn.commit()

    yield conn
    conn.close()