"""Work that must not hold up the visitor's page, such as the notification e-mail after a form is saved.

The lead or application is saved in the request first, so nothing is lost if the e-mail fails or the process
restarts. Only the e-mail runs in a thread. The job receives plain values (subject, body, addresses) and does not
touch the database. The thread is not a daemon, so Passenger lets it finish before it stops the process.
With LEADS_MAIL_IN_BACKGROUND off (the default under `manage.py test`) the job runs in the request instead."""
import logging
import threading

from django.conf import settings
from django.db import close_old_connections

log = logging.getLogger(__name__)


def run(name, fn, *args, **kwargs):
    """Run fn(*args, **kwargs) in a thread (or inline when background work is off). Errors are logged, never raised.
    Returns the thread, or None when the job ran inline."""
    def job():
        try:
            fn(*args, **kwargs)
        except Exception:
            log.exception('Background job %s failed', name)
        finally:
            close_old_connections()   # in case the job used the database: never leave a connection open in a thread

    if not settings.LEADS_MAIL_IN_BACKGROUND:
        try:
            fn(*args, **kwargs)
        except Exception:
            log.exception('Job %s failed', name)
        return None
    thread = threading.Thread(target=job, name=f'roinsight-{name}', daemon=False)
    try:
        thread.start()
    except RuntimeError:   # shared hosting can refuse a new thread (process limit): do the job now instead
        log.warning('Could not start a thread for %s; running it in the request', name)
        job()
        return None
    return thread
