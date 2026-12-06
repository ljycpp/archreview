import unittest,io,json,os,urllib.error
from unittest.mock import patch
import engine as e,validation as v
class JudgmentTests(unittest.TestCase):
 def finding(self):return {'id':'F1','attribute':'availability','scenario_id':'AVL-01','title':'调用约束','judgment':'violation','trigger':'依赖发生故障','behavior':'只执行一次调用','impact':'不符合次数约束','citations':[{'evidence_id':'E1','line':1,'quote':'return receipt(false, 1);'}]}
 def evidence(self):return [{'id':'E1','file':'Engine.java','text':'1: return receipt(false, 1);'}]
 def test_positive_is_not_a_finding(self):
  f=self.finding();f['judgment']='clear';self.assertFalse(v.check_candidates([f],self.evidence(),[])[0])
 def test_upper_limit_is_not_required_count(self):
  f=self.finding();f['constraint_checks']=[{'operator':'at_most','observed':1,'bound':2}]
  self.assertFalse(v.check_candidates([f],self.evidence(),[])[0])
  f['constraint_checks'][0]['observed']=3
  self.assertTrue(v.check_candidates([f],self.evidence(),[])[0])
 def test_nearby_java_lines_share_a_path_without_dropping_either(self):
  first={'id':'F1','attribute':'availability','citations':[{'file':'src/sample/Preview.java','line':20}]}
  second={'id':'F2','attribute':'usability','citations':[{'file':'src/sample/Preview.java','line':28}]}
  distant={'id':'F3','attribute':'performance','citations':[{'file':'src/sample/Preview.java','line':90}]}
  v.mark_same_paths([first,second,distant])
  self.assertEqual(first['same_path_id'],second['same_path_id'])
  self.assertEqual(['F2'],first['same_path_findings'])
  self.assertNotIn('same_path_id',distant)
  self.assertEqual('availability',first['attribute'])
 def test_lower_bound_and_exact_remain_distinct(self):
  for op in ('at_least','exactly'):
   f=self.finding();f['constraint_checks']=[{'operator':op,'observed':1,'bound':2}]
   self.assertTrue(v.check_candidates([f],self.evidence(),[])[0])
 def response(self):return io.BytesIO(json.dumps({'choices':[{'finish_reason':'stop','message':{'content':'{"task_results":[]}'}}],'usage':{'total_tokens':1}}).encode())
 def error(self,code):return urllib.error.HTTPError('https://example.test',400,'error',{},io.BytesIO(json.dumps({'error':{'code':code}}).encode()))
 def test_rate_limit_retries_once_with_logged_attempts(self):
  logs=[]
  with patch.dict(os.environ,{'API_KEY':'test','DETECTOR_MODEL':'test','API_STREAM':'false','API_RATE_LIMIT_DELAY':'0','API_RATE_LIMIT_RETRIES':'1','MAX_MODEL_CALLS':'10'}),patch('urllib.request.urlopen',side_effect=[self.error('upstream_rate_limit'),self.response()]) as request:
   result=e.Model(logs.append,lambda:False).call('A','test',{})
  self.assertEqual(2,request.call_count);self.assertEqual([1,2],[x['attempt'] for x in logs]);self.assertEqual([],result['task_results'])
 def test_invalid_request_does_not_retry(self):
  with patch.dict(os.environ,{'API_KEY':'test','DETECTOR_MODEL':'test','API_STREAM':'false'}),patch('urllib.request.urlopen',side_effect=self.error('invalid_parameter')) as request:
   with self.assertRaises(ValueError):e.Model(lambda x:None,lambda:False).call('A','test',{})
  self.assertEqual(1,request.call_count)
if __name__=='__main__':unittest.main()
