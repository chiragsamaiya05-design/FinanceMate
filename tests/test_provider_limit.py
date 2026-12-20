from api.services.usage_service import (
    initialize_provider_table,
    check_provider_limit
)

initialize_provider_table()

print("\n--- Provider Request 1 ---")
print(check_provider_limit())

print("\n--- Provider Request 2 ---")
print(check_provider_limit())

print("\n--- Provider Request 3 ---")
print(check_provider_limit())