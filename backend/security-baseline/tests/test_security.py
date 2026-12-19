import unittest
from datetime import datetime, timezone, timedelta
from unisupport_security.policies import *
from unisupport_security.primitives import *

class Policies(unittest.TestCase):
    def setUp(self):
        self.t=Ticket(1,10,'NEW'); self.p=Assignment(2,1,20,True)
        self.student=Actor(10,'STUDENT',True,True)
        self.staff=Actor(20,'EMPLOYEE',True,True)
        self.admin=Actor(30,'ADMIN',True,True)
    def test_owner(self): self.assertTrue(can_view_ticket(self.student,self.t))
    def test_other_student(self): self.assertFalse(can_view_ticket(Actor(11,'STUDENT',True,True),self.t,self.p))
    def test_current(self): self.assertTrue(can_view_ticket(self.staff,self.t,self.p))
    def test_former(self): self.assertFalse(can_view_ticket(self.staff,self.t,Assignment(1,1,20,False)))
    def test_cross_ticket(self): self.assertFalse(can_view_ticket(self.staff,self.t,Assignment(2,9,20,True)))
    def test_old_message(self): self.assertFalse(can_view_message(self.staff,self.t,Message(1,1,'REPLY'),self.p))
    def test_initial(self): self.assertTrue(can_view_message(self.staff,self.t,Message(1,None,'INITIAL'),self.p))
    def test_current_message(self): self.assertTrue(can_view_message(self.staff,self.t,Message(1,2,'REPLY'),self.p))
    def test_student_history(self): self.assertTrue(can_view_message(self.student,self.t,Message(1,1,'REPLY')))
    def test_admin_history(self): self.assertTrue(can_view_message(self.admin,self.t,Message(1,1,'REPLY')))
    def test_cross_message(self): self.assertFalse(can_view_message(self.admin,self.t,Message(9,1,'REPLY')))
    def test_system_hidden(self): self.assertFalse(can_view_message(self.student,self.t,Message(1,None,'SYSTEM')))
    def test_handover(self): self.assertTrue(can_view_handover(self.staff,self.t,self.p)); self.assertFalse(can_view_handover(self.student,self.t,self.p))
    def test_quarantine(self): self.assertFalse(can_download(self.admin,self.t,Message(1,2,'REPLY'),'PENDING',self.p))
    def test_download_old(self): self.assertFalse(can_download(self.staff,self.t,Message(1,1,'REPLY'),'CLEAN',self.p))
    def test_download_clean(self): self.assertTrue(can_download(self.staff,self.t,Message(1,2,'REPLY'),'CLEAN',self.p))
    def test_suspended(self): self.assertFalse(can_view_ticket(Actor(20,'EMPLOYEE',False,True),self.t,self.p))
    def test_teacher_pending(self): self.assertFalse(can_view_ticket(Actor(20,'TEACHER',True,True,False),self.t,self.p))
    def test_closed(self): self.assertFalse(can_reply(self.admin,Ticket(1,10,'CLOSED'),self.p))
    def test_unverified(self): self.assertFalse(can_create(Actor(10,'STUDENT',True)))
    def test_private(self): self.assertFalse(can_view_private(self.staff,{10})); self.assertTrue(can_view_private(self.student,{10}))

class Primitives(unittest.TestCase):
    def test_password(self): self.assertEqual(password_errors('Abcdefghijk1234'),[]); self.assertTrue(password_errors('short'))
    def test_token(self):
        t,d=new_reset_token(); n=datetime.now(timezone.utc); e=n+timedelta(minutes=30)
        self.assertTrue(valid_reset(t,d,e,n,approved=True,used=False,revoked=False))
        for token,now,used,revoked in [('wrong',n,False,False),(t,e,False,False),(t,n,True,False),(t,n,False,True)]:
            self.assertFalse(valid_reset(token,d,e,now,approved=True,used=used,revoked=revoked))
    def test_session(self):
        n=datetime.now(timezone.utc); self.assertTrue(session_valid(n,n-timedelta(minutes=40),n-timedelta(minutes=20)))
        self.assertFalse(session_valid(n,n-timedelta(hours=9),n,admin=True))
        self.assertFalse(session_valid(n,n-timedelta(hours=2),n-timedelta(hours=1)))
    def test_hmac(self): self.assertNotEqual(identity_lookup('123',b'a'*32),identity_lookup('123',b'b'*32))

if __name__=='__main__': unittest.main()
