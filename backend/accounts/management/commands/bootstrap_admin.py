from getpass import getpass
import re
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction, connection
from accounts.models import User, Person, Profile

class Command(BaseCommand):
    help='Create first application administrator interactively; no default password.'
    def handle(self,*args,**options):
        username=input('Admin username: ').strip().lower()
        if not re.fullmatch(r'[a-z0-9._]{4,32}',username): raise CommandError('Invalid username')
        pw=getpass('Password: ')
        if pw!=getpass('Repeat password: '): raise CommandError('Passwords differ')
        u=User(username=username,role='ADMIN',verified=True)
        try: validate_password(pw,u)
        except ValidationError as e: raise CommandError(str(e))
        with transaction.atomic():
            with connection.cursor() as c: c.execute('SELECT pg_advisory_xact_lock(9012026)')
            if User.objects.filter(role='ADMIN').exists(): raise CommandError('Administrator already exists')
            u.set_password(pw); u.save(); Profile.objects.create(user=u,person=Person.objects.create(),role='ADMIN')
        self.stdout.write(self.style.SUCCESS('Administrator created'))
