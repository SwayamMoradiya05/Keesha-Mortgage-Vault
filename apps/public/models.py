from django.db import models


class GuideLead(models.Model):
    class Guide(models.TextChoices):
        FIRST_TIME_BUYER = 'first-time-buyer', 'The Ultimate First-Time Buyer Roadmap'
        REMORTGAGER = 'remortgager', "The Smart Remortgager's Guide"

    first_name = models.CharField(max_length=100)
    email = models.EmailField()
    guide = models.CharField(max_length=32, choices=Guide.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.first_name} — {self.get_guide_display()}'
