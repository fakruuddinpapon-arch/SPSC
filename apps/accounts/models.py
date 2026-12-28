from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import UserManager as DjangoUserManager
from django.db import models


class Role(models.TextChoices):
    SUPER_ADMIN = "super_admin", "Super Administrator"
    PRESIDENT = "president", "President"
    GENERAL_SECRETARY = "general_secretary", "General Secretary"
    TREASURER = "treasurer", "Treasurer"
    SPORTS_SECRETARY = "sports_secretary", "Sports Secretary"
    CULTURAL_SECRETARY = "cultural_secretary", "Cultural Secretary"
    COACH = "coach", "Coach"
    MEMBER = "member", "Member"
    PARENT_GUARDIAN = "parent_guardian", "Parent / Guardian"


class UserManager(DjangoUserManager):
    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault("role", Role.SUPER_ADMIN)
        return super().create_superuser(username, email, password, **extra_fields)


class User(AbstractUser):
    """Custom user model for SPSC ICMS with a single club role.

    Least-privilege section access is defined in ``apps.accounts.permissions``.
    """

    role = models.CharField(
        max_length=32,
        choices=Role.choices,
        default=Role.MEMBER,
        db_index=True,
    )
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    @property
    def display_name(self):
        full_name = self.get_full_name().strip()
        return full_name or self.username

    @property
    def initials(self):
        full_name = self.get_full_name().strip()
        if full_name:
            parts = full_name.split()
            letters = parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")
            return letters.upper()
        return self.username[:2].upper()

    @property
    def is_super_admin(self):
        return bool(self.is_superuser or self.role == Role.SUPER_ADMIN)
