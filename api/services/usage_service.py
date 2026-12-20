from datetime import datetime, timedelta, timezone

from financemate_bot.connections import get_connection


# Application-level usage limits

REQUESTS_PER_MINUTE = 3
REQUESTS_PER_DAY = 10
REQUESTS_PER_MONTH = 200

MAX_INPUT_TOKENS = 2000
MAX_OUTPUT_TOKENS = 500

GROQ_REQUESTS_PER_MINUTE = 2


def initialize_usage_table():
    """Create AI usage tracking table if it doesn't exist."""

    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS ai_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                input_tokens INTEGER DEFAULT 0,
                output_tokens INTEGER DEFAULT 0,
                total_tokens INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_ai_usage_user_date
            ON ai_usage (user_id, created_at)
        """)

        connection.commit()

    finally:
        connection.close()


def get_usage_counts(user_id: str) -> dict:
    """Retrieve request counts for a user."""

    connection = get_connection()

    try:
        now = datetime.now(timezone.utc)

        minute_ago = (now - timedelta(minutes=1)).isoformat()
        today = now.replace(
            hour=0, minute=0, second=0, microsecond=0
        ).isoformat()

        month_start = now.replace(
            day=1, hour=0, minute=0,
            second=0, microsecond=0
        ).isoformat()

        cursor = connection.execute("""
            SELECT
                COUNT(*) AS monthly_requests,

                SUM(
                    CASE WHEN created_at >= ?
                    THEN 1 ELSE 0 END
                ) AS daily_requests,

                SUM(
                    CASE WHEN created_at >= ?
                    THEN 1 ELSE 0 END
                ) AS minute_requests,

                COALESCE(SUM(total_tokens), 0) AS total_tokens

            FROM ai_usage

            WHERE user_id = ?
            AND created_at >= ?
        """, (
            today,
            minute_ago,
            user_id,
            month_start
        ))

        row = cursor.fetchone()

        return {
            "monthly_requests": row["monthly_requests"] or 0,
            "daily_requests": row["daily_requests"] or 0,
            "minute_requests": row["minute_requests"] or 0,
            "total_tokens": row["total_tokens"] or 0
        }

    finally:
        connection.close()


def check_usage_limit(user_id: str) -> dict:
    """Check whether the user can make another AI request."""

    usage = get_usage_counts(user_id)

    if usage["minute_requests"] >= REQUESTS_PER_MINUTE:
        return {
            "allowed": False,
            "message": "Per-minute AI request limit exceeded."
        }

    if usage["daily_requests"] >= REQUESTS_PER_DAY:
        return {
            "allowed": False,
            "message": "Daily AI request limit exceeded."
        }

    if usage["monthly_requests"] >= REQUESTS_PER_MONTH:
        return {
            "allowed": False,
            "message": "Monthly AI request limit exceeded."
        }

    return {
        "allowed": True,
        "message": "Usage limit check passed."
    }


def record_usage(
    user_id: str,
    input_tokens: int = 0,
    output_tokens: int = 0
) -> dict:
    """Record actual token consumption after an AI request."""

    if input_tokens < 0 or output_tokens < 0:
        raise ValueError("Token counts cannot be negative.")

    total_tokens = input_tokens + output_tokens

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO ai_usage (
                user_id,
                input_tokens,
                output_tokens,
                total_tokens,
                created_at
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            user_id,
            input_tokens,
            output_tokens,
            total_tokens,
            datetime.now(timezone.utc).isoformat()
        ))

        connection.commit()

        return {
            "status": "success",
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens
        }

    finally:
        connection.close()


def get_usage_summary(user_id: str) -> dict:

    """Return remaining requests and token consumption."""

    usage = get_usage_counts(user_id)

    return {
        "user_id": user_id,

        "requests": {
            "per_minute": usage["minute_requests"],
            "daily_used": usage["daily_requests"],
            "daily_remaining": max(
                0, REQUESTS_PER_DAY - usage["daily_requests"]
            ),
            "monthly_used": usage["monthly_requests"],
            "monthly_remaining": max(
                0, REQUESTS_PER_MONTH - usage["monthly_requests"]
            )
        },

        "total_tokens_used": usage["total_tokens"]
    }

def initialize_provider_table():
    """Initialize global Groq request tracking."""

    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS provider_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                provider TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_provider_requests_date
            ON provider_requests (provider, created_at)
        """)

        connection.commit()

    finally:
        connection.close()


def check_provider_limit() -> dict:
    """Check global Groq request frequency."""

    now = datetime.now(timezone.utc)

    minute_ago = (
        now - timedelta(minutes=1)
    ).isoformat()

    connection = get_connection()

    try:
        cursor = connection.execute("""
            SELECT COUNT(*)
            FROM provider_requests
            WHERE provider = ?
            AND created_at >= ?
        """, ("groq", minute_ago))

        request_count = cursor.fetchone()[0]

        if request_count >= GROQ_REQUESTS_PER_MINUTE:
            return {
                "allowed": False,
                "message": "Global Groq request limit reached. Please try again shortly."
            }

        connection.execute("""
            INSERT INTO provider_requests (
                provider,
                created_at
            )
            VALUES (?, ?)
        """, ("groq", now.isoformat()))

        connection.commit()

        return {
            "allowed": True,
            "message": "Groq provider limit check passed."
        }

    finally:
        connection.close()