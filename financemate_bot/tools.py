from datetime import date

from collections import defaultdict

from .connections import get_connection,initilization_database

def add_expense(
        amount : float,
        category : str,
        description : str
) -> dict:
    """
    Add a new expense to the SQLite database.

    Args:
        amount: Expense amount in INR.
        category: Expense category.
        description: Description of the expense.

    Returns:
        Dictionary containing operation status and expense details.
    """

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

    initilization_database()

    connection = None

    try :
        connection = get_connection()
        expense_date = date.today().isoformat()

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

        expense_id = cursor.lastrowid

        return{
            "status": "success",
            "message": "Expense added successfully.",
            "expense_id": expense_id,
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
            "message": f"Failed to add expense: {str(e)}"

        }
    finally:
        if connection:
            connection.close()


from typing import Optional


def get_expenses(
    category: Optional[str] = None,
    limit: int = 10
) -> dict:
    """
    Retrieve expenses from the database.

    Args:
        category: Optional expense category filter.
        limit: Maximum number of records to retrieve.

    Returns:
        Dictionary containing expense records.
    """

    # 1. Validate limit
    if limit <= 0:
        return {
            "status": "error",
            "message": "Limit must be greater than zero."
        }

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

        
        rows = cursor.fetchall()

        
        expenses = [dict(row) for row in rows]

        
        return {
            "status": "success",
            "total_records": len(expenses),
            "expenses": expenses
        }

    except Exception as e:

        return {
            "status": "error",
            "message": f"Failed to retrieve expenses: {str(e)}"
        }

    finally:

        if connection:
            connection.close()

def analyze_expenses(
    start_date: str = None,
    end_date: str = None
) -> dict:
    """
    Analyze expenses within an optional date range.

    Date format: YYYY-MM-DD
    """

    connection = None

    try:
        # Validate date inputs
        if start_date:
            date.fromisoformat(start_date)

        if end_date:
            date.fromisoformat(end_date)

        if start_date and end_date and start_date > end_date:
            return {
                "status": "error",
                "message": "Start date cannot be after end date."
            }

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
                "message": "No expenses found for this period.",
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
            "start_date": start_date,
            "end_date": end_date,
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
            "message": f"Analytics failed: {str(e)}"
        }

    finally:
        if connection:
            connection.close()

    
    