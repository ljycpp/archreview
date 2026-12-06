import io
import zipfile
import unittest
import uuid
from pathlib import Path
import app
import engine
import java_analysis

class JavaScopeTests(unittest.TestCase):
 def test_only_document_or_other_language_is_rejected(self):
  root=app.ROOT/'data'/'java-tests'/uuid.uuid4().hex;root.mkdir(parents=True)
  raw=io.BytesIO()
  with zipfile.ZipFile(raw,'w') as z:z.writestr('index.js','console.log(1)');z.writestr('README.md','scope')
  with self.assertRaises(ValueError):engine.unpack(raw.getvalue(),root)
 def test_ast_reports_copy_and_concatenation_inside_loop(self):
  root=app.ROOT/'data'/'java-tests'/uuid.uuid4().hex;root.mkdir(parents=True)
  (root/'Example.java').write_text('class Example { String f(String[] names){String out="";for(String n:names){out=out+n;}return out;} }',encoding='utf-8')
  result=java_analysis.analyze(root,['Example.java'])
  self.assertTrue(result['available'],result)
  method=next(x for x in result['facts'] if x['kind']=='METHOD')
  self.assertGreaterEqual(method['end'],method['line'])
  self.assertTrue(any(x['kind']=='PLUS' for x in result['cost_obligations']))
  self.assertTrue(all(x['file']=='Example.java' for x in result['facts']))
 def test_invalid_java_is_not_complete_analysis(self):
  root=app.ROOT/'data'/'java-tests'/uuid.uuid4().hex;root.mkdir(parents=True)
  (root/'Broken.java').write_text('class Broken { void f( {',encoding='utf-8')
  self.assertFalse(java_analysis.analyze(root,['Broken.java'])['available'])

 def test_invalid_encoding_is_not_silently_replaced(self):
  root=app.ROOT/'data'/'java-tests'/uuid.uuid4().hex;root.mkdir(parents=True)
  raw=io.BytesIO()
  with zipfile.ZipFile(raw,'w') as z:z.writestr('Bad.java',b'class Bad { /* \xff */ }')
  with self.assertRaises(ValueError):engine.unpack(raw.getvalue(),root)
 def test_oversized_java_is_not_silently_omitted(self):
  root=app.ROOT/'data'/'java-tests'/uuid.uuid4().hex;root.mkdir(parents=True)
  raw=io.BytesIO()
  with zipfile.ZipFile(raw,'w') as z:z.writestr('Large.java',' '*300001);z.writestr('Small.java','class Small {}')
  with self.assertRaises(ValueError):engine.unpack(raw.getvalue(),root)
