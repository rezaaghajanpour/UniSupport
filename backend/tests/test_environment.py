from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction

class EnvironmentTests(TestCase):
    def test_live(self):
        self.assertEqual(self.client.get('/health/live/').json(), {'status':'ok'})
    def test_ready(self):
        self.assertEqual(self.client.get('/health/ready/').status_code, 200)
    def test_csrf(self):
        response = Client(enforce_csrf_checks=True).get('/api/v1/auth/csrf/')
        self.assertEqual(response.status_code, 204)
        self.assertIn('csrftoken', response.cookies)
    def test_user_unique(self):
        User = get_user_model()
        User.objects.create_user(username='Sample', password='ExamplePassword123')
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create_user(username='sample')
    def test_role_constraint(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            get_user_model().objects.create(username='invalid', role='OTHER')
