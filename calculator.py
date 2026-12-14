def calculate_late_fee(amount, days_overdue):

    if amount < 0 or days_overdue < 0:
        raise ValueError("Inputs cannot be negative")

    late_fee = amount * 0.01 * days_overdue / 30

    return round(late_fee, 2)


result = calculate_late_fee(12000, 20)

print("Late fee:", result)