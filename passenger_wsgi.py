"""cPanel / Passenger entry point (Setup Python App: application startup file).

Server layout:
    ~/roinsight.com/passenger_wsgi.py   <- this file (a copy of it)
    ~/roinsight.com/main/               <- the Django project, with its .env
It also works when left inside the project folder (no main/ next to it).
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
APP_DIR = HERE / 'main' if (HERE / 'main' / 'manage.py').exists() else HERE

sys.path.insert(0, str(APP_DIR))
os.chdir(APP_DIR)  # relative paths (media, var/) resolve inside the project

# main/.env before Django starts. Variables set in the cPanel panel still win (override=False).
from dotenv import load_dotenv  # noqa: E402

load_dotenv(APP_DIR / '.env', override=False)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.prod')

# numpy/OpenBLAS: one thread per process (shared hosting counts threads as processes)
for _var in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ.setdefault(_var, '1')

from django.core.wsgi import get_wsgi_application  # noqa: E402

application = get_wsgi_application()
