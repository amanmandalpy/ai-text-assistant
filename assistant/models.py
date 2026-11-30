from django.db import models


class ChatHistory(models.Model):

    user_message = models.TextField()

    ai_response = models.TextField()

    action = models.CharField(max_length=20)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user_message[:50]
