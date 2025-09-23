from django.db import models
from django.contrib.auth import get_user_model

from app.models import Award

User = get_user_model()


class Challenge(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    point = models.IntegerField()
    award = models.ForeignKey(Award, on_delete=models.CASCADE, related_name="challenges")


class ChallengeItem(models.Model):
    challenge = models.ForeignKey(Challenge, on_delete=models.CASCADE, related_name="items")
    title = models.CharField(max_length=100)
    description = models.TextField()
    date_to_display = models.DateField(auto_now_add=True)


class ChallengeTransaction(models.Model):
    challenge_item = models.ForeignKey(ChallengeItem, on_delete=models.CASCADE, related_name="transactions")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="challenge_transactions")
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

