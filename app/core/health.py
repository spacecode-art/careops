import logging

from django.db import connection
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

logger = logging.getLogger(__name__)


@require_safe
@never_cache
def live(request):
    """Liveness: the process is up and can answer. Touches nothing else."""
    return JsonResponse({"status": "ok"})


@require_safe
@never_cache
def ready(request):
    """Readiness: the app can do real work, which means the database answers."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        # Details go to the log, not the response, so a public probe leaks nothing.
        logger.exception("Readiness check failed: database unreachable")
        return JsonResponse(
            {"status": "unavailable", "checks": {"database": "fail"}}, status=503
        )
    return JsonResponse({"status": "ok", "checks": {"database": "ok"}})