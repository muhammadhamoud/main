import csv

from django.contrib import admin
from django.http import HttpResponse
from django.utils import timezone

from .models import Lead

EXPORT_FIELDS = ['created_at', 'kind', 'status', 'name', 'email', 'company', 'job_title', 'phone', 'country',
                 'property_count', 'room_count', 'pms', 'message', 'language', 'source_page', 'utm_source', 'utm_medium',
                 'utm_campaign', 'notes']


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ['created_at', 'kind', 'status', 'name', 'company', 'email', 'property_count', 'room_count', 'country', 'language']
    list_filter = ['status', 'kind', 'property_count', 'language', 'created_at']
    list_editable = ['status']
    search_fields = ['name', 'email', 'company', 'message', 'notes']
    # no date_hierarchy: on MySQL without time zone tables (cPanel) it needs CONVERT_TZ and the list fails with a 500
    actions = ['export_csv', 'mark_contacted', 'mark_spam']
    readonly_fields = ['kind', 'name', 'email', 'company', 'job_title', 'phone', 'country', 'property_count', 'room_count',
                       'pms', 'message', 'consent', 'language', 'source_page', 'referrer', 'utm_source',
                       'utm_medium', 'utm_campaign', 'ip_address', 'user_agent', 'created_at', 'updated_at']
    fieldsets = [
        ('Follow-up', {'fields': ['status', 'notes']}),
        ('Request', {'fields': ['kind', 'name', 'email', 'company', 'job_title', 'phone', 'country',
                                'property_count', 'room_count', 'pms', 'message', 'consent']}),
        ('Where it came from', {'fields': ['language', 'source_page', 'referrer', 'utm_source', 'utm_medium',
                                           'utm_campaign', 'ip_address', 'user_agent', 'created_at', 'updated_at'],
                                'classes': ['collapse']}),
    ]

    def has_add_permission(self, request):
        return False

    @admin.action(description='Export selected leads to CSV (Excel)')
    def export_csv(self, request, queryset):
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename="roinsight-leads-{timezone.now():%Y%m%d}.csv"'
        response.write('\ufeff')  # Excel opens UTF-8 (Arabic names) correctly with a BOM
        writer = csv.writer(response)
        writer.writerow(EXPORT_FIELDS)
        for lead in queryset:
            writer.writerow([getattr(lead, f) for f in EXPORT_FIELDS])
        return response

    @admin.action(description='Mark as contacted')
    def mark_contacted(self, request, queryset):
        queryset.update(status='contacted')

    @admin.action(description='Mark as spam')
    def mark_spam(self, request, queryset):
        queryset.update(status='spam')
