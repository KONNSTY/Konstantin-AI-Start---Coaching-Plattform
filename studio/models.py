import uuid

from django.db import models


class LessonRequest(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    course = models.CharField(max_length=24)
    hours = models.CharField(max_length=12)
    audience = models.CharField(max_length=12)
    language = models.CharField(max_length=2)
    message = models.TextField(blank=True, max_length=1500)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Lesson request #{self.pk}"


class ContractNotice(models.Model):
    reference = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    kind = models.CharField(max_length=12)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    contract = models.CharField(max_length=120)
    termination_type = models.CharField(max_length=16, blank=True)
    reason = models.TextField(max_length=1000, blank=True)
    requested_end = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    confirmation_sent_at = models.DateTimeField(null=True, editable=False)
    language = models.CharField(max_length=2)

    def __str__(self):
        return str(self.reference)
