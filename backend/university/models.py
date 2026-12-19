from django.db import models
from accounts.models import User

class Section(models.Model):
    code = models.CharField(max_length=40, unique=True)
    name = models.CharField(max_length=150)
    is_active = models.BooleanField(default=True)
    position = models.PositiveIntegerField(default=0)

class Subsection(models.Model):
    section = models.ForeignKey(Section, on_delete=models.PROTECT)
    code = models.CharField(max_length=40, unique=True)
    name = models.CharField(max_length=150)
    is_active = models.BooleanField(default=True)
    position = models.PositiveIntegerField(default=0)

class Responsibility(models.Model):
    employee = models.ForeignKey(User, on_delete=models.PROTECT)
    section = models.ForeignKey(Section, on_delete=models.PROTECT)
    key = models.CharField(max_length=128)
    fingerprint = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['employee','key'], name='responsibility_idempotency')]

class Item(models.Model):
    request = models.ForeignKey(Responsibility, on_delete=models.PROTECT, related_name='items')
    subsection = models.ForeignKey(Subsection, on_delete=models.PROTECT)
    employee = models.ForeignKey(User, on_delete=models.PROTECT)
    status = models.CharField(max_length=10, default='PENDING')
    reason = models.CharField(max_length=2000, blank=True)
    reviewer = models.ForeignKey(User, null=True, on_delete=models.PROTECT, related_name='+')
    reviewed_at = models.DateTimeField(null=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['request','subsection'], name='responsibility_item_unique'), models.UniqueConstraint(fields=['employee','subsection'], condition=models.Q(status='PENDING'), name='responsibility_pending_unique'), models.CheckConstraint(condition=models.Q(status__in=['PENDING','APPROVED','REJECTED']), name='responsibility_status_valid')]

class Assignment(models.Model):
    subsection = models.ForeignKey(Subsection, on_delete=models.PROTECT)
    employee = models.ForeignKey(User, on_delete=models.PROTECT)
    actor = models.ForeignKey(User, on_delete=models.PROTECT, related_name='+')
    reason = models.CharField(max_length=2000)
    handover = models.TextField(blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['subsection'], condition=models.Q(ended_at__isnull=True), name='one_active_subsection_assignment')]

class ReplacementReceipt(models.Model):
    actor = models.ForeignKey(User,on_delete=models.PROTECT)
    key = models.CharField(max_length=128)
    fingerprint = models.CharField(max_length=64)
    assignment = models.ForeignKey(Assignment,on_delete=models.PROTECT)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['actor','key'],name='replacement_idempotency')]
