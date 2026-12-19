from django.test import TestCase
from django.db import IntegrityError, transaction
from accounts.models import User
from university.models import Section,Subsection,Assignment,Item
from university.management.commands.seed_university import Command
from university.views import submit,review,subsections,replace
from django.test import RequestFactory
import json
class UniversityTests(TestCase):
    def setUp(self):
        self.s=Section.objects.create(code='S',name='S'); self.t=Section.objects.create(code='T',name='T')
        self.a=Subsection.objects.create(section=self.s,code='A',name='A'); self.b=Subsection.objects.create(section=self.s,code='B',name='B'); self.c=Subsection.objects.create(section=self.t,code='C',name='C')
        self.employee=User.objects.create_user(username='worker',role='EMPLOYEE',verified=True)
        self.admin=User.objects.create_user(username='admin',role='ADMIN',verified=True)
        self.student=User.objects.create_user(username='student',role='STUDENT',verified=True)
        self.rf=RequestFactory()
    def call(self,fn,user,data=None,**kwargs):
        r=self.rf.get('/') if data is None else self.rf.post('/',data=json.dumps(data),content_type='application/json',HTTP_IDEMPOTENCY_KEY='test-key')
        r.user=user; r._dont_enforce_csrf_checks=True
        return fn(r,**kwargs)
    def send(self,ids,user=None): return self.call(submit,user or self.employee,{'section_id':str(self.s.pk),'subsection_ids':[str(i.pk) for i in ids]})
    def test_cross_section(self): self.assertEqual(self.send([self.a,self.c]).status_code,400)
    def test_student_denied(self): self.assertEqual(self.send([self.a],self.student).status_code,403)
    def test_replay(self):
        self.assertEqual(self.send([self.a]).status_code,201); self.assertEqual(self.send([self.a]).status_code,200); self.assertEqual(self.send([self.b]).status_code,409)
    def test_partial(self):
        self.send([self.a,self.b]); a,b=Item.objects.order_by('pk')
        self.assertEqual(self.call(review,self.admin,{'decision':'APPROVED','reason':'ok'},id=a.pk).status_code,200)
        result=self.call(review,self.admin,{'decision':'REJECTED','reason':'no'},id=b.pk)
        self.assertEqual(json.loads(result.content)['status'],'PARTIALLY_APPROVED')
    def test_unique_assignment(self):
        Assignment.objects.create(subsection=self.a,employee=self.employee,actor=self.admin,reason='test')
        with self.assertRaises(IntegrityError),transaction.atomic(): Assignment.objects.create(subsection=self.a,employee=self.employee,actor=self.admin,reason='test')
    def test_student_catalog(self):
        self.assertEqual(json.loads(self.call(subsections,self.student).content)['count'],0)
        Assignment.objects.create(subsection=self.a,employee=self.employee,actor=self.admin,reason='test')
        self.assertEqual(json.loads(self.call(subsections,self.student).content)['count'],1)
    def test_replace_blocked(self): self.assertEqual(self.call(replace,self.admin,{},id=self.a.pk).status_code,409)
    def test_seed(self):
        Command().handle(); Command().handle(); self.assertEqual(Subsection.objects.count(),41)
