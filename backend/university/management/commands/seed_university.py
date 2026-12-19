from django.core.management.base import BaseCommand
from django.db import transaction
from university.models import Section,Subsection
from university.seed import CATALOG
class Command(BaseCommand):
    help='Load provisional catalog without overwriting existing records.'
    @transaction.atomic
    def handle(self,*args,**options):
        for i,(code,name,children) in enumerate(CATALOG):
            section,_=Section.objects.get_or_create(code=code,defaults={'name':name,'position':i})
            for j,name in enumerate(children,1):
                Subsection.objects.get_or_create(code=f'{code}-{j:02}',defaults={'section':section,'name':name,'position':j})
        self.stdout.write('Provisional catalog seeded; no assignments created.')
