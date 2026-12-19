import json,unittest,re
from pathlib import Path
from jsonschema import Draft202012Validator
S=json.loads((Path(__file__).resolve().parents[1]/'api/openapi.json').read_text())
class Contract(unittest.TestCase):
 def test_unique_operations(self):
  ids=[o['operationId'] for p in S['paths'].values() for o in p.values()]; self.assertEqual(len(ids),len(set(ids)))
 def test_refs(self):
  for n in re.findall(r'#/components/schemas/([A-Za-z0-9]+)',json.dumps(S)): self.assertIn(n,S['components']['schemas'])
 def test_schemas(self):
  for schema in S['components']['schemas'].values(): Draft202012Validator.check_schema(schema)
 def test_csrf(self):
  for p in S['paths'].values():
   for m,o in p.items():
    if m!='get': self.assertIn('X-CSRFToken',[x['name'] for x in o['parameters']])
 def test_paths(self):
  for p,methods in S['paths'].items():
   self.assertEqual(p,p.strip())
   for o in methods.values(): self.assertEqual(set(re.findall(r'\{(\w+)\}',p)),{x['name'] for x in o.get('parameters',[]) if x['in']=='path'})
 def test_admin(self):
  for p,methods in S['paths'].items():
   if p.startswith('/admin/'): self.assertTrue(all(o['x-roles']==['ADMIN'] for o in methods.values()))
 def test_ticket_shape(self):
  schemas=S['components']['schemas']; v=Draft202012Validator(schemas['CreateSubsection']); good={'type':'SUBSECTION','subject':'hello','body':'hello world','subsection_id':'1'}; self.assertTrue(v.is_valid(good)); self.assertFalse(v.is_valid(good|{'teacher_id':'2'})); self.assertFalse(v.is_valid(good|{'subsection_id':1}))
 def test_public(self):
  for p,methods in S['paths'].items():
   for o in methods.values(): self.assertEqual(o['security']==[],o['x-roles']=='PUBLIC')
if __name__=='__main__': unittest.main()
