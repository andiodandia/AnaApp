from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    capital = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    ascent = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    access = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    app_version = models.CharField(max_length=10, default='v1.0')

    def __str__(self):
        return f"Profile of {self.user.username}"
