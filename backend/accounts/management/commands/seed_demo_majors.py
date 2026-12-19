from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from accounts.models import Major
class Command(BaseCommand):
    def handle(self,*args,**options):
        if not settings.DEBUG: raise CommandError('Development only')
        Major.objects.get_or_create(code='DEMO-CS',defaults={'name':'مهندسی کامپیوتر (نمونه)'})
