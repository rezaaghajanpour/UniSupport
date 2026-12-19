import hashlib, json, re, uuid
from datetime import timedelta
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction, IntegrityError
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from .models import User, Person, Profile, Major, AccountSession, Recovery, Attempt, AccountEvent
from unisupport_security.primitives import new_reset_token, token_digest

def error(code='INVALID_INPUT', status=400):
    return JsonResponse({'code':code,'message':code,'correlation_id':str(uuid.uuid4())},status=status)

def csrf_failure(request, reason=''): return error('CSRF_FAILED',403)
def payload(request):
    if len(request.body)>16384: raise ValueError()
    data=json.loads(request.body)
    if not isinstance(data,dict): raise ValueError()
    return data

def text(d,k,maxlen=150,required=True):
    v=d.get(k,'')
    if not isinstance(v,str) or len(v)>maxlen or (required and not v.strip()): raise ValueError()
    return v

def user_data(u):
    return {'id':str(u.pk),'username':u.username,'role':u.role,'verified':u.verified,'account_status':'ACTIVE' if u.is_active else 'INACTIVE'}

def page(rows): return JsonResponse({'count':len(rows),'next':None,'previous':None,'results':rows})
def event(actor,target,action,reason=''): AccountEvent.objects.create(actor=actor,target=target,action=action,reason=reason)
def limited(request, scope, username=''):
    now=timezone.now()
    keys=[scope+':ip:'+request.META.get('REMOTE_ADDR','unknown')]
    if username: keys.append(scope+':user:'+username.lower())
    blocked=False
    with transaction.atomic():
        for raw in sorted(keys):
            key=hashlib.sha256(raw.encode()).hexdigest()
            row,_=Attempt.objects.select_for_update().get_or_create(key=key,defaults={'start':now})
            if now-row.start>=timedelta(minutes=15): row.start=now; row.count=0
            row.count+=1; row.save()
            blocked |= row.count>(30 if ':ip:' in raw else 5)
    return blocked

def endpoint(method, access='public'):
    def decorate(fn):
        @never_cache
        @csrf_protect
        def view(request,*args,**kwargs):
            if request.method!=method: return error('METHOD_NOT_ALLOWED',405)
            if access!='public' and not request.user.is_authenticated: return error('AUTH_REQUIRED',401)
            if access=='admin' and (request.user.role!='ADMIN' or not request.user.verified): return error('FORBIDDEN',403)
            try: return fn(request,*args,**kwargs)
            except (ValueError,TypeError,ValidationError,UnicodeError): return error()
            except (User.DoesNotExist,Profile.DoesNotExist,Major.DoesNotExist,Recovery.DoesNotExist): return error('NOT_FOUND',404)
            except IntegrityError: return error('CONFLICT',409)
        return view
    return decorate

@endpoint('POST')
def register(request,role):
    if role not in ('STUDENT','EMPLOYEE','TEACHER'): return error('NOT_FOUND',404)
    if limited(request,'register'): return error('RATE_LIMIT',429)
    d=payload(request); username=text(d,'username',32).lower(); password=text(d,'password',128)
    if not re.fullmatch(r'[a-z0-9._]{4,32}',username) or d.get('terms_accepted') is not True: raise ValueError()
    email=text(d,'email',254,False)
    if email: validate_email(email)
    u=User(username=username,role=role,first_name=text(d,'first_name').strip(),last_name=text(d,'last_name').strip(),email=email)
    validate_password(password,u)
    with transaction.atomic():
        major=Major.objects.select_for_update().get(pk=text(d,'major_id',30),is_active=True) if role!='EMPLOYEE' else None
        u.set_password(password); u.save()
        Profile.objects.create(user=u,person=Person.objects.create(),role=role,major=major,student_number=text(d,'student_number',64).strip() if role=='STUDENT' else None,personnel_code=text(d,'personnel_code',64).strip() if role!='STUDENT' else None)
        event(None,u,'REGISTER')
    return JsonResponse(user_data(u),status=201)

@endpoint('POST')
def sign_in(request):
    d=payload(request); name=text(d,'username',150).lower(); password=text(d,'password',128)
    if limited(request,'login',name): return error('RATE_LIMIT',429)
    u=authenticate(request,username=name,password=password)
    if not u: return error('INVALID_CREDENTIALS',403)
    with transaction.atomic():
        u=User.objects.select_for_update().get(pk=u.pk)
        if not u.is_active or not u.check_password(password): return error('INVALID_CREDENTIALS',403)
        if request.session.session_key: AccountSession.objects.filter(key=request.session.session_key).update(revoked=True)
        logout(request); login(request,u); now=timezone.now()
        AccountSession.objects.create(user=u,key=request.session.session_key,issued=now,last_activity=now)
        event(u,u,'LOGIN')
    return JsonResponse(user_data(u))

@endpoint('POST','user')
def sign_out(request):
    AccountSession.objects.filter(key=request.session.session_key).update(revoked=True); logout(request)
    return HttpResponse(status=204)

@endpoint('GET','user')
def me(request): return JsonResponse(user_data(request.user))

@endpoint('PATCH','user')
def profile(request):
    d=payload(request)
    if set(d)-{'email','phone'}: raise ValueError()
    with transaction.atomic():
        u=User.objects.select_for_update().get(pk=request.user.pk)
        if 'email' in d:
            email='' if d['email'] is None else text(d,'email',254,False)
            if email: validate_email(email)
            u.email=email; u.save(update_fields=['email'])
        if 'phone' in d:
            p=Profile.objects.get(user=u); p.phone=text(d,'phone',32,False); p.save(update_fields=['phone'])
        event(u,u,'PROFILE_UPDATE')
    return HttpResponse(status=204)

def revoke(u): AccountSession.objects.filter(user=u).update(revoked=True)

@endpoint('POST','user')
def change_password(request):
    d=payload(request)
    if limited(request,'password',request.user.username): return error('RATE_LIMIT',429)
    with transaction.atomic():
        u=User.objects.select_for_update().get(pk=request.user.pk)
        if not u.check_password(text(d,'current_password',128)): return error('INVALID_CREDENTIALS',403)
        pw=text(d,'new_password',128); validate_password(pw,u); u.set_password(pw); u.save(update_fields=['password']); revoke(u)
        Recovery.objects.filter(user=u,status__in=['PENDING','APPROVED']).update(status='REVOKED',digest='')
        event(u,u,'PASSWORD_CHANGE')
    logout(request); return HttpResponse(status=204)

@endpoint('POST')
def recovery(request):
    name=text(payload(request),'username',150).lower()
    if limited(request,'recovery',name): return error('RATE_LIMIT',429)
    with transaction.atomic():
        u=User.objects.select_for_update().filter(username=name,is_active=True).first()
        if u and not Recovery.objects.filter(user=u,status='PENDING').exists(): Recovery.objects.create(user=u)
    return HttpResponse(status=202)

@endpoint('POST')
def reset(request):
    if limited(request,'reset'): return error('RATE_LIMIT',429)
    d=payload(request); digest=token_digest(text(d,'token',128)); pw=text(d,'new_password',128)
    with transaction.atomic():
        candidate=Recovery.objects.filter(digest=digest,status='APPROVED').first()
        if not candidate: return error('INVALID_TOKEN')
        u=User.objects.select_for_update().get(pk=candidate.user_id)
        r=Recovery.objects.select_for_update().get(pk=candidate.pk)
        if r.digest!=digest or r.status!='APPROVED' or not r.expires or r.expires<=timezone.now() or not u.is_active: return error('INVALID_TOKEN')
        validate_password(pw,u); u.set_password(pw); u.save(update_fields=['password']); revoke(u)
        Recovery.objects.filter(user=u,status__in=['PENDING','APPROVED']).update(status='REVOKED',digest='')
        r.status='USED'; r.digest=''; r.save(); event(None,u,'PASSWORD_RESET')
    return HttpResponse(status=204)

@endpoint('GET')
def majors(request): return page([{'id':str(m.pk),'code':m.code,'name':m.name,'is_active':m.is_active} for m in Major.objects.filter(is_active=True).order_by('name')])

@endpoint('GET','admin')
def users(request): return page([user_data(u) for u in User.objects.order_by('pk')[:100]])

@endpoint('GET','admin')
def teacher_reviews(request): return page([{'id':str(p.pk),'status':p.teacher_status,'created_at':p.terms_at.isoformat(),'username':p.user.username} for p in Profile.objects.filter(role='TEACHER').select_related('user').order_by('pk')[:100]])

@endpoint('GET','admin')
def recovery_requests(request): return page([{'id':str(r.pk),'status':r.status,'created_at':r.created_at.isoformat(),'username':r.user.username} for r in Recovery.objects.select_related('user').order_by('-pk')[:100]])

def decision(request):
    d=payload(request); v=text(d,'decision',10); reason=text(d,'reason',500)
    if v not in ('APPROVED','REJECTED'): raise ValueError()
    return v,reason

@endpoint('POST','admin')
def verify(request,id):
    v,reason=decision(request)
    with transaction.atomic():
        u=User.objects.select_for_update().get(pk=id)
        if u.role=='ADMIN': return error('FORBIDDEN',403)
        u.verified=v=='APPROVED'; u.save(update_fields=['verified']); event(request.user,u,'IDENTITY_'+v,reason)
    return JsonResponse(user_data(u))

@endpoint('POST','admin')
def review_teacher(request,id):
    v,reason=decision(request)
    with transaction.atomic():
        p=Profile.objects.select_for_update().get(pk=id,role='TEACHER')
        if v=='APPROVED' and (not p.user.verified or not p.user.is_active or not p.major or not p.major.is_active): return error('NOT_ELIGIBLE',409)
        p.teacher_status=v; p.save(update_fields=['teacher_status']); event(request.user,p.user,'TEACHER_'+v,reason)
    return JsonResponse({'id':str(p.pk),'status':v,'created_at':p.terms_at.isoformat()})

@endpoint('POST','admin')
def review_recovery(request,id):
    v,reason=decision(request)
    with transaction.atomic():
        candidate=Recovery.objects.get(pk=id); u=User.objects.select_for_update().get(pk=candidate.user_id); r=Recovery.objects.select_for_update().get(pk=id)
        if r.status!='PENDING' or not u.is_active or u.role=='ADMIN': return error('NOT_ELIGIBLE',409)
        r.status=v; token=None
        if v=='APPROVED':
            Recovery.objects.filter(user=u,status='APPROVED').update(status='REVOKED',digest='')
            token,r.digest=new_reset_token(); r.expires=timezone.now()+timedelta(minutes=30)
        r.save(); event(request.user,u,'RECOVERY_'+v,reason)
    data={'id':str(r.pk),'status':v,'created_at':r.created_at.isoformat()}
    if token: data['token']=token
    return JsonResponse(data)
