from django.db import models
from django.contrib.auth.models import User

class AnalysisHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    total_usage = models.FloatField()
    estimated_cost = models.FloatField()
    carbon_impact = models.FloatField()

    def __str__(self):
        return f"{self.user.username} - {self.created_at}"
