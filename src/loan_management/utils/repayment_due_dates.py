from calendar import monthrange
from datetime import date, datetime


def generate_monthly_due_dates(
    first_due_date: date,
    number_of_installments: int,
) -> tuple[date, ...]:
    """
    Generate monthly repayment due dates while preserving the original
    day of the month wherever possible.

    Args:
        first_due_date: Due date of the first installment.
        number_of_installments: Total number of installments required.

    Returns:
        A tuple containing the monthly installment due dates.

    Raises:
        TypeError: If the input types are invalid.
        ValueError: If the number of installments is not positive.
    """
    if  isinstance(first_due_date, datetime) or not isinstance(first_due_date, date):
        raise TypeError("first_due_date must be a date object.")

    if (
        not isinstance(number_of_installments, int)
        or isinstance(number_of_installments, bool)
    ):
        raise TypeError("number_of_installments must be an integer.")

    if number_of_installments <= 0:
        raise ValueError("number_of_installments must be positive.")

    original_day = first_due_date.day

    due_dates: list[date] = []

    for month_offset in range(number_of_installments):
        # Calculate the target month from the original date.
        # converting the year into continous monthl based numbers
        # for example -> 2026 years can be represent in 2026 * 12 = 24312 and lets say month is feb -> 2
        # but we are maintaining zero based indexing for months, so we need to subtract by 1, for correct calculation in months.
        # if 2026, feb -> 2026 * 12 + 2 - 1 = 24313
        # to maintain zero based indexing for month number mapping we are subtract the month value by 1,
        # because python's date object represents month in number from 1 to 12
        total_months = (
            first_due_date.year * 12
            + first_due_date.month - 1
            + month_offset
        )

        year, zero_based_month = divmod(total_months, 12)
        # divmod(arg1, arg2) -> return two values -> quotient and reminder
        month = zero_based_month + 1

        # Find the last available day in the target month.
        last_day = monthrange(year, month)[1]
        # monthrange(year, month) -> return a tuple -> (return the first day of the weekday of the month[ex: mon = 0 to sun = 6],
        #total num of days for that month)

        # Preserve the original day wherever possible.
        due_day = min(original_day, last_day)

        due_dates.append(date(year, month, due_day))

    return tuple(due_dates)
