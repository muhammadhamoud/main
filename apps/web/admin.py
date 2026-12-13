from django.conf import settings
from django.contrib import admin
from django.shortcuts import redirect
from django.urls import reverse

from .models import CustomerLogo, Faq, Office, Page, Partner, Plan, SeoOverride, SiteSettings, TeamMember, Testimonial



class LanguageFieldsetsAdmin(admin.ModelAdmin):
    """Hides the "French (…)" fieldsets while French is switched off. The French values stay in the database."""

    def get_fieldsets(self, request, obj=None):
        active = {code for code, _n in settings.LANGUAGES}
        return [fs for fs in super().get_fieldsets(request, obj)
                if not str(fs[0] or '').startswith('French') or 'fr' in active]


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = [
        ('Company (shown in the footer)', {'fields': ['company_name', 'legal_name', 'registration', 'contact_email',
                                                      'sales_email', 'careers_email', 'phone', 'address']}),
        ('Social links (empty = hidden)', {'fields': ['linkedin_url', 'x_url', 'instagram_url', 'facebook_url', 'youtube_url']}),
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


@admin.register(Plan)
class PlanAdmin(LanguageFieldsetsAdmin):
    list_display = ['name', 'slug', 'pricing', 'price', 'currency', 'period', 'highlighted', 'order', 'is_active']
    list_filter = ['pricing', 'is_active']
    list_editable = ['order', 'is_active', 'highlighted']
    prepopulated_fields = {'slug': ['name']}
    fieldsets = [
        (None, {'fields': ['name', 'slug', 'tagline', 'order', 'is_active', 'highlighted']}),
        ('Price', {'fields': ['pricing', ('price', 'currency', 'period'), 'price_from', 'price_unit', 'price_note'],
                   'description': 'Fixed price: set the price, or leave it empty and no price is shown yet. '
                                  'Custom quote (Enterprise): no price, the card shows the price note ("Talk to us"). '
                                  'Unit examples: "per property", "per room".'}),
        ('Features', {'fields': ['features']}),
        ('Button', {'fields': ['cta_label', 'cta_url']}),
        ('Arabic (empty = English)', {'classes': ['collapse'], 'fields': ['name_ar', 'tagline_ar', 'price_unit_ar',
                                                                          'price_note_ar', 'features_ar', 'cta_label_ar']}),
        ('French (empty = English)', {'classes': ['collapse'], 'fields': ['name_fr', 'tagline_fr', 'price_unit_fr',
                                                                          'price_note_fr', 'features_fr', 'cta_label_fr']}),
    ]


@admin.register(TeamMember)
class TeamMemberAdmin(LanguageFieldsetsAdmin):
    """The team section on /about/ appears once one member is active and disappears when none are."""
    list_display = ['name', 'role', 'email', 'linkedin_url', 'order', 'is_active']
    list_editable = ['order', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'role', 'email']
    fieldsets = [
        (None, {'fields': ['name', 'role', 'bio', 'photo', 'order', 'is_active']}),
        ('Contact (empty = hidden)', {'fields': ['linkedin_url', 'email']}),
        ('Arabic (empty = English)', {'classes': ['collapse'], 'fields': ['role_ar', 'bio_ar']}),
        ('French (empty = English)', {'classes': ['collapse'], 'fields': ['role_fr', 'bio_fr']}),
    ]


@admin.register(Office)
class OfficeAdmin(LanguageFieldsetsAdmin):
    """Offices show on /about/ and /contact/ once one is active."""
    list_display = ['city', 'country', 'is_headquarters', 'phone', 'email', 'order', 'is_active']
    list_editable = ['order', 'is_active']
    list_filter = ['is_active', 'country']
    fieldsets = [
        (None, {'fields': ['city', 'country', 'address', 'is_headquarters', 'order', 'is_active']}),
        ('Contact (empty = hidden)', {'fields': ['phone', 'email', 'map_url']}),
        ('Arabic (empty = English)', {'classes': ['collapse'], 'fields': ['city_ar', 'country_ar', 'address_ar']}),
        ('French (empty = English)', {'classes': ['collapse'], 'fields': ['city_fr', 'country_fr', 'address_fr']}),
    ]


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    """The partners section on /about/ shows each group (systems, booking engines, solutions, hotels) that has an
    active partner, and stays hidden while none is active."""
    list_display = ['name', 'kind', 'url', 'order', 'is_active']
    list_editable = ['order', 'is_active']
    list_filter = ['kind', 'is_active']
    search_fields = ['name', 'url']
