import unittest,uuid
from pathlib import Path
import app,taskflow as t
class MechanismTests(unittest.TestCase):
 def facts(self,code):
  root=app.DATA/'mechanism-tests'/uuid.uuid4().hex;root.mkdir(parents=True)
  (root/'Demo.java').write_text(code,encoding='utf-8')
  return t.scan_facts(['Demo.java'],[],{},root)[0]
 def test_noncode_does_not_trigger(self):
  self.assertEqual([],self.facts('class Demo { // LocalDate.now() while(true)\n String text="PreparedStatement"; }'))
 def test_static_pure_method_is_not_state(self):
  self.assertFalse(any(f['kind']=='shared_state' for f in self.facts('class Demo { static int add(int a,int b){return a+b;} }')))
 def test_static_field_is_state(self):
  self.assertTrue(any(f['kind']=='shared_state' for f in self.facts('class Demo { static int counter=0; }')))
 def test_modern_time_and_http(self):
  facts=self.facts('class Demo { Object now(){return Instant.now();} void load(HttpClient c){c.sendAsync(r,h).join();} }')
  self.assertTrue({'time_read','external'}.issubset({f['kind'] for f in facts}))
 def test_all_loop_locations_retained(self):
  f=self.facts('class Demo { void run(){\nfor(int i=0;i<2;i++){}\nwhile(true){}\n} }')
  self.assertEqual(2,len([x for x in f if x['kind']=='loop']))
 def test_family_requires_evidence(self):
  rows=t.family_matrix(['performance'],{'family_results':[{'attribute':'performance','family_id':'data_access','status':'checked','reason':'yes'}]},[])
  self.assertTrue(all(x['status']=='unknown' for x in rows))
if __name__=='__main__':unittest.main()
