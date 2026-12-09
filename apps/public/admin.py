from django.contrib import admin

from apps.public.models import GuideLead


@admin.register(GuideLead)
class GuideLeadAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'email', 'guide', 'created_at')
    list_filter = ('guide', 'created_at')
    search_fields = ('first_name', 'email')
    readonly_fields = ('created_at',)
