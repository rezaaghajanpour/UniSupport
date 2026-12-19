from django.db import transaction
from django.http import JsonResponse
from django.utils import timezone
from django.core.exceptions import ObjectDoesNotExist
from accounts.models import User, Major, Profile
from accounts.views import endpoint, error, payload, text
from .models import Section, Subsection, Responsibility, Item, Assignment, ReplacementReceipt
from .rules import identifier, selection, aggregate, fingerprint, eligible
import re

def guarded(method, access='user'):
    def wrap(fn):
        @endpoint(method,access)
        def view(request,*args,**kwargs):
            try: return fn(request,*args,**kwargs)
            except ObjectDoesNotExist: return error('NOT_FOUND',404)
        return view
    return wrap

def catalog(row): return {'id':str(row.pk),'code':row.code,'name':row.name,'is_active':row.is_active}
def paged(request,qs,serialize):
    p=identifier(request.GET.get('page','1')); size=identifier(request.GET.get('page_size','50'))
    if size>100 or p>100000: raise ValueError()
    count=qs.count()
    def link(n):
        q=request.GET.copy(); q['page']=n; q['page_size']=size
        return request.path+'?'+q.urlencode()
    return JsonResponse({'count':count,'next':link(p+1) if p*size<count else None,'previous':link(p-1) if p>1 else None,'results':[serialize(r) for r in qs[(p-1)*size:p*size]]})

def active_assignments(): return Assignment.objects.filter(ended_at__isnull=True,employee__is_active=True,employee__verified=True,employee__role='EMPLOYEE')
@guarded('GET')
def sections(request): return paged(request,Section.objects.filter(is_active=True).order_by('position','pk'),catalog)
@guarded('GET')
def subsections(request):
    qs=Subsection.objects.filter(is_active=True,section__is_active=True)
    if request.user.role=='STUDENT': qs=qs.filter(pk__in=active_assignments().values('subsection_id'))
    if 'section_id' in request.GET: qs=qs.filter(section_id=identifier(request.GET['section_id']))
    return paged(request,qs.order_by('position','pk'),lambda r:catalog(r)|{'section_id':str(r.section_id)})
@guarded('GET')
def teachers(request):
    qs=Profile.objects.filter(role='TEACHER',teacher_status='APPROVED',user__role='TEACHER',user__is_active=True,user__verified=True,major__is_active=True).select_related('user')
    if 'major_id' in request.GET: qs=qs.filter(major_id=identifier(request.GET['major_id']))
    return paged(request,qs.order_by('pk'),lambda p:{'id':str(p.user_id),'code':str(p.user_id),'name':p.user.get_full_name(),'is_active':True,'major_id':str(p.major_id)})

def catalog_write(model):
    @guarded('POST','admin')
    @transaction.atomic
    def create(request):
        d=payload(request); fields=values(d,model,True); row=model.objects.create(**fields)
        return JsonResponse(catalog(row),status=201)
    @guarded('PATCH','admin')
    @transaction.atomic
    def update(request,id):
        d=payload(request); row=model.objects.select_for_update().get(pk=id); fields=values(d,model,False)
        if 'code' in fields and fields.pop('code')!=row.code: return error('IMMUTABLE_CODE',409)
        if 'section' in fields and fields.pop('section').pk!=row.section_id: return error('IMMUTABLE_SECTION',409)
        for k,v in fields.items(): setattr(row,k,v)
        row.save(); return JsonResponse(catalog(row))
    return create,update

def values(d,model,create):
    allowed={'code','name','is_active'}|({'section_id','position'} if model==Subsection else {'position'} if model==Section else set())
    if set(d)-allowed or not d: raise ValueError()
    out={}
    for k in ('code','name'):
        if create or k in d: out[k]=text(d,k,40 if k=='code' else 150).strip()
    if 'code' in out and not re.fullmatch('[A-Z0-9_-]+',out['code']): raise ValueError()
    if create or 'is_active' in d:
        if type(d.get('is_active')) is not bool: raise ValueError()
        out['is_active']=d['is_active']
    if 'position' in d:
        if type(d['position']) is not int or not 0<=d['position']<=100000: raise ValueError()
        out['position']=d['position']
    if model==Subsection and (create or 'section_id' in d): out['section']=Section.objects.get(pk=identifier(d.get('section_id')))
    return out

major_create,major_update=catalog_write(Major)
section_create,section_update=catalog_write(Section)
subsection_create,subsection_update=catalog_write(Subsection)

def key(request):
    k=request.headers.get('Idempotency-Key','')
    if not re.fullmatch(r'[A-Za-z0-9._:-]{1,128}',k): raise ValueError()
    return k

def responsibility_data(r):
    items=list(r.items.order_by('pk'))
    return {'id':str(r.pk),'section_id':str(r.section_id),'employee_id':str(r.employee_id),'status':aggregate([i.status for i in items]),'items':[{'id':str(i.pk),'subsection_id':str(i.subsection_id),'status':i.status,'reason':i.reason} for i in items]}
@guarded('GET')
def requests_list(request):
    qs=Responsibility.objects.all()
    if request.user.role=='EMPLOYEE': qs=qs.filter(employee=request.user)
    elif request.user.role!='ADMIN' or not request.user.verified: return error('FORBIDDEN',403)
    return paged(request,qs.order_by('-pk'),responsibility_data)
@guarded('POST')
@transaction.atomic
def submit(request):
    u=User.objects.select_for_update().get(pk=request.user.pk)
    if not eligible(u.role,u.is_active,u.verified): return error('FORBIDDEN',403)
    d=payload(request)
    if set(d)!={'section_id','subsection_ids'}: raise ValueError()
    k=key(request); sid=identifier(d.get('section_id')); ids=selection(d.get('subsection_ids')); f=fingerprint([sid,ids])
    old=Responsibility.objects.filter(employee=u,key=k).first()
    if old: return JsonResponse(responsibility_data(old)) if old.fingerprint==f else error('IDEMPOTENCY_CONFLICT',409)
    section=Section.objects.select_for_update().get(pk=sid,is_active=True)
    rows=list(Subsection.objects.select_for_update().filter(pk__in=ids,section=section,is_active=True).order_by('pk'))
    if len(rows)!=len(ids): return error('INVALID_SELECTION',400)
    if Item.objects.filter(employee=u,subsection_id__in=ids,status='PENDING').exists(): return error('PENDING_EXISTS',409)
    r=Responsibility.objects.create(employee=u,section=section,key=k,fingerprint=f)
    Item.objects.bulk_create([Item(request=r,employee=u,subsection=s) for s in rows]); return JsonResponse(responsibility_data(r),status=201)
@guarded('POST','admin')
@transaction.atomic
def review(request,id):
    d=payload(request); decision=d.get('decision'); reason=text(d,'reason',2000).strip()
    if decision not in ('APPROVED','REJECTED'): raise ValueError()
    candidate=Item.objects.get(pk=id)
    u=User.objects.select_for_update().get(pk=candidate.employee_id)
    item=Item.objects.select_for_update().get(pk=id)
    if item.status!='PENDING': return error('ALREADY_REVIEWED',409)
    section=Section.objects.select_for_update().get(pk=item.request.section_id)
    sub=Subsection.objects.select_for_update().get(pk=item.subsection_id)
    if decision=='APPROVED':
        if not eligible(u.role,u.is_active,u.verified) or not section.is_active or not sub.is_active or sub.section_id!=section.pk: return error('INELIGIBLE',409)
        if Assignment.objects.filter(subsection=sub,ended_at__isnull=True).exists(): return error('ASSIGNMENT_EXISTS',409)
        Assignment.objects.create(subsection=sub,employee=u,actor=request.user,reason=reason)
    item.status=decision; item.reason=reason; item.reviewer=request.user; item.reviewed_at=timezone.now(); item.save()
    return JsonResponse(responsibility_data(item.request))
@guarded('POST','admin')
@transaction.atomic
def replace(request,id):
    # Fail closed until ticket-transfer workflow exists. No silent loss of responsibility.
    return error('TICKET_TRANSFER_NOT_IMPLEMENTED',409)

def requests_dispatch(request): return submit(request) if request.method=='POST' else requests_list(request)
