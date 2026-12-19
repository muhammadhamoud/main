from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from django.urls import path, reverse
from django.utils.html import format_html

from apps.web.admin import LanguageFieldsetsAdmin

from apps.leads.admin import resend

from .models import Application, JobOpening


@admin.register(JobOpening)
class JobOpeningAdmin(LanguageFieldsetsAdmin):
    """A role shows on /careers/ while it is open and its closing date (if any) has not passed."""
    list_display = ['title', 'department', 'office', 'employment_type', 'workplace', 'is_open', 'closes_on', 'order', 'applications_count']
    list_editable = ['is_open', 'order']
    list_filter = ['is_open', 'employment_type', 'workplace', 'office']
    search_fields = ['title', 'department', 'summary', 'description']
    prepopulated_fields = {'slug': ['title']}
    view_on_site = True
    fieldsets = [
        (None, {'fields': ['title', 'slug', 'department', 'summary', 'description']}),
        ('Where and how', {'fields': ['office', 'employment_type', 'workplace']}),
        ('Publishing', {'fields': ['is_open', 'closes_on', 'order']}),
        ('Arabic (empty = English)', {'classes': ['collapse'], 'fields': ['title_ar', 'department_ar', 'summary_ar', 'description_ar']}),
        ('French (empty = English)', {'classes': ['collapse'], 'fields': ['title_fr', 'department_fr', 'summary_fr', 'description_fr']}),
    ]

    @admin.display(description='Applications')
    def applications_count(self, obj):
        return obj.applications.count()


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['created_at', 'name', 'job_title', 'status', 'email', 'location', 'language', 'emailed']
    actions = ['send_mail_again']
    list_filter = ['status', 'job', 'language', 'created_at']
    list_editable = ['status']
    search_fields = ['name', 'email', 'job_title', 'message', 'notes']
    # no date_hierarchy: on MySQL without time zone tables (cPanel) it needs CONVERT_TZ and the list fails with a 500
    readonly_fields = ['job', 'job_title', 'name', 'email', 'phone', 'location', 'linkedin_url', 'message', 'resume_link',
                       'consent', 'language', 'ip_address', 'user_agent', 'created_at', 'updated_at', 'notified_at', 'notify_error']
    fieldsets = [
        ('Follow-up', {'fields': ['status', 'notes']}),
        ('Application', {'fields': ['job', 'job_title', 'name', 'email', 'phone', 'location', 'linkedin_url', 'message',
                                    'resume_link', 'consent']}),
        ('Notification e-mail', {'fields': ['notified_at', 'notify_error']}),
        ('Where it came from', {'classes': ['collapse'], 'fields': ['language', 'ip_address', 'user_agent', 'created_at', 'updated_at']}),
    ]

    def has_add_permission(self, request):
        return False

    @admin.display(description='E-mailed', boolean=True, ordering='notified_at')
    def emailed(self, obj):
        return obj.notified_at is not None

    @admin.action(description='Send the notification e-mail again')
    def send_mail_again(self, request, queryset):
        resend(self, request, queryset)

    @admin.display(description='Résumé')
    def resume_link(self, obj):
        if not obj.pk or not obj.resume:
            return '—'
        url = reverse('admin:careers_application_resume', args=[obj.pk])
        return format_html('<a href="{}">Download {}</a>', url, obj.resume_name or 'résumé')

    def get_urls(self):
        return [path('<int:pk>/resume/', self.admin_site.admin_view(self.download_resume),
                     name='careers_application_resume')] + super().get_urls()

    def download_resume(self, request, pk):
        app = get_object_or_404(Application, pk=pk)
        if not self.has_view_permission(request, app):
            raise PermissionDenied
        if not app.resume or not app.resume.storage.exists(app.resume.name):
            raise Http404('The résumé file is missing.')
        return FileResponse(app.resume.open('rb'), as_attachment=True, filename=app.resume_name or app.resume.name.rsplit('/', 1)[-1])
