import posixpath

from django.conf import settings
from django.db import models
from django.db.models.signals import post_delete
from django.dispatch import receiver


def mortgage_document_upload_to(instance, filename):
    return posixpath.join(
        'mortgage-documents',
        str(instance.owner_id),
        instance.slot,
        filename,
    )


class MortgageDocument(models.Model):
    class Slot(models.TextChoices):
        PHOTO_ID = 'photo-id', 'Photo ID'
        PROOF_OF_ADDRESS = 'proof-of-address', 'Proof of Address'
        PAYSLIPS = 'payslips', "Last 3 Months' Payslips"
        YEAR_END = 'year-end', 'P60 / Year-End Account'

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='mortgage_documents',
    )
    slot = models.CharField(max_length=32, choices=Slot.choices)
    file = models.FileField(upload_to=mortgage_document_upload_to)
    original_name = models.CharField(max_length=255)
    file_size = models.PositiveIntegerField()
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('slot', '-uploaded_at')

    def __str__(self):
        return f'{self.get_slot_display()} — {self.original_name}'


@receiver(post_delete, sender=MortgageDocument)
def delete_mortgage_document_file(sender, instance, **kwargs):
    if instance.file:
        instance.file.delete(save=False)
