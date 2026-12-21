from datetime import date
from collections import defaultdict
from typing import Optional

from .connections import get_connection, initialize_database


def add_expense(
    amount: float,
    category: str,
    description: str = ""
) -> dict:

    if amount <= 0:
        return {
            "status": "error",
            "message": "Amount must be greater than zero."
        }

    if not category or not category.strip():
        return {
            "status": "error",
            "message": "Category cannot be empty."
        }

    initialize_database()

    connection = None

    try:
        connection = get_connection()

        expense_date = date.today().isoformat()

        description = description or ""

        cursor = connection.execute(
            """
            INSERT INTO expenses
            (amount, category, description, expense_date)
            VALUES (?, ?, ?, ?)
            """,
            (
                amount,
                category.strip(),
                description.strip(),
                expense_date
            )
        )

        connection.commit()

        return {
            "status": "success",
            "message": "Expense added successfully.",
            "expense_id": cursor.lastrowid,
            "amount": amount,
            "category": category.strip(),
            "description": description.strip(),
            "expense_date": expense_date
        }

    except Exception as e:

        if connection:
            connection.rollback()

        return {
            "status": "error",
            "message": str(e)
        }

    finally:

        if connection:
            connection.close()


def get_expenses(
    category: Optional[str] = None,
    limit: int = 10
) -> dict:

    if limit <= 0:
        return {
            "status": "error",
            "message": "Limit must be greater than zero."
        }

    initialize_database()

    connection = None

    try:
        connection = get_connection()

        if category and category.strip():

            cursor = connection.execute(
                """
                SELECT * FROM expenses
                WHERE LOWER(category) = LOWER(?)
                ORDER BY id DESC
                LIMIT ?
                """,
                (category.strip(), limit)
            )

        else:

            cursor = connection.execute(
                """
                SELECT * FROM expenses
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,)
            )

        expenses = [
            dict(row) for row in cursor.fetchall()
        ]

        return {
            "status": "success",
            "total_records": len(expenses),
            "expenses": expenses
        }

    except Exception as e:

        return {
            "status": "error",
            "message": str(e)
        }

    finally:

        if connection:
            connection.close()


def analyze_expenses(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
) -> dict:

    connection = None

    try:

        if start_date:
            date.fromisoformat(start_date)

        if end_date:
            date.fromisoformat(end_date)

        if start_date and end_date and start_date > end_date:
            return {
                "status": "error",
                "message": "Start date cannot be after end date."
            }

        initialize_database()

        connection = get_connection()

        query = """
            SELECT amount, category, expense_date
            FROM expenses
            WHERE 1=1
        """

        params = []

        if start_date:
            query += " AND expense_date >= ?"
            params.append(start_date)

        if end_date:
            query += " AND expense_date <= ?"
            params.append(end_date)

        cursor = connection.execute(query, params)

        expenses = cursor.fetchall()

        if not expenses:
            return {
                "status": "success",
                "message": "No expenses found.",
                "total_spending": 0,
                "total_expenses": 0,
                "average_expense": 0,
                "category_wise_spending": {},
                "highest_spending_category": None
            }

        total_spending = sum(
            expense["amount"] for expense in expenses
        )

        total_expenses = len(expenses)

        category_spending = defaultdict(float)

        for expense in expenses:
            category_spending[expense["category"]] += expense["amount"]

        highest_category = max(
            category_spending,
            key=category_spending.get
        )

        return {
            "status": "success",
            "total_spending": round(total_spending, 2),
            "total_expenses": total_expenses,
            "average_expense": round(
                total_spending / total_expenses, 2
            ),
            "category_wise_spending": dict(category_spending),
            "highest_spending_category": highest_category
        }

    except ValueError:
        return {
            "status": "error",
            "message": "Invalid date. Use YYYY-MM-DD format."
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

    finally:

        if connection:
            connection.close()