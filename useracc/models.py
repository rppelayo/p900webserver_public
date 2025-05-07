from django.core.urlresolvers import reverse
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import AbstractBaseUser, UserManager
from django.contrib.auth.models import Permission, PermissionsMixin
from django.db import models
from django.contrib.auth.models import Group
from django.utils import timezone
from datetime import timedelta
import uuid


class Role(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=20)
    description = models.CharField(max_length=40, blank=True)
    permissions = models.ManyToManyField(Permission, blank=True)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("edit_role", kwargs={"pk": self.pk})


class Users(AbstractBaseUser, PermissionsMixin):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    login_id = models.CharField(max_length=30, unique=True, blank=False)
    name = models.CharField(max_length=40, blank=True)
    pw_changedon = models.DateTimeField(null=True, blank=True)
    role = models.ForeignKey(Role, blank=True, null=True, on_delete=models.SET_NULL)
    date_format = models.CharField(max_length=30, blank=True)
    language = models.CharField(max_length=30, blank=True)
    idletime_logout = models.IntegerField(default=5)
    locked = models.BooleanField(default=False)
    login_retry = models.SmallIntegerField(default=0)
    login_retry_limit = models.SmallIntegerField(
        default=5, validators=[MinValueValidator(1), MaxValueValidator(20)]
    )
    created_on = models.DateTimeField(auto_now_add=True, null=True)
    is_active = models.BooleanField(default=True)
    password_expiry_days = models.IntegerField(default=90)
    password_warning_days = models.IntegerField(default=14)

    USERNAME_FIELD = "login_id"
    objects = UserManager()

    def __str__(self):
        return self.login_id

    def get_absolute_url(self):
        return reverse("edit_user", kwargs={"pk": self.pk})

    def is_password_expired(self):
        if not self.pw_changedon:
            return True
        expiry_date = self.pw_changedon + timedelta(days=self.password_expiry_days)
        return timezone.now() > expiry_date

    def days_until_password_expires(self):
        if not self.pw_changedon:
            return -1
        expiry_date = self.pw_changedon + timedelta(days=self.password_expiry_days)
        time_diff = (expiry_date - timezone.now()).total_seconds()
        remaining_days = time_diff / (24 * 3600)
        remaining_days = int(remaining_days + 0.999)
        return max(remaining_days, 0) if remaining_days > 0 else -1

    def is_password_warning_period(self):
        days_left = self.days_until_password_expires()
        return 0 <= days_left <= self.password_warning_days

    def set_password(self, raw_password, commit=True):
        super().set_password(raw_password)
        self.pw_changedon = timezone.now()
        if commit:
            self.save()


class PasswordHistory(models.Model):
    user = models.ForeignKey(
        Users, on_delete=models.CASCADE, related_name="password_history"
    )
    password = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"PasswordHistory for {self.user.login_id} at {self.created_at}"

    class Meta:
        ordering = ["-created_at"]
        unique_together = ["user", "password", "created_at"]
        indexes = [models.Index(fields=["user", "created_at"])]


class LoginUsers(models.Model):
    ip_address = models.GenericIPAddressField("IP Address")
    login_id = models.CharField("Login ID", max_length=30)
    session = models.CharField("Session Key", max_length=40)

    def __str__(self):
        return self.ip_address


class GroupProfile(models.Model):
    group = models.OneToOneField("auth.Group", unique=True)
    description = models.CharField(max_length=100)
