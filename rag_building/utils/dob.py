import re
from datetime import date
def extract_dob(text: str):
    """
    Robust DOB extractor for Wikipedia-style text.
    Handles:
    - born May 7, 1998
    - (born May 7, 1998)
    - born on May 7, 1998
    - born May 7 1998
    - born May 7, 1998[a]
    """
    import re

    pattern = (
        r"born(?:\s+on)?\s*"
        r"(January|February|March|April|May|June|July|August|September|October|November|December)"
        r"\s+(\d{1,2})"
        r"(?:,)?\s+(\d{4})"
    )

    match = re.search(pattern, text, re.IGNORECASE)
    if not match:
        return None

    month_str, day, year = match.groups()

    month_map = {
        "january": 1, "february": 2, "march": 3, "april": 4,
        "may": 5, "june": 6, "july": 7, "august": 8,
        "september": 9, "october": 10, "november": 11, "december": 12
    }

    return int(year), month_map[month_str.lower()], int(day)


def calculate_age(year: int, month: int, day: int) -> int:
    today = date.today()
    age = today.year - year
    if (today.month, today.day) < (month, day):
        age -= 1
    return age
