from django.db import models


class Document(models.Model):
    """Knowledge base documents for RAG retrieval"""
    title = models.CharField(max_length=300)
    content = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)  # Tags, category, source, etc.
    embedding = models.JSONField(null=True, blank=True)  # Store vector embedding
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title
