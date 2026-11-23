from datetime import date, timedelta


def calculate_occurrence_dates(
    frequency: str, rule_start_date: date, range_start: date, range_end: date
) -> list[date]:

    if range_end < range_start:
        raise ValueError("Invalid date range")

    if frequency not in ("daily", "weekly"):
        raise ValueError("Invalid frequency")

    current_date = max(rule_start_date, range_start)
    occurrence_dates = []

    while current_date <= range_end:
        if frequency == "daily":
            occurrence_dates.append(current_date)
            current_date += timedelta(days=1)

        elif current_date.weekday() == rule_start_date.weekday():
            occurrence_dates.append(current_date)
            current_date += timedelta(days=7)

        else:
            current_date += timedelta(days=1)

    return occurrence_dates
