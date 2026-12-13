"""Converts a MySQL/MariaDB database and all its tables to utf8mb4, so Arabic text can be stored.

A database created as latin1 (cPanel's default on some hosts) can't hold Arabic: inserts turn it into "????" and
comparisons with Arabic text fail with error 1267 "Illegal mix of collations". Run once on such a server:

    python manage.py mysql_utf8mb4            # shows what it would change
    python manage.py mysql_utf8mb4 --apply    # converts, then re-run migrate, seed_site --fix-arabic and import_content
"""
from django.core.management.base import BaseCommand, CommandError
from django.db import connection

CHARSET, COLLATION = 'utf8mb4', 'utf8mb4_unicode_ci'


class Command(BaseCommand):
    help = 'Convert the MySQL database and every table to utf8mb4 (needed for Arabic).'

    def add_arguments(self, parser):
        parser.add_argument('--apply', action='store_true', help='Run the conversion. Without it, only report.')

    def handle(self, *args, apply=False, **options):
        if connection.vendor != 'mysql':
            raise CommandError(f'This database is {connection.vendor}, not MySQL/MariaDB: nothing to do.')
        qn = connection.ops.quote_name
        with connection.cursor() as cur:
            cur.execute('SELECT DATABASE(), @@character_set_database, @@collation_database')
            name, db_charset, db_collation = cur.fetchone()
            cur.execute(
                'SELECT TABLE_NAME, TABLE_COLLATION FROM information_schema.TABLES '
                "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_TYPE = 'BASE TABLE' ORDER BY TABLE_NAME")
            tables = cur.fetchall()
            cur.execute(
                'SELECT DISTINCT TABLE_NAME FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() '
                "AND CHARACTER_SET_NAME IS NOT NULL AND CHARACTER_SET_NAME <> %s", [CHARSET])
            bad_columns = {row[0] for row in cur.fetchall()}

        todo = [t for t, coll in tables if not (coll or '').startswith(CHARSET) or t in bad_columns]
        self.stdout.write(f'Database {name}: {db_charset} / {db_collation}')
        self.stdout.write(f'Tables: {len(tables)}, to convert: {len(todo)}')
        for t in todo:
            self.stdout.write(f'  {t}')
        if db_charset == CHARSET and not todo:
            self.stdout.write(self.style.SUCCESS('Already utf8mb4. Nothing to do.'))
            return
        if not apply:
            self.stdout.write('Nothing changed. Back up the database, then run again with --apply.')
            return

        with connection.cursor() as cur:
            cur.execute(f'ALTER DATABASE {qn(name)} CHARACTER SET {CHARSET} COLLATE {COLLATION}')
            cur.execute('SET FOREIGN_KEY_CHECKS = 0')
            try:
                for t in todo:
                    cur.execute(f'ALTER TABLE {qn(t)} CONVERT TO CHARACTER SET {CHARSET} COLLATE {COLLATION}')
                    self.stdout.write(f'  converted {t}')
            finally:
                cur.execute('SET FOREIGN_KEY_CHECKS = 1')
        self.stdout.write(self.style.SUCCESS(
            f'Done: database and {len(todo)} tables are utf8mb4. Next: python manage.py migrate, '
            'python manage.py seed_site --fix-arabic, python manage.py import_content'))
