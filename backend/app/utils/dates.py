from datetime import date


def budget_month_label(start_date: date, end_date: date, start_day: int) -> str:
    """A budget month with start day < 20 takes the starting month; otherwise ending month."""
    ref = start_date if start_day < 20 else end_date
    return f"{ref.year:04d}-{ref.month:02d}"
