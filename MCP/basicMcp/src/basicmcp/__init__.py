import os

import psycopg
from dotenv import load_dotenv
from fastmcp import FastMCP

load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", ".env"))

mcp = FastMCP(name="ExpenseTracker")


def connect_db():
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError(
            "DATABASE_URL is not set. Add the Neon PostgreSQL pooled connection "
            "string to an environment variable or .env file."
        )
    return psycopg.connect(database_url)


def init_db():
    """Create the expense-tracker tables in Neon when they do not exist."""
    with connect_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id BIGSERIAL PRIMARY KEY,
                    expense TEXT NOT NULL,
                    category TEXT NOT NULL,
                    reccuring BOOLEAN NOT NULL,
                    amount_allocated DOUBLE PRECISION,
                    amount_spent DOUBLE PRECISION,
                    date TEXT
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS debts (
                    id BIGSERIAL PRIMARY KEY,
                    person TEXT NOT NULL,
                    amount_borrowed DOUBLE PRECISION NOT NULL,
                    amount_paid DOUBLE PRECISION NOT NULL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS income (
                    income_name TEXT PRIMARY KEY,
                    reccuring BOOLEAN NOT NULL,
                    amount DOUBLE PRECISION NOT NULL,
                    amount_given_to_others DOUBLE PRECISION,
                    saved_amount DOUBLE PRECISION,
                    zakath_amount DOUBLE PRECISION,
                    is_zakath_paid BOOLEAN,
                    date TEXT
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS categories (
                    id BIGSERIAL PRIMARY KEY,
                    category TEXT NOT NULL,
                    description TEXT
                )
            """)


@mcp.tool
def add_expense(expense: str, category: str, reccuring: bool,
                amountAllocated: float | None = None,
                amountSpent: float | None = None,
                date: str | None = None):
    with connect_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO expenses
                    (expense, category, reccuring, amount_allocated, amount_spent, date)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (expense, category, reccuring, amountAllocated, amountSpent, date))


@mcp.tool
def update_expense(expense_id: int, expense: str | None = None,
                   category: str | None = None, reccuring: bool | None = None,
                   amountAllocated: float | None = None,
                   amountSpent: float | None = None, date: str | None = None):
    fields = []
    values = []
    for column, value in (
        ("expense", expense),
        ("category", category),
        ("reccuring", reccuring),
        ("amount_allocated", amountAllocated),
        ("amount_spent", amountSpent),
        ("date", date),
    ):
        if value is not None:
            fields.append(f"{column} = %s")
            values.append(value)
    if fields:
        values.append(expense_id)
        with connect_db() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    f"UPDATE expenses SET {', '.join(fields)} WHERE id = %s",
                    tuple(values),
                )


@mcp.tool
def delete_expense(expense_id: int | None = None, expense: str | None = None,
                   category: str | None = None, reccuring: bool | None = None,
                   amountAllocated: float | None = None,
                   amountSpent: float | None = None, date: str | None = None):
    conditions = []
    values = []
    for column, value in (
        ("id", expense_id),
        ("expense", expense),
        ("category", category),
        ("reccuring", reccuring),
        ("amount_allocated", amountAllocated),
        ("amount_spent", amountSpent),
        ("date", date),
    ):
        if value is not None:
            conditions.append(f"{column} = %s")
            values.append(value)
    if conditions:
        with connect_db() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    f"DELETE FROM expenses WHERE {' AND '.join(conditions)}",
                    tuple(values),
                )


@mcp.tool
def get_expense(expense_id: int | None = None, expense: str | None = None,
                category: str | None = None, reccuring: bool | None = None,
                amountAllocated: float | None = None,
                amountSpent: float | None = None, date: str | None = None) -> list[dict]:
    conditions = []
    values = []
    for column, value in (
        ("id", expense_id),
        ("expense", expense),
        ("category", category),
        ("reccuring", reccuring),
        ("amount_allocated", amountAllocated),
        ("amount_spent", amountSpent),
        ("date", date),
    ):
        if value is not None:
            conditions.append(f"{column} = %s")
            values.append(value)
    query = "SELECT id, expense, category, reccuring, amount_allocated, amount_spent, date FROM expenses"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    with connect_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, tuple(values))
            rows = cursor.fetchall()
    return [
        {
            "id": row[0],
            "expense": row[1],
            "category": row[2],
            "reccuring": row[3],
            "amountAllocated": row[4],
            "amountSpent": row[5],
            "date": row[6],
        }
        for row in rows
    ]


@mcp.tool
def add_debt(person: str, amountBorrowed: float, amountPaid: float):
    with connect_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO debts (person, amount_borrowed, amount_paid)
                VALUES (%s, %s, %s)
            """, (person, amountBorrowed, amountPaid))


@mcp.tool
def update_debt(debt_id: int | None = None, person: str | None = None,
                amountBorrowed: float | None = None,
                amountPaid: float | None = None):
    fields = []
    values = []
    for column, value in (
        ("person", person),
        ("amount_borrowed", amountBorrowed),
        ("amount_paid", amountPaid),
    ):
        if value is not None:
            fields.append(f"{column} = %s")
            values.append(value)
    if debt_id is not None and fields:
        values.append(debt_id)
        with connect_db() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    f"UPDATE debts SET {', '.join(fields)} WHERE id = %s",
                    tuple(values),
                )


@mcp.tool
def delete_debt(debt_id: int | None = None, person: str | None = None,
                amountBorrowed: float | None = None,
                amountPaid: float | None = None):
    conditions = []
    values = []
    for column, value in (
        ("id", debt_id),
        ("person", person),
        ("amount_borrowed", amountBorrowed),
        ("amount_paid", amountPaid),
    ):
        if value is not None:
            conditions.append(f"{column} = %s")
            values.append(value)
    if conditions:
        with connect_db() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    f"DELETE FROM debts WHERE {' AND '.join(conditions)}",
                    tuple(values),
                )


@mcp.tool
def get_debt(debt_id: int | None = None, person: str | None = None,
             amountBorrowed: float | None = None,
             amountPaid: float | None = None) -> list[dict]:
    conditions = []
    values = []
    for column, value in (
        ("id", debt_id),
        ("person", person),
        ("amount_borrowed", amountBorrowed),
        ("amount_paid", amountPaid),
    ):
        if value is not None:
            conditions.append(f"{column} = %s")
            values.append(value)
    query = "SELECT id, person, amount_borrowed, amount_paid FROM debts"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    with connect_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, tuple(values))
            rows = cursor.fetchall()
    return [
        {"id": row[0], "person": row[1], "amountBorrowed": row[2], "amountPaid": row[3]}
        for row in rows
    ]


@mcp.tool
def add_income(incomeName: str, reccuring: bool, amount: float,
               amountGivenToOthers: float | None = None,
               date: str | None = None, isZakathPaid: bool | None = False):
    amountGivenToOthers = amountGivenToOthers or 0
    savedAmount = amount
    zakathAmount = 0
    if not reccuring:
        savedAmount = amount - amountGivenToOthers
        zakathAmount = savedAmount * 0.025
    with connect_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO income
                    (income_name, reccuring, amount, amount_given_to_others,
                     saved_amount, zakath_amount, date, is_zakath_paid)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (incomeName, reccuring, amount, amountGivenToOthers,
                  savedAmount, zakathAmount, date, isZakathPaid))


@mcp.tool
def get_income(incomeName: str | None = None, reccuring: bool | None = None,
               amount: float | None = None,
               amountGivenToOthers: float | None = None,
               date: str | None = None, isZakathPaid: bool | None = None) -> list[dict]:
    conditions = []
    values = []
    for column, value in (
        ("income_name", incomeName),
        ("reccuring", reccuring),
        ("amount", amount),
        ("amount_given_to_others", amountGivenToOthers),
        ("date", date),
        ("is_zakath_paid", isZakathPaid),
    ):
        if value is not None:
            conditions.append(f"{column} = %s")
            values.append(value)
    query = """
        SELECT income_name, reccuring, amount, amount_given_to_others,
               saved_amount, zakath_amount, date, is_zakath_paid
        FROM income
    """
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    with connect_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, tuple(values))
            rows = cursor.fetchall()
    return [
        {
            "incomeName": row[0],
            "reccuring": row[1],
            "amount": row[2],
            "amountGivenToOthers": row[3],
            "savedAmount": row[4],
            "ZakathAmount": row[5],
            "date": row[6],
            "isZakathPaid": row[7],
        }
        for row in rows
    ]


@mcp.tool
def update_income(incomeName: str | None = None, reccuring: bool | None = None,
                  amount: float | None = None,
                  amountGivenToOthers: float | None = None,
                  date: str | None = None, isZakathPaid: bool | None = None):
    fields = []
    values = []
    for column, value in (
        ("reccuring", reccuring),
        ("amount", amount),
        ("amount_given_to_others", amountGivenToOthers),
        ("date", date),
        ("is_zakath_paid", isZakathPaid),
    ):
        if value is not None:
            fields.append(f"{column} = %s")
            values.append(value)
    if incomeName is not None and fields:
        values.append(incomeName)
        with connect_db() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    f"UPDATE income SET {', '.join(fields)} WHERE income_name = %s",
                    tuple(values),
                )


@mcp.tool
def delete_income(incomeName: str | None = None, reccuring: bool | None = None,
                  amount: float | None = None,
                  amountGivenToOthers: float | None = None,
                  date: str | None = None, isZakathPaid: bool | None = None):
    conditions = []
    values = []
    for column, value in (
        ("income_name", incomeName),
        ("reccuring", reccuring),
        ("amount", amount),
        ("amount_given_to_others", amountGivenToOthers),
        ("date", date),
        ("is_zakath_paid", isZakathPaid),
    ):
        if value is not None:
            conditions.append(f"{column} = %s")
            values.append(value)
    if conditions:
        with connect_db() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    f"DELETE FROM income WHERE {' AND '.join(conditions)}",
                    tuple(values),
                )


@mcp.tool
def add_category(category: str, description: str | None = None):
    with connect_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO categories (category, description)
                VALUES (%s, %s)
            """, (category, description))


@mcp.tool
def get_category(category: str | None = None,
                 description: str | None = None) -> list[dict]:
    conditions = []
    values = []
    for column, value in (("category", category), ("description", description)):
        if value is not None:
            conditions.append(f"{column} = %s")
            values.append(value)
    query = "SELECT id, category, description FROM categories"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    with connect_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, tuple(values))
            rows = cursor.fetchall()
    return [
        {"id": row[0], "category": row[1], "description": row[2]}
        for row in rows
    ]


@mcp.tool
def update_category(category: str | None = None,
                    description: str | None = None):
    if category is not None and description is not None:
        with connect_db() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE categories
                    SET description = %s
                    WHERE category = %s
                """, (description, category))


@mcp.tool
def delete_category(category: str | None = None,
                    description: str | None = None):
    conditions = []
    values = []
    for column, value in (("category", category), ("description", description)):
        if value is not None:
            conditions.append(f"{column} = %s")
            values.append(value)
    if conditions:
        with connect_db() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    f"DELETE FROM categories WHERE {' AND '.join(conditions)}",
                    tuple(values),
                )


@mcp.tool
def clear_tables():
    """Clear all data from the expense, debt, income, and category tables."""
    with connect_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM expenses")
            cursor.execute("DELETE FROM debts")
            cursor.execute("DELETE FROM income")
            cursor.execute("DELETE FROM categories")


def main():
    init_db()
    mcp.run()
