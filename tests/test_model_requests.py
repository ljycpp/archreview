import io
import json
import os
import unittest
import urllib.error
from unittest.mock import patch
import engine

class ModelRequestTests(unittest.TestCase):
 def request(self,model,base_url='https://example.test/v1',role='P'):
  seen=[]
  def fake(request,**kwargs):
   seen.append(json.loads(request.data))
   return io.BytesIO(json.dumps({'choices':[{'finish_reason':'stop','message':{'content':'{"ok":true}'}}]}).encode())
  with patch.dict(os.environ,{'PLANNER_MODEL':model,'API_KEY':'fake-local-test-key','API_STREAM':'false','API_BASE_URL':base_url}),patch.object(engine.urllib.request,'urlopen',fake):
   self.assertTrue(engine.Model(lambda x:None,lambda:False).call(role,'JSON',{})['ok'])
  return seen[0]
 def test_qwen_disables_thinking(self):
  self.assertIs(False,self.request('qwen3.5-flash')['enable_thinking'])
 def test_other_models_do_not_get_qwen_parameter(self):
  self.assertNotIn('enable_thinking',self.request('gpt-4.1-mini'))
 def test_coordinator_uses_the_configured_planner_model(self):
  self.assertEqual('planner-test',self.request('planner-test',role='Q')['model'])

 def test_official_deepseek_disables_thinking_with_its_own_parameter(self):
  body=self.request('deepseek-flash','https://api.deepseek.com/v1')
  self.assertEqual({'type':'disabled'},body['thinking'])
  self.assertNotIn('enable_thinking',body)
  self.assertNotIn('thinking',self.request('deepseek-flash'))

 def test_truncated_json_is_reported_as_output_limit(self):
  response={'choices':[{'finish_reason':'length','message':{'content':'{"ok":true}'}}]}
  with patch.dict(os.environ,{'PLANNER_MODEL':'test','API_KEY':'fake-local-test-key','API_STREAM':'false'}):
   with patch.object(engine.urllib.request,'urlopen',return_value=io.BytesIO(json.dumps(response).encode())):
    with self.assertRaises(engine.ModelFailure) as caught:
     engine.Model(lambda log:None,lambda:False).call('P','JSON',{})
  self.assertEqual('output_limit',caught.exception.code)

 def test_quota_and_rate_limit_are_separate_and_opt_out_does_not_retry(self):
  config={'DETECTOR_MODEL':'test','API_KEY':'fake-local-test-key','API_STREAM':'false'}
  for status, code, expected in [(429,'insufficient_user_quota','quota_exhausted'),
                                 (429,'rate_limit_exceeded','rate_limit'),
                                 (504,'gateway_timeout','timeout')]:
   with self.subTest(code=code),patch.dict(os.environ,config):
    error=urllib.error.HTTPError('https://example.test',status,'error',{},
                                  io.BytesIO(json.dumps({'error':{'code':code}}).encode()))
    with patch.object(engine.urllib.request,'urlopen',side_effect=error) as send:
     with self.assertRaises(engine.ModelFailure) as caught:
      engine.Model(lambda log:None,lambda:False,automatic_retries=False).call('A-TEST','JSON',{})
     self.assertEqual(expected,caught.exception.code)
     self.assertEqual(1,send.call_count)
