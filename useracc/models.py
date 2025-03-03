from django.core.urlresolvers import reverse
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import AbstractBaseUser, UserManager
from django.contrib.auth.models import Permission, PermissionsMixin
from django.db import models
from django.contrib.auth.models import Group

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
    login_id = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=40, blank=True)
    pw_changedon = models.DateTimeField(auto_now=True, null=True)
    role = models.ForeignKey(Role, blank=True, null=True)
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

    USERNAME_FIELD = "login_id"
    objects = UserManager()

    def __str__(self):
        return self.login_id

    def get_absolute_url(self):
        return reverse("edit_user", kwargs={"pk": self.pk})


class PasswordHistory(models.Model):
    user = models.ForeignKey(
        Users, on_delete=models.CASCADE, related_name="password_history"
    )
    password = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class LoginUsers(models.Model):
    ip_address = models.GenericIPAddressField("IP Address")
    login_id = models.CharField("Login ID", max_length=30)
    session = models.CharField("Session Key", max_length=40)

    def __str__(self):
        return self.ip_address


class GroupProfile(models.Model):
    group = models.OneToOneField("auth.Group", unique=True)
    description = models.CharField(max_length=100)
