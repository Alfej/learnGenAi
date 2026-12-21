from fastmcp import FastMCP
from contextlib import closing
import sqlite3 
import os

db = os.path.join(os.path.dirname(__file__), "test.db")

mcp = FastMCP(
    name="ExpenseTracker")

def init_db():
    """Initialize the database and create the expenses table if it doesn't exist."""
    with closing(sqlite3.connect(db)) as conn, conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                expense TEXT NOT NULL,
                category TEXT NOT NULL,
                reccuring BOOLEAN NOT NULL,
                amountAllocated REAL NULL,
                amountSpent REAL NULL,
                date TEXT  NULL
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS debts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                person TEXT NOT NULL,
                amountBorrowed REAL NOT NULL,
                amountPaid REAL NOT NULL
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Income (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                incomeName TEXT NOT NULL,
                reccuring BOOLEAN NOT NULL,
                amount REAL NOT NULL,
                amountGivenToOthers REAL NULL,
                savedAmount REAL NULL,
                ZakathAmount REAL NULL,
                isZakathPaid BOOLEAN NULL,
                date TEXT  NULL
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                description TEXT NULL
            )
        ''')
        conn.commit()

init_db()

@mcp.tool
def add_expense(expense: str, category: str, reccuring: bool, amountAllocated: float | None = None, amountSpent: float | None = None, date: str | None = None):
    """Add a new expense to the database."""
    with closing(sqlite3.connect(db)) as conn, conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO expenses (expense, category, reccuring, amountAllocated, amountSpent, date)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (expense, category, reccuring, amountAllocated, amountSpent, date))
        conn.commit()

@mcp.tool
def update_expense(expense_id: int, expense: str | None = None, category: str | None = None, reccuring: bool | None = None, amountAllocated: float | None = None, amountSpent: float | None = None, date: str | None = None):
    """Update an existing expense in the database."""
    with closing(sqlite3.connect(db)) as conn, conn:
        cursor = conn.cursor()
        update_fields = []
        update_values = []

        if expense is not None:
            update_fields.append("expense = ?")
            update_values.append(expense)
        if category is not None:
            update_fields.append("category = ?")
            update_values.append(category)
        if reccuring is not None:
            update_fields.append("reccuring = ?")
            update_values.append(reccuring)
        if amountAllocated is not None:
            update_fields.append("amountAllocated = ?")
            update_values.append(amountAllocated)
        if amountSpent is not None:
            update_fields.append("amountSpent = ?")
            update_values.append(amountSpent)
        if date is not None:
            update_fields.append("date = ?")
            update_values.append(date)

        if update_fields:
            update_query = f"UPDATE expenses SET {', '.join(update_fields)} WHERE id = ?"
            update_values.append(expense_id)
            cursor.execute(update_query, tuple(update_values))
            conn.commit()

@mcp.tool
def delete_expense(expense_id: int | None = None, expense: str | None = None, category: str | None = None, reccuring: bool | None = None, amountAllocated: float | None = None, amountSpent: float | None = None, date: str | None = None):
    """Delete an expense from the database."""
    with closing(sqlite3.connect(db)) as conn, conn:
        cursor = conn.cursor()
        delete_query = "DELETE FROM expenses WHERE "
        conditions = []
        values = []

        if expense_id is not None:
            conditions.append("id = ?")
            values.append(expense_id)
        if expense is not None:
            conditions.append("expense = ?")
            values.append(expense)
        if category is not None:
            conditions.append("category = ?")
            values.append(category)
        if reccuring is not None:
            conditions.append("reccuring = ?")
            values.append(reccuring)
        if amountAllocated is not None:
            conditions.append("amountAllocated = ?")
            values.append(amountAllocated)
        if amountSpent is not None:
            conditions.append("amountSpent = ?")
            values.append(amountSpent)
        if date is not None:
            conditions.append("date = ?")
            values.append(date)

        if conditions:
            delete_query += " AND ".join(conditions)
            cursor.execute(delete_query, tuple(values))
            conn.commit()

@mcp.tool
def get_expense(expense_id: int | None = None, expense: str | None = None, category: str | None = None, reccuring: bool | None = None, amountAllocated: float | None = None, amountSpent: float | None = None, date: str | None = None) -> list[dict]:
    """Retrieve a specific or all expenses from the database."""
    with closing(sqlite3.connect(db)) as conn, conn:
        cursor = conn.cursor()
        query = "SELECT * FROM expenses "
        conditions = []
        values = []

        if expense_id is not None:
            conditions.append("id = ?")
            values.append(expense_id)
        if expense is not None:
            conditions.append("expense = ?")
            values.append(expense)
        if category is not None:
            conditions.append("category = ?")
            values.append(category)
        if reccuring is not None:
            conditions.append("reccuring = ?")
            values.append(reccuring)
        if amountAllocated is not None:
            conditions.append("amountAllocated = ?")
            values.append(amountAllocated)
        if amountSpent is not None:
            conditions.append("amountSpent = ?")
            values.append(amountSpent)
        if date is not None:
            conditions.append("date = ?")
            values.append(date)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        cursor.execute(query, tuple(values))
        rows = cursor.fetchall()

    return [{
            "id": row[0],
            "expense": row[1],
            "category": row[2],
            "reccuring": bool(row[3]),
            "amountAllocated": row[4],
            "amountSpent": row[5],
            "date": row[6]
        }
        for row in rows
    ]

@mcp.tool
def add_debt(person: str, amountBorrowed: float, amountPaid: float):
    """Add a new debt to the database."""
    with closing(sqlite3.connect(db)) as conn, conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO debts (person, amountBorrowed, amountPaid)
            VALUES (?, ?, ?)
        ''', (person, amountBorrowed, amountPaid))
        conn.commit()

@mcp.tool
def update_debt(debt_id: int | None = None, person: str | None = None, amountBorrowed: float | None = None, amountPaid: float | None = None):
    """Update an existing debt in the database."""
    with closing(sqlite3.connect(db)) as conn, conn:
        cursor = conn.cursor()
        update_fields = []
        update_values = []

        if person is not None:
            update_fields.append("person = ?")
            update_values.append(person)
        if amountBorrowed is not None:
            update_fields.append("amountBorrowed = ?")
            update_values.append(amountBorrowed)
        if amountPaid is not None:
            update_fields.append("amountPaid = ?")
            update_values.append(amountPaid)

        if update_fields:
            update_query = f"UPDATE debts SET {', '.join(update_fields)} WHERE id = ?"
            update_values.append(debt_id)
            cursor.execute(update_query, tuple(update_values))
            conn.commit()

@mcp.tool
def delete_debt(debt_id: int | None = None, person: str | None = None, amountBorrowed: float | None = None, amountPaid: float | None = None):
    """Delete a debt from the database."""
    with closing(sqlite3.connect(db)) as conn, conn:
        cursor = conn.cursor()
        delete_query = "DELETE FROM debts WHERE "
        conditions = []
        values = []

        if debt_id is not None:
            conditions.append("id = ?")
            values.append(debt_id)
        if person is not None:
            conditions.append("person = ?")
            values.append(person)
        if amountBorrowed is not None:
            conditions.append("amountBorrowed = ?")
            values.append(amountBorrowed)
        if amountPaid is not None:
            conditions.append("amountPaid = ?")
            values.append(amountPaid)

        if conditions:
            delete_query += " AND ".join(conditions)
            cursor.execute(delete_query, tuple(values))
            conn.commit()

@mcp.tool
def get_debt(debt_id: int | None = None, person: str | None = None, amountBorrowed: float | None = None, amountPaid: float | None = None) -> list[dict]:
    """Retrieve a specific or all debts from the database."""
    with closing(sqlite3.connect(db)) as conn, conn:
        cursor = conn.cursor()
        query = "SELECT * FROM debts "
        conditions = []
        values = []

        if debt_id is not None:
            conditions.append("id = ?")
            values.append(debt_id)
        if person is not None:
            conditions.append("person = ?")
            values.append(person)
        if amountBorrowed is not None:
            conditions.append("amountBorrowed = ?")
            values.append(amountBorrowed)
        if amountPaid is not None:
            conditions.append("amountPaid = ?")
            values.append(amountPaid)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        cursor.execute(query, tuple(values))
        rows = cursor.fetchall()

    return [{
            "id": row[0],
            "person": row[1],
            "amountBorrowed": row[2],
            "amountPaid": row[3]
        }
        for row in rows
    ]

@mcp.tool
def add_income(incomeName: str, reccuring: bool, amount: float, amountGivenToOthers: float | None = None, date: str | None = None, isZakathPaid: bool | None = False):
    """Add a new income to the database."""
    amountGivenToOthers = 0
    ZakathAmount = 0
    savedAmount = amount
    if not reccuring:
        amountGivenToOthers = amountGivenToOthers if amountGivenToOthers is not None else 0
        savedAmount = amount - amountGivenToOthers
        ZakathAmount = savedAmount * 0.025
    with closing(sqlite3.connect(db)) as conn, conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO Income (incomeName, reccuring, amount, amountGivenToOthers, savedAmount, ZakathAmount, date, isZakathPaid)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (incomeName, reccuring, amount, amountGivenToOthers, savedAmount, ZakathAmount, date, isZakathPaid))
        conn.commit()

@mcp.tool
def get_income(incomeName: str | None = None, reccuring: bool | None = None, amount: float | None = None, amountGivenToOthers: float | None = None, date: str | None = None, isZakathPaid: bool | None = None) -> list[dict]:
    """Retrieve a specific or all income from the database."""
    with closing(sqlite3.connect(db)) as conn, conn:
        cursor = conn.cursor()
        query = "SELECT incomeName, reccuring, amount, amountGivenToOthers, savedAmount, ZakathAmount, date, isZakathPaid FROM Income"
        conditions = []
        values = []

        if incomeName is not None:
            conditions.append("incomeName = ?")
            values.append(incomeName)
        if reccuring is not None:
            conditions.append("reccuring = ?")
            values.append(reccuring)
        if amount is not None:
            conditions.append("amount = ?")
            values.append(amount)
        if amountGivenToOthers is not None:
            conditions.append("amountGivenToOthers = ?")
            values.append(amountGivenToOthers)
        if date is not None:
            conditions.append("date = ?")
            values.append(date)
        if isZakathPaid is not None:
            conditions.append("isZakathPaid = ?")
            values.append(isZakathPaid)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        cursor.execute(query, tuple(values))
        rows = cursor.fetchall()

    return [{
            "incomeName": row[0],
            "reccuring": row[1],
            "amount": row[2],
            "amountGivenToOthers": row[3],
            "savedAmount": row[4],
            "ZakathAmount": row[5],
            "date": row[6],
            "isZakathPaid": row[7]
        }
        for row in rows
    ]

@mcp.tool
def update_income(incomeName: str | None = None, reccuring: bool | None = None, amount: float | None = None, amountGivenToOthers: float | None = None, date: str | None = None, isZakathPaid: bool | None = None):
    """Update an existing income in the database."""
    with closing(sqlite3.connect(db)) as conn, conn:
        cursor = conn.cursor()
        update_fields = []
        update_values = []

        if incomeName is not None:
            update_fields.append("incomeName = ?")
            update_values.append(incomeName)
        if reccuring is not None:
            update_fields.append("reccuring = ?")
            update_values.append(reccuring)
        if amount is not None:
            update_fields.append("amount = ?")
            update_values.append(amount)
        if amountGivenToOthers is not None:
            update_fields.append("amountGivenToOthers = ?")
            update_values.append(amountGivenToOthers)
        if date is not None:
            update_fields.append("date = ?")
            update_values.append(date)
        if isZakathPaid is not None:
            update_fields.append("isZakathPaid = ?")
            update_values.append(isZakathPaid)

        if update_fields:
            update_query = f"UPDATE Income SET {', '.join(update_fields)} WHERE incomeName = ?"
            update_values.append(incomeName)
            cursor.execute(update_query, tuple(update_values))
            conn.commit()

@mcp.tool
def delete_income(incomeName: str | None = None, reccuring: bool | None = None, amount: float | None = None, amountGivenToOthers: float | None = None, date: str | None = None, isZakathPaid: bool | None = None):
    """Delete an income from the database."""
    with closing(sqlite3.connect(db)) as conn, conn:
        cursor = conn.cursor()
        delete_query = "DELETE FROM Income WHERE "
        conditions = []
        values = []

        if incomeName is not None:
            conditions.append("incomeName = ?")
            values.append(incomeName)
        if reccuring is not None:
            conditions.append("reccuring = ?")
            values.append(reccuring)
        if amount is not None:
            conditions.append("amount = ?")
            values.append(amount)
        if amountGivenToOthers is not None:
            conditions.append("amountGivenToOthers = ?")
            values.append(amountGivenToOthers)
        if date is not None:
            conditions.append("date = ?")
            values.append(date)
        if isZakathPaid is not None:
            conditions.append("isZakathPaid = ?")
            values.append(isZakathPaid)

        if conditions:
            delete_query += " AND ".join(conditions)
            cursor.execute(delete_query, tuple(values))
            conn.commit()

@mcp.tool
def add_category(category: str, description: str | None = None):
    """Add a new category to the database."""
    with closing(sqlite3.connect(db)) as conn, conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO categories (category, description)
            VALUES (?, ?)
        ''', (category, description))
        conn.commit()

@mcp.tool
def get_category(category: str | None = None, description: str | None = None) -> list[dict]:
    """Retrieve a specific or all category from the database."""
    with closing(sqlite3.connect(db)) as conn, conn:
        cursor = conn.cursor()
        query = "SELECT * FROM categories"
        conditions = []
        values = []

        if category is not None:
            conditions.append("category = ?")
            values.append(category)
        if description is not None:
            conditions.append("description = ?")
            values.append(description)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        cursor.execute(query, tuple(values))
        rows = cursor.fetchall()

    return [{
            "id": row[0],
            "category": row[1],
            "description": row[2]
        }
        for row in rows
    ]

@mcp.tool
def update_category(category: str | None = None, description: str | None = None):
    """Update an existing category in the database."""
    with closing(sqlite3.connect(db)) as conn, conn:
        cursor = conn.cursor()
        update_fields = []
        update_values = []

        if category is not None:
            update_fields.append("category = ?")
            update_values.append(category)
        if description is not None:
            update_fields.append("description = ?")
            update_values.append(description)

        if update_fields:
            update_query = f"UPDATE categories SET {', '.join(update_fields)} WHERE category = ?"
            update_values.append(category)
            cursor.execute(update_query, tuple(update_values))
            conn.commit()

@mcp.tool
def delete_category(category: str | None = None, description: str | None = None):
    """Delete a category from the database."""
    with closing(sqlite3.connect(db)) as conn, conn:
        cursor = conn.cursor()
        delete_query = "DELETE FROM categories WHERE "
        conditions = []
        values = []

        if category is not None:
            conditions.append("category = ?")
            values.append(category)
        if description is not None:
            conditions.append("description = ?")
            values.append(description)

        if conditions:
            delete_query += " AND ".join(conditions)
            cursor.execute(delete_query, tuple(values))
            conn.commit()

@mcp.tool
def clear_tables():
    """Clear all data from the expenses, debts, Income, and categories tables."""
    with closing(sqlite3.connect(db)) as conn, conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM expenses")
        cursor.execute("DELETE FROM debts")
        cursor.execute("DELETE FROM Income")
        cursor.execute("DELETE FROM categories")
        conn.commit()

def main():
    mcp.run()
