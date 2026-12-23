from django.db import models


class Order(models.Model):
    """The model the caller saves. Saving it fires post_save."""

    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class AuditLog(models.Model):
    """Rows written by the signal receiver (used for Question 3)."""

    message = models.CharField(max_length=255)

    def __str__(self):
        return self.message
