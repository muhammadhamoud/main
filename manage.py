#!/usr/bin/env python
import os
import sys
from pathlib import Path

if __name__ == '__main__':
    # .env first, so DJANGO_SETTINGS_MODULE=config.settings.prod there makes commands on the server
    # (collectstatic, migrate) use the same settings as the website. Without it: dev settings.
    try:
        from dotenv import load_dotenv
        load_dotenv(Path(__file__).resolve().parent / '.env', override=False)
    except ImportError:
        pass
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.dev')
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)
