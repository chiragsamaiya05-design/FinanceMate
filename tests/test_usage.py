
from api.services.usage_service import (
    initialize_usage_table,
    check_usage_limit,
    record_usage,
    get_usage_summary
)


initialize_usage_table()

user_id = "test_user_001"

print("\n--- Initial Usage ---")
print(get_usage_summary(user_id))

print("\n--- Check Usage Limit ---")
print(check_usage_limit(user_id))

print("\n--- Record AI Usage ---")
print(record_usage(
    user_id=user_id,
    input_tokens=500,
    output_tokens=200
))

print("\n--- Updated Usage ---")
print(get_usage_summary(user_id))