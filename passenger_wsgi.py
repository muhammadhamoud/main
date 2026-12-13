"""cPanel / Passenger entry point (Setup Python App: application startup file)."""
# import os
# import sys

# sys.path.insert(0, os.path.dirname(__file__))
# os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.prod')

# from config.wsgi import application  # noqa: E402,F401

import os
import sys
from pathlib import Path

SITE_DIR = Path(__file__).resolve().parent          # /home/hamoudsc/roinsight.com.com
APP_DIR = SITE_DIR / "roinsight.com"                       # the Django project

sys.path.insert(0, str(APP_DIR))
os.chdir(APP_DIR)                                   # relative paths (media, logs) resolve inside the project

# Settings from the .env next to this file (the panel's environment variables still win).
try:
    from dotenv import load_dotenv
    load_dotenv(SITE_DIR / ".env")
except ImportError:
    pass

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.prod")
os.environ.setdefault("STATIC_ROOT", str(SITE_DIR / "staticfiles"))   # the staticfiles folder next to this file

# numpy/OpenBLAS: one thread per process (shared hosting counts threads as processes)
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

from django.core.wsgi import get_wsgi_application  # noqa: E402

application = get_wsgi_application()