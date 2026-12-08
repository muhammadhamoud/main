from django.core.management.base import BaseCommand

from apps.blog.content import import_tree


class Command(BaseCommand):
    help = 'Import Markdown posts (content/blog/<lang>/*.md) and pages (content/pages/<lang>/*.md). Unchanged files are skipped.'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true', help='Re-import files that have not changed.')

    def handle(self, *args, force=False, **opts):
        counts = {}
        for path, result in import_tree(force=force):
            key = 'error' if result.startswith('error') else result
            counts[key] = counts.get(key, 0) + 1
            if result != 'unchanged':
                self.stdout.write(f'{result:10} {path}')
        self.stdout.write(self.style.SUCCESS(', '.join(f'{v} {k}' for k, v in sorted(counts.items())) or 'No files.'))
