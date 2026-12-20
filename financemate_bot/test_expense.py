from financemate_bot.tools import analyze_expenses

print("\n--- All Expenses ---")
print(analyze_expenses())

print("\n--- December 2026 ---")
print(
    analyze_expenses(
        start_date="2026-12-01",
        end_date="2026-12-31"
    )
)

print("\n--- Invalid Date Range ---")
print(
    analyze_expenses(
        start_date="2026-12-20",
        end_date="2026-12-01"
    )
)