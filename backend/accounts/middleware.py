from django.contrib.auth import logout
from django.utils import timezone
from .models import AccountSession
from unisupport_security.primitives import session_valid

class SessionPolicy:
    def __init__(self, get_response): self.get_response = get_response
    def __call__(self, request):
        if request.user.is_authenticated:
            now = timezone.now()
            row = AccountSession.objects.filter(key=request.session.session_key,user=request.user).first()
            if not row or not session_valid(now,row.issued,row.last_activity,admin=request.user.role=='ADMIN',revoked=row.revoked):
                logout(request)
            elif request.method not in ('GET','HEAD','OPTIONS'):
                AccountSession.objects.filter(pk=row.pk,revoked=False).update(last_activity=now)
        return self.get_response(request)
