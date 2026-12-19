from django.db import connection, DatabaseError
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_GET
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.cache import never_cache

@require_GET
@never_cache
def live(request):
    return JsonResponse({'status': 'ok'})

@require_GET
@never_cache
def ready(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
            cursor.fetchone()
    except DatabaseError:
        return JsonResponse({'status': 'unavailable'}, status=503)
    return JsonResponse({'status': 'ok'})

@require_GET
@never_cache
@ensure_csrf_cookie
def csrf(request):
    return HttpResponse(status=204)
