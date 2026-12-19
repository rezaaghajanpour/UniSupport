from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.functions import Lower

class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = 'STUDENT', 'Student'
        EMPLOYEE = 'EMPLOYEE', 'Employee'
        TEACHER = 'TEACHER', 'Teacher'
        ADMIN = 'ADMIN', 'Admin'
    role = models.CharField(max_length=8, choices=Role.choices, default=Role.STUDENT)
    verified = models.BooleanField(default=False)
    class Meta:
        constraints = [models.UniqueConstraint(Lower('username'), name='accounts_username_ci_unique'), models.CheckConstraint(condition=models.Q(role__in=['STUDENT','EMPLOYEE','TEACHER','ADMIN']), name='accounts_role_valid')]

class Person(models.Model):
    # No automatic cross-account identity matching.
    created_at = models.DateTimeField(auto_now_add=True)

class Major(models.Model):
    code = models.CharField(max_length=40, unique=True)
    name = models.CharField(max_length=150)
    is_active = models.BooleanField(default=True)

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.PROTECT, related_name='profile')
    person = models.ForeignKey(Person, on_delete=models.PROTECT)
    phone = models.CharField(max_length=32, blank=True)
    major = models.ForeignKey(Major, null=True, blank=True, on_delete=models.PROTECT)
    student_number = models.CharField(max_length=64, null=True, blank=True, unique=True)
    personnel_code = models.CharField(max_length=64, null=True, blank=True)
    role = models.CharField(max_length=8, choices=User.Role.choices)
    teacher_status = models.CharField(max_length=10, default='PENDING')
    terms_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['role','personnel_code'], name='profile_role_personnel_unique')]

class AccountSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    key = models.CharField(max_length=40, unique=True)
    issued = models.DateTimeField()
    last_activity = models.DateTimeField()
    revoked = models.BooleanField(default=False)

class Recovery(models.Model):
    user = models.ForeignKey(User, on_delete=models.PROTECT)
    status = models.CharField(max_length=10, default='PENDING')
    digest = models.CharField(max_length=64, blank=True, db_index=True)
    expires = models.DateTimeField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Attempt(models.Model):
    key = models.CharField(max_length=64, unique=True)
    start = models.DateTimeField()
    count = models.PositiveIntegerField(default=0)

class AccountEvent(models.Model):
    actor = models.ForeignKey(User, null=True, on_delete=models.PROTECT, related_name='+')
    target = models.ForeignKey(User, on_delete=models.PROTECT, related_name='+')
    action = models.CharField(max_length=40)
    reason = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
