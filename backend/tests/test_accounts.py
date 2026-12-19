import json
from django.test import TestCase, Client
from accounts.models import User, Major, Profile, Recovery

class AccountTests(TestCase):
    def setUp(self):
        self.c=Client(enforce_csrf_checks=True)
        self.major=Major.objects.create(code='CS',name='Demo')
        self.pw='ExamplePassword12345'
        self.c.get('/api/v1/auth/csrf/')
    def post(self,path,data):
        return self.c.post('/api/v1/'+path,json.dumps(data),content_type='application/json',HTTP_X_CSRFTOKEN=self.c.cookies['csrftoken'].value)
    def register(self):
        return self.post('auth/register/student/',dict(username='student1',password=self.pw,first_name='Test',last_name='Student',terms_accepted=True,student_number='123',major_id=str(self.major.pk)))
    def test_registration_login_logout(self):
        self.assertEqual(self.register().status_code,201)
        self.assertFalse(User.objects.get(username='student1').verified)
        self.assertEqual(self.post('auth/login/',dict(username='STUDENT1',password=self.pw)).status_code,200)
        self.assertEqual(self.c.get('/api/v1/auth/me/').status_code,200)
        self.assertEqual(self.post('auth/logout/',{}).status_code,204)
        self.assertEqual(self.c.get('/api/v1/auth/me/').status_code,401)
    def test_duplicate(self):
        self.assertEqual(self.register().status_code,201)
        self.assertEqual(self.register().status_code,409)
        self.assertEqual(Profile.objects.count(),1)
    def test_csrf(self):
        self.assertEqual(self.c.post('/api/v1/auth/login/',{},content_type='application/json').status_code,403)
    def test_admin_denied(self):
        self.register(); self.post('auth/login/',dict(username='student1',password=self.pw))
        self.assertEqual(self.c.get('/api/v1/admin/users/').status_code,403)
    def test_recovery_generic(self):
        self.register()
        for name in ['student1','unknown']:
            self.assertEqual(self.post('auth/recovery/',{'username':name}).status_code,202)
        self.assertEqual(Recovery.objects.count(),1)
    def test_password_revokes_session(self):
        self.register(); self.post('auth/login/',dict(username='student1',password=self.pw))
        self.assertEqual(self.post('auth/password/change/',{'current_password':self.pw,'new_password':'DifferentPassword6789'}).status_code,204)
        self.assertEqual(self.c.get('/api/v1/auth/me/').status_code,401)
