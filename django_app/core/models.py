from django.db import models

class Task(models.Model):
    TASK_TYPES = [
        ("resize", "Resize"),
        ("filter", "Filter"),
        ("metadata", "Metadata"),
    ]

    task_id = models.AutoField(primary_key=True)
    task_type = models.CharField(max_length=20, choices=TASK_TYPES)
    payload = models.JSONField()
    status = models.CharField(max_length=20, default="pending")  # pending, sent, done
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.task_type} - {self.task_id}"

