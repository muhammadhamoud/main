from django import forms
from django.conf import settings
from django.contrib import admin, messages
from django.shortcuts import redirect, render
from django.urls import path, reverse
from django.utils import timezone
from django.utils.html import format_html

from .content import import_post
from .models import Author, Category, Post


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    def clean(self, data, initial=None):
        if isinstance(data, (list, tuple)):
            return [super(MultipleFileField, self).clean(d, initial) for d in data]
        return super().clean(data, initial)


class MarkdownUploadForm(forms.Form):
    files = MultipleFileField(widget=MultipleFileInput(attrs={'accept': '.md,.markdown,.txt'}),
                            help_text='One or more .md files with front matter (title, slug, description, language, status, ...).')
    language = forms.ChoiceField(choices=[('', 'From the file (default English)'), *[(c, str(n)) for c, n in settings.LANGUAGES]],
                                 required=False)
    force = forms.BooleanField(required=False, help_text='Overwrite even when the file has not changed.')


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['title', 'language', 'status_badge', 'published_at', 'category', 'featured', 'reading_time', 'open']
    list_filter = ['status', 'language', 'category', 'featured', 'published_at']
    search_fields = ['title', 'description', 'body', 'tags']
    prepopulated_fields = {'slug': ['title']}
    # no date_hierarchy: on MySQL without time zone tables (cPanel) it needs CONVERT_TZ and the list fails with a 500
    actions = ['publish', 'unpublish']
    readonly_fields = ['source_path', 'updated_at']
    change_list_template = 'admin/blog/post/change_list.html'
    fieldsets = [
        (None, {'fields': ['title', 'seo_title', 'slug', 'language', 'description', 'body']}),
        ('Publishing', {'fields': ['status', 'published_at', 'featured', 'category', 'author', 'tags']}),
        ('Cover and translations', {'fields': ['cover', 'cover_alt', 'translation_key']}),
        ('Search engines', {'fields': ['noindex'], 'classes': ['collapse']}),
        ('Source', {'fields': ['source_path', 'updated_at'], 'classes': ['collapse']}),
    ]

    @admin.display(description='Status', ordering='status')
    def status_badge(self, obj):
        if obj.status == Post.DRAFT:
            return 'Draft'
        return 'Scheduled' if obj.published_at > timezone.now() else 'Published'

    @admin.display(description='')
    def open(self, obj):
        label = 'View' if obj.is_live else 'Preview'
        return format_html('<a href="{}" target="_blank" rel="noopener">{}</a>', obj.get_absolute_url(), label)

    @admin.action(description='Publish selected posts')
    def publish(self, request, queryset):
        n = queryset.update(status=Post.PUBLISHED)
        self.message_user(request, f'{n} post(s) published.')

    @admin.action(description='Move selected posts back to draft')
    def unpublish(self, request, queryset):
        n = queryset.update(status=Post.DRAFT)
        self.message_user(request, f'{n} post(s) moved to draft.')

    def get_urls(self):
        return [path('import-markdown/', self.admin_site.admin_view(self.import_markdown), name='blog_post_import')] + super().get_urls()

    def import_markdown(self, request):
        form = MarkdownUploadForm(request.POST or None, request.FILES or None)
        if request.method == 'POST' and form.is_valid():
            for f in request.FILES.getlist('files'):
                try:
                    raw = f.read().decode('utf-8')
                    post, result = import_post(raw, language=form.cleaned_data['language'] or None,
                                               source_path=f'upload:{f.name}', force=form.cleaned_data['force'])
                    messages.success(request, f'{f.name}: {result} ({post.title}, {post.get_status_display().lower()}).')
                except (ValueError, UnicodeDecodeError) as exc:
                    messages.error(request, f'{f.name}: {exc}')
            return redirect(reverse('admin:blog_post_changelist'))
        return render(request, 'admin/blog/post/import.html', {
            **self.admin_site.each_context(request), 'form': form, 'title': 'Import Markdown posts', 'opts': self.model._meta,
        })


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'name_ar', 'name_fr', 'slug', 'order']
    list_editable = ['order']
    prepopulated_fields = {'slug': ['name']}


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ['name', 'role']
    prepopulated_fields = {'slug': ['name']}
