from django.contrib import admin
from django.shortcuts import redirect
from django.urls import reverse

from .models import CustomerLogo, Faq, Page, SeoOverride, SiteSettings, Testimonial


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = [
        ('Company', {'fields': ['company_name', 'legal_name', 'contact_email', 'sales_email', 'phone', 'address']}),
        ('Social', {'fields': ['linkedin_url', 'x_url', 'youtube_url']}),
        ('Announcement bar', {'fields': ['announcement_en', 'announcement_ar', 'announcement_fr', 'announcement_url']}),
        ('Search engines and analytics', {'fields': ['default_og_image', 'google_site_verification',
                                                     'bing_site_verification', 'plausible_domain']}),
    ]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        SiteSettings.load()
        return redirect(reverse('admin:web_sitesettings_change', args=[1]))


@admin.register(Faq)
class FaqAdmin(admin.ModelAdmin):
    list_display = ['question', 'page', 'language', 'order', 'is_active']
    list_editable = ['order', 'is_active']
    list_filter = ['page', 'language', 'is_active']
    search_fields = ['question', 'answer']


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ['title', 'slug', 'language', 'is_published', 'show_in_footer', 'updated_at']
    list_filter = ['language', 'is_published']
    search_fields = ['title', 'body']
    prepopulated_fields = {'slug': ['title']}
    view_on_site = True


@admin.register(SeoOverride)
class SeoOverrideAdmin(admin.ModelAdmin):
    list_display = ['path', 'language', 'title', 'noindex']
    list_filter = ['language', 'noindex']
    search_fields = ['path', 'title', 'description']


@admin.register(CustomerLogo)
class CustomerLogoAdmin(admin.ModelAdmin):
    list_display = ['name', 'order', 'is_active']
    list_editable = ['order', 'is_active']


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ['name', 'company', 'language', 'order', 'is_active']
    list_editable = ['order', 'is_active']
    list_filter = ['language', 'is_active']
