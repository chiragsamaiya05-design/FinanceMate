from fastapi.testclient import TestClient

from api.main import app

import api.routes.chat as chat_route
import api.routes.expenses as expense_route
import api.routes.usage as usage_route


client = TestClient(app)


# -------------------------------
# Health API Tests
# -------------------------------

def test_root_endpoint():

    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_health_endpoint():

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


# -------------------------------
# Expense API Tests
# -------------------------------

def test_get_expenses(monkeypatch):

    def mock_get_expenses(category=None, limit=10):
        return {
            "status": "success",
            "total_records": 1,
            "expenses": [
                {
                    "id": 1,
                    "amount": 250,
                    "category": "Food",
                    "description": "Lunch",
                    "expense_date": "2026-12-20"
                }
            ]
        }

    monkeypatch.setattr(
        expense_route,
        "get_expenses",
        mock_get_expenses
    )

    response = client.get("/api/v1/expenses?limit=10")

    assert response.status_code == 200
    assert response.json()["data"]["total_records"] == 1


def test_expense_category_filter(monkeypatch):

    def mock_get_expenses(category=None, limit=10):
        assert category == "Food"

        return {
            "status": "success",
            "total_records": 0,
            "expenses": []
        }

    monkeypatch.setattr(
        expense_route,
        "get_expenses",
        mock_get_expenses
    )

    response = client.get(
        "/api/v1/expenses?category=Food&limit=5"
    )

    assert response.status_code == 200


def test_invalid_expense_limit():

    response = client.get(
        "/api/v1/expenses?limit=0"
    )

    assert response.status_code == 422


# -------------------------------
# Usage API Tests
# -------------------------------

def test_get_usage(monkeypatch):

    def mock_get_usage_summary(user_id):

        return {
            "user_id": user_id,
            "requests": {
                "daily_used": 2,
                "daily_remaining": 8,
                "monthly_used": 5,
                "monthly_remaining": 195
            },
            "total_tokens_used": 1500
        }

    monkeypatch.setattr(
        usage_route,
        "get_usage_summary",
        mock_get_usage_summary
    )

    response = client.get(
        "/api/v1/usage?user_id=test_user"
    )

    assert response.status_code == 200

    assert (
        response.json()["data"]["requests"]["daily_remaining"]
        == 8
    )


# -------------------------------
# Chat API Tests
# -------------------------------

def test_chat_endpoint(monkeypatch):

    async def mock_generate_response(
        user_id,
        message,
        session_id=None
    ):
        return {
            "status": "success",
            "session_id": "test-session",
            "message": "Hello! I am FinanceMate.",
            "token_usage": {
                "input_tokens": 100,
                "output_tokens": 50,
                "total_tokens": 150
            }
        }

    monkeypatch.setattr(
        chat_route,
        "generate_response",
        mock_generate_response
    )

    monkeypatch.setattr(
        chat_route,
        "check_provider_limit",
        lambda: {
            "allowed": True,
            "message": "Provider limit check passed."
        }
    )

    monkeypatch.setattr(
        chat_route,
        "check_usage_limit",
        lambda user_id: {"allowed": True}
    )

    monkeypatch.setattr(
        chat_route,
        "record_usage",
        lambda **kwargs: {"status": "success"}
    )

    monkeypatch.setattr(
        chat_route,
        "get_usage_summary",
        lambda user_id: {
            "requests": {
                "daily_remaining": 9,
                "monthly_remaining": 199
            }
        }
    )

    response = client.post(
        "/api/v1/chat",
        json={
            "user_id": "test_user",
            "message": "Hello FinanceMate",
            "session_id": None
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert response.json()["session_id"] == "test-session"


def test_chat_usage_limit_exceeded(monkeypatch):

    monkeypatch.setattr(
        chat_route,
        "check_usage_limit",
        lambda user_id: {
            "allowed": False,
            "message": "Daily limit exceeded"
        }
    )

    response = client.post(
        "/api/v1/chat",
        json={
            "user_id": "test_user",
            "message": "Show my expenses"
        }
    )

    assert response.status_code == 429