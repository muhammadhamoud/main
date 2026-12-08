"""Windows / IIS: run the site with waitress behind IIS (reverse proxy). `python serve.py` (PORT, default 8010)."""
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.prod')

from waitress import serve  # noqa: E402

from config.wsgi import application  # noqa: E402

if __name__ == '__main__':
    serve(application, host=os.environ.get('HOST', '127.0.0.1'), port=int(os.environ.get('PORT', '8010')), threads=8)
