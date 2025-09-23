from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()

class Award(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()


class AwardTransaction(models.Model):
    award = models.ForeignKey(Award, on_delete=models.CASCADE, related_name="transaction")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="award_transactions")
    created_at = models.DateTimeField(auto_now_add=True)
