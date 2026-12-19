import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from university.rules import identifier,selection,aggregate,fingerprint,eligible
from university.seed import CATALOG
class Rules(unittest.TestCase):
 def test_seed(self): self.assertEqual(sum(len(x[2]) for x in CATALOG),38); self.assertEqual(len({x[0] for x in CATALOG}),6)
 def test_id(self): self.assertEqual(identifier('12'),12)
 def test_bad_ids(self):
  for v in [True,1,'0','01','-1','9223372036854775808',None]:
   with self.assertRaises(ValueError): identifier(v)
 def test_selection(self): self.assertEqual(selection(['2','1']),[1,2])
 def test_bad_selection(self):
  for v in [[],['1','1'],'1',[1],['1']*101]:
   with self.assertRaises(ValueError): selection(v)
 def test_pending(self): self.assertEqual(aggregate(['APPROVED','PENDING']),'PENDING')
 def test_partial(self): self.assertEqual(aggregate(['APPROVED','REJECTED']),'PARTIALLY_APPROVED')
 def test_terminal(self):
  for s in ['APPROVED','REJECTED']: self.assertEqual(aggregate([s,s]),s)
 def test_invalid_states(self):
  for s in [[],['INVALID']]:
   with self.assertRaises(ValueError): aggregate(s)
 def test_hash(self): self.assertEqual(fingerprint({'a':1,'b':2}),fingerprint({'b':2,'a':1})); self.assertNotEqual(fingerprint([1]),fingerprint([2]))
 def test_eligibility(self):
  for r in ['STUDENT','EMPLOYEE','TEACHER','ADMIN']:
   for a in [True,False]:
    for v in [True,False]: self.assertEqual(eligible(r,a,v),r=='EMPLOYEE' and a and v)
