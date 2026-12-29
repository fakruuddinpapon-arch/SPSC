"""Age and age-group helpers for Member Management.

Safeguarding is always based on exact date of birth: every member under 18 is a
minor. Age groups are lightweight club bands (not official competition
categories, which future sports modules will derive as needed).
"""
from django.utils import timezone

MINOR_AGE = 18

AGE_GROUP_CHOICES = (
    ("child", "Child"),
    ("teen", "Teen"),
    ("youth", "Youth"),
    ("adult", "Adult"),
)

AGE_GROUP_BOUNDS = {
    "child": (0, 12),
    "teen": (13, 17),
    "youth": (18, 24),
    "adult": (25, None),
}


def calculate_age(date_of_birth, today=None):
    """Whole years of age on ``today`` (Asia/Dhaka by default)."""
    if not date_of_birth:
        return None
    today = today or timezone.localdate()
    years = today.year - date_of_birth.year
    if (today.month, today.day) < (date_of_birth.month, date_of_birth.day):
        years -= 1
    return years


def is_minor_dob(date_of_birth, today=None):
    age = calculate_age(date_of_birth, today)
    return age is not None and age < MINOR_AGE


def age_group_key(date_of_birth, today=None):
    age = calculate_age(date_of_birth, today)
    if age is None:
        return ""
    if age < 13:
        return "child"
    if age < 18:
        return "teen"
    if age < 25:
        return "youth"
    return "adult"


def birthdate_cutoff(years, today=None):
    """Latest date of birth for someone who is at least ``years`` old today."""
    today = today or timezone.localdate()
    try:
        return today.replace(year=today.year - years)
    except ValueError:
        # 29 February in a non-leap target year.
        return today.replace(year=today.year - years, day=28)


def age_group_filter(age_group, today=None):
    """Return a ``(field, value)`` lookup for filtering querysets by age group.

    Returns ``None`` when the age group is unknown or empty.
    """
    today = today or timezone.localdate()
    cut13 = birthdate_cutoff(13, today)
    cut18 = birthdate_cutoff(18, today)
    cut25 = birthdate_cutoff(25, today)
    lookups = {
        "child": ({"date_of_birth__gt": cut13}),
        "teen": ({"date_of_birth__gt": cut18, "date_of_birth__lte": cut13}),
        "youth": ({"date_of_birth__gt": cut25, "date_of_birth__lte": cut18}),
        "adult": ({"date_of_birth__lte": cut25}),
    }
    return lookups.get(age_group)
