from django.contrib import admin

from apps.portal.models import MortgageDocument


@admin.register(MortgageDocument)
class MortgageDocumentAdmin(admin.ModelAdmin):
    list_display = (
        'original_name',
        'owner',
        'slot',
        'file_size',
        'uploaded_at',
    )
    list_filter = ('slot', 'uploaded_at')
    search_fields = ('original_name', 'owner__email', 'owner__username')
    readonly_fields = ('original_name', 'file_size', 'uploaded_at')
