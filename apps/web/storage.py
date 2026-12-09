"""Development static storage: adds ?v=<modified time> to every static URL, so a rebuilt site.css or edited
site.js reaches the browser on a normal refresh. Production uses hashed file names instead (base.py)."""
import os

from django.contrib.staticfiles import finders
from django.contrib.staticfiles.storage import StaticFilesStorage


class DevStaticStorage(StaticFilesStorage):
    def url(self, name):
        url = super().url(name)
        path = finders.find(name)
        if path and os.path.isfile(path):
            url += f'?v={int(os.path.getmtime(path))}'
        return url
