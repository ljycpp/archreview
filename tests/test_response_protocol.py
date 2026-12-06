import io,json,os,unittest
from unittest.mock import patch
import engine as e
import taskflow as tf
import app

class ProtocolTests(unittest.TestCase):
 def test_planner_bare_tasks_are_normalized(self):
  self.assertEqual(1,len(e.parse_model_object('[{"attribute":"performance","question":"cost?"}]','P')['tasks']))
 def test_arbitrary_arrays_and_empty_are_rejected(self):
  for value in ('[]','null','', 'plain text'):
   with self.assertRaises((ValueError,json.JSONDecodeError)):e.parse_model_object(value,'A')
 def test_review_requires_both_arrays(self):
  with self.assertRaises(ValueError):e.parse_model_object('{"reviews":[]}','A',True)
  self.assertEqual([],e.parse_model_object('{"reviews":[],"task_audits":[]}','A',True)['reviews'])
 def test_bad_response_diagnostic_is_redacted(self):
  logs=[]
  value={'choices':[{'finish_reason':'stop','message':{'content':'bad sk-abcdefghijklmnop'}}],'usage':{'total_tokens':12}}
  with patch.dict(os.environ,{'API_KEY':'test','DETECTOR_MODEL':'test','API_STREAM':'false'}),patch('urllib.request.urlopen',return_value=io.BytesIO(json.dumps(value).encode())):
   with self.assertRaises(ValueError):e.Model(logs.append,lambda:False).call('A','test',{})
  self.assertIn('[REDACTED]',logs[0]['response_preview'])
  self.assertNotIn('sk-abcdefghijklmnop',str(logs))
  self.assertEqual('JSONDecodeError',logs[0]['error'])
 def test_absent_audit_is_not_complete(self):
  r=tf.coverage_report({},[{'task_id':'T1','status':'unverified'}])
  self.assertFalse(r['layers']['review']['complete'])
 def test_compaction_preserves_citation_ids(self):
  rows=[{'id':'E1','file':'A.java','start':1,'end':1,'text':'1: return x;'}, {'id':'E2','file':'A.java','start':1,'end':1,'text':'1: return x;'}]
  result=tf.compact_review_evidence(rows,[{'evidence_ids':['E2']}],[])
  self.assertEqual(rows[1],result[1])
 def test_stream_requires_terminal_marker(self):
  import time
  data=b'data: {"choices":[{"delta":{"content":"{}"},"finish_reason":"stop"}]}\n\n'
  with self.assertRaises(ValueError):e.read_chat_response(io.BytesIO(data),True,lambda:False,{},time.monotonic())
  obj=e.read_chat_response(io.BytesIO(data+b'data: [DONE]\n'),True,lambda:False,{},time.monotonic())
  self.assertEqual('{}',obj['choices'][0]['message']['content'])
 def test_advice_tactics_must_match_the_finding_attribute(self):
  import validation as v
  f=[{'id':'F1','attribute':'testability','task_ids':['T1']}]
  r={'finding_ids':['F1'],'tactic_ids':['TEST'],'steps':['inject'],'tradeoffs':['extra code'],'verification':['check']}
  accepted,rejected=v.recommendations([r],f)
  self.assertEqual([],rejected)
  self.assertEqual(['TEST'],accepted[0]['primary_tactic_ids'])
  r['tactic_ids']=['TEST','MOD'];self.assertFalse(v.recommendations([r],f)[0])
  r['tactic_ids']=['MOD'];self.assertFalse(v.recommendations([r],f)[0])
 def test_advice_preserves_structured_verification(self):
  import validation as v
  findings=[{'id':'F-SEC-1','attribute':'security'}]
  verification=[{'type':'检查','checks':['验证操作人权限']},
                {'type':'用例','method':'对照输入与结果','cases':[{'input':['other-user'],'expected':'拒绝'}]}]
  item={'finding_ids':['F-SEC-1'],'tactic_ids':['SEC'],'steps':['加权限校验'],
        'tradeoffs':['增加一次查询'],'verification':verification}
  accepted,rejected=v.recommendations([item],findings)
  self.assertEqual([],rejected)
  self.assertEqual(verification,accepted[0]['structured_fields']['verification'])
  self.assertIn('验证操作人权限',accepted[0]['verification'][0])
  self.assertIn('other-user',accepted[0]['verification'][1])
  accepted,rejected=v.recommendations([dict(item,verification=[{'type':'检查'}])],findings)
  self.assertFalse(accepted)
  self.assertIn('verification',rejected[0]['rejection_reason'])
 def test_partial_json_recovers_only_complete_records(self):
  content='{"task_results":[{"task_id":"T1","reason":"ok"},{"task_id":"broken" "reason":"bad"}],"findings":[]}'
  result=e.parse_model_object(content,'A')
  self.assertEqual(['T1'],[x['task_id'] for x in result['task_results']])
  self.assertIn('_protocol_warning',result)
  with self.assertRaises(ValueError):e.parse_model_object(content,'A',True)
 def test_nested_array_cannot_be_recovered_as_top_level_findings(self):
  content='{"task_results":[{"task_id":"T1","reason":"broken","nested":{"findings":[{"title":"fake"}]}} invalid]}'
  result=e.parse_model_object(content,'A')
  self.assertNotIn('findings',result)
 def test_change_inventory_reads_validation_and_computation(self):
  import uuid
  root=app.DATA/'protocol-tests'/uuid.uuid4().hex;root.mkdir(parents=True)
  (root/'Input.java').write_text('class Input { static final String ALLOWED = "alpha"; }',encoding='utf-8')
  (root/'Calc.java').write_text('class Calc { int run(String value) { return value.equals("alpha") ? 7 : 0; } }',encoding='utf-8')
  task={'symbols':['alpha'],'scope':{},'attribute':'modifiability','task_id':'T1','basis':{}}
  inv=tf.change_inventory(task,root,['Input.java','Calc.java'])
  self.assertEqual({'Input.java','Calc.java'},{h['file'] for h in inv['locations']})
  evidence=[]
  prep=tf.prepare_evidence([task],root,['Input.java','Calc.java'],evidence,{'facts':[]},[])
  self.assertEqual({'Input.java','Calc.java'},{x['path'] for x in prep['read']})
 def test_scope_description_is_not_an_obligation(self):
  data=[{'id':'E1','file':'README.md','text':'1: 业务只依赖 Java 标准库以及命令行输入，不需要网络、数据库或账号系统。未知排号必须返回输入错误。'}]
  obligations=tf.collect_obligations(data)[0]
  self.assertEqual(1,len(obligations));self.assertIn('未知排号',obligations[0]['quote'])
 def test_static_declarations_do_not_prove_testing_risk(self):
  import quality_rules as rules
  audit=[]
  f={'id':'F1','attribute':'testability','title':'静态入口无法替换算法','reason':'缺少依赖注入','citations':[{'quote':'static String execute(String[] args) {'}]}
  self.assertEqual([f],rules.filter_mechanisms([f],audit,[]))
 def test_empty_group_context_is_valid(self):
  self.assertEqual([],tf.note_context([],[]))
 def test_stream_chunks_and_usage(self):
  import time
  values=[{'id':'r1','choices':[{'index':0,'delta':{'content':'{"ok":'},'finish_reason':None}]},{'choices':[{'index':0,'delta':{'content':'true}'},'finish_reason':'stop'}]},{'choices':[],'usage':{'total_tokens':10}}]
  data=b': heartbeat\n'+b''.join(b'data: '+json.dumps(v).encode()+b'\n\n' for v in values)+b'data: [DONE]\n'
  log={};obj=e.read_chat_response(io.BytesIO(data),True,lambda:False,log,time.monotonic())
  self.assertEqual({'ok':True},e.parse_model_object(obj['choices'][0]['message']['content'],'A'))
  self.assertEqual(10,obj['usage']['total_tokens'])
  self.assertTrue(log['stream_done'])
if __name__=='__main__':unittest.main()
