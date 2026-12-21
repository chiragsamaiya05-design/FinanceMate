import pytest

from financemate_bot import connections
from financemate_bot.tools import (
    add_expense,
    get_expenses,
    analyze_expenses
)


@pytest.fixture(autouse=True)
def setup_test_database(tmp_path, monkeypatch):
    """Use a separate temporary database for every test."""

    test_db = tmp_path / "test_finance.db"

    monkeypatch.setattr(connections, "DB_PATH", test_db)

    connections.initialize_database()


def test_add_expense():

    result = add_expense(
        amount=500,
        category="Food",
        description="Lunch"
    )

    assert result["status"] == "success"
    assert result["amount"] == 500
    assert result["category"] == "Food"


def test_add_invalid_expense():

    result = add_expense(
        amount=0,
        category="Food",
        description="Lunch"
    )

    assert result["status"] == "error"


def test_get_expenses():

    add_expense(250, "Food", "Breakfast")

    result = get_expenses(limit=5)

    assert result["status"] == "success"
    assert result["total_records"] == 1


def test_filter_expenses():

    add_expense(250, "Food", "Breakfast")
    add_expense(500, "Shopping", "Clothes")

    result = get_expenses(category="Food")

    assert result["total_records"] == 1
    assert result["expenses"][0]["category"] == "Food"


def test_analyze_expenses():

    add_expense(200, "Food", "Lunch")
    add_expense(300, "Shopping", "Shoes")

    result = analyze_expenses()

    assert result["status"] == "success"
    assert result["total_spending"] == 500
    assert result["total_expenses"] == 2
    assert result["average_expense"] == 250


def test_invalid_date():

    result = analyze_expenses(
        start_date="invalid-date"
    )

    assert result["status"] == "error"