import json
import unittest
import validation as v
import engine
class PerformanceTests(unittest.TestCase):
 def test_authorization_answer_does_not_close_input_boundary_task(self):
  facts={'args':['M:81'],'constraints':[{'arg':0,'field_index':1,'measure':'integer',
         'op':'gt','bound':80,'quote':'5 到 80 有效'}],
         'expected':{'exit_code':2},'actual':{'exit_code':0,'stdout':'TOTAL 81'},'differences':[]}
  evidence=[{'id':'RUN1','file':'runtime/contract-1.json','input_boundary':facts,
             'text':'1: '+json.dumps(facts)}]
  tasks=[{'task_id':'AUTH','attribute':'security'}]+v.input_boundary_tasks(evidence)
  reply={'task_results':[{'task_id':'AUTH','judgment':'clear'},
                         {'task_id':'INPUT-RUN1','judgment':'clear'}]}
  checked=v.verify_decision_targets(reply,tasks,evidence)
  self.assertEqual('clear',checked['task_results'][0]['judgment'])
  self.assertEqual('unknown',checked['task_results'][1]['judgment'])
  self.assertEqual([],checked['findings'])
 def test_ordered_batch_conflicts_with_only_first_premise(self):
  task={'task_id':'P1','attribute':'performance'}
  row={'task_id':'P1','attribute':'performance','work_scope':'full_sort','result_scope':'first_only','judgment':'risk'}
  docs=[{'id':'DOC','file':'API.md','text':'1: 逐项输出完整表格，保留排序。'}]
  answer=v.verify_decision_targets({'task_results':[row],'findings':[row]},[task],docs)
  self.assertEqual('unknown',answer['task_results'][0]['judgment'])
  self.assertEqual([],answer['findings'])
  answer=v.verify_decision_targets({'task_results':[row],'findings':[row]},[task],[])
  self.assertEqual([row],answer['findings'])
 def test_record_isolation_clear_needs_evidence_after_failure(self):
  task={'task_id':'AVL1','attribute':'availability'}
  docs=[{'id':'D','file':'API.md','text':'1: 任一项有误时仍继续检查其他记录。'}]
  row={'task_id':'AVL1','judgment':'clear','decision_check':{'unit':'record','later_records_verified':True}}
  result=v.verify_decision_targets({'task_results':[row]},[task],docs)
  self.assertEqual('unknown',result['task_results'][0]['judgment'])

 def test_visible_dependency_is_not_proof_of_current_control(self):
  task={'task_id':'T1','attribute':'testability'}
  line='return provider.pick();'
  evidence=[{'id':'E','file':'Business.java','text':'1: '+line}]
  row={'task_id':'T1','judgment':'clear'}
  answer=v.verify_decision_targets({'task_results':[row]},[task],evidence)
  self.assertEqual('unknown',answer['task_results'][0]['judgment'])
  row.update(judgment='risk',decision_check={'control':'hardwired',
             'control_refs':[{'evidence_id':'E','line':1,'quote':line}]})
  answer=v.verify_decision_targets({'task_results':[row]},[task],evidence)
  self.assertEqual('testability',answer['findings'][0]['attribute'])
 def test_required_recovery_needs_a_matching_successful_control(self):
  task={'task_id':'A1','attribute':'availability'}
  trace={'state':'verified','events':[
   {'id':'RUN1:1','file':'Report.java','line':3,'kind':'throw','source':'throw new IllegalArgumentException();'},
   {'id':'RUN1:2','file':'Report.java','line':7,'kind':'return','source':'return 2;'}]}
  case={'kind':'required_recovery','attribute':'availability','actual':{'exit_code':2}}
  evidence=[{'id':'FULL:Report.java','file':'Report.java'}]
  self.assertEqual({},v.program_observation(case,trace,[task],evidence))
  confirmed=v.program_observation(dict(case,control_run='RUN0'),trace,[task],evidence)
  self.assertEqual(['RUN1:1','RUN1:2'],confirmed['path_events'])
  self.assertEqual('supported',confirmed['disposition'])
 def test_bounds_and_optional_recovery_remain_distinct(self):
  def evidence(id,quote,args):
   payload={'status':'observed','test':{'args':args,'basis':[{'quote':quote}]},
            'actual':{'exit_code':0,'stdout':'UNAVAILABLE calls=1','stderr':''}}
   return {'id':id,'origin':'contract_execution','file':'runtime/result.json',
           'output_counts':{'calls':1},'text':'1: '+json.dumps(payload)}
  runtime=[evidence('RUN1','最多调用两次',['offline']),
           evidence('RUN2','首次失败允许一次补偿',['temporary'])]
  task={'task_id':'T1','attribute':'availability','behavior_steps':{'failure':'失败','caller':'调用'}}
  cases=v.observation_cases(runtime,{'availability'})
  _,findings,rows=v.resolve_observations({},[task],runtime,cases)
  self.assertEqual(['bound_met','awaiting_explanation'],[r['state'] for r in rows])
  self.assertEqual(1,rows[0]['facts']['observed'])
  self.assertEqual(2,rows[0]['facts']['bound'])
  self.assertEqual([],findings)
 def test_runtime_difference_cannot_be_concluded_clear(self):
  doc={'id':'DOC','file':'API.md','text':'1: Invalid inputs exit with code 2.'}
  source={'id':'JAVA','file':'Engine.java','text':'3: if (!known) return "EMPTY";'}
  result={'status':'mismatch','test':{'id':'C1','args':['bad'],'purpose':'未知输入',
     'expected':{'exit_code':2},'basis':[{'quote':'Invalid inputs exit with code 2.'}],
     'expectation_review':{'verdict':'accept'}},'actual':{'exit_code':0,'stdout':'EMPTY'},
     'mismatches':[{'field':'exit_code','expected':2,'actual':0}]}
  run={'id':'RUN1','file':'runtime/test.json','origin':'contract_execution','text':'1: '+json.dumps(result)}
  evidence=[doc,source,run]
  task={'task_id':'U1','attribute':'usability','behavior_steps':{'feedback':'核对反馈'}}
  scene={'task_id':'U1','judgment':'clear','checks':[{'step':'feedback','observed':'退出码2','refs':[['JAVA',3]]}]}
  cases=v.feedback_cases(evidence)
  tasks,findings,audit=v.resolve_feedback({'scenes':[scene]},[task],evidence,cases)
  self.assertEqual('unknown',tasks[0]['judgment'])
  self.assertEqual([],findings)
  self.assertEqual(0,audit[0]['facts']['actual']['exit_code'])
  decision={'run_id':'RUN1','task_id':'U1','disposition':'implementation','refs':[['JAVA',3]]}
  _,findings,audit=v.resolve_feedback({'feedback_decisions':[decision]},[task],evidence,cases)
  self.assertEqual('implementation_candidate',audit[0]['state'])
  self.assertEqual(0,json.loads(findings[0]['observed_behavior'])['exit_code'])
  decision.update(disposition='bad_expectation',refs=[['DOC',1]],reason='需要复核适用条件')
  _,findings,audit=v.resolve_feedback({'feedback_decisions':[decision]},[task],evidence,cases)
  self.assertEqual('expectation_disputed',audit[0]['state'])
  self.assertEqual([],findings)
 def test_growth_without_impact_is_pending(self):
  f={'id':'F1','attribute':'performance','title':'线性增长','judgment':'risk'}
  kept,audit=v.check_candidates([f],[],[])
  self.assertFalse(kept);self.assertEqual('pending',audit[0]['status'])
 def test_excess_work_requires_source_and_cost(self):
  proof={k:'有据的分析' for k in ('input_scale','execution_count','unit_cost','total_cost','avoidable_work','impact_basis')}
  f={'id':'F1','attribute':'performance','title':'重复扫描','judgment':'risk','trigger':'多个输入元素','behavior':'每次重新扫描','impact':'重复工作增加','performance_evidence':proof,'citations':[{'evidence_id':'E1','line':1,'quote':'for (int x : items) scan();'}]}
  f['evidence_ids']=['E1']
  evidence=[{'id':'E1','file':'X.java','text':'1: for (int x : items) scan();'}]
  kept,_=v.check_candidates(engine.validate_findings([f],evidence),evidence,[])
  self.assertTrue(kept)
 def test_local_check_carries_verified_path_limited_to_finding(self):
  doc={'id':'DOC','file':'API.md','text':'1: Existing requests return ALREADY_DONE.'}
  source={'id':'JAVA','file':'Engine.java','text':'1: if (existing) return "DONE";'}
  run={'id':'RUN1','file':'runtime/test.json','text':'1: DONE calls=0',
       'origin':'contract_execution','output_counts':{'calls':0}}
  f={'id':'F1','attribute':'usability','title':'重复回执','judgment':'violation',
     'trigger':'已有请求回执','behavior':'错误返回DONE','impact':'重复场景不可区分',
     'citations':[{'evidence_id':'DOC','line':1,'quote':'Existing requests return ALREADY_DONE.'},
                  {'evidence_id':'RUN1','line':1,'quote':'DONE calls=0'}],
     'behavior_checks':[{'step':'feedback','observed':'已有请求返回首次回执',
                         'citations':[{'evidence_id':'JAVA','line':1,'quote':'if (existing) return "DONE";'}]}]}
  kept,_=v.check_candidates([f],[doc,source,run])
  self.assertEqual([{'evidence_id':'RUN1','fields':{'calls':0}}],kept[0]['measured_output_counts'])
  f['behavior_checks'][0]['citations'][0]['line']=2
  self.assertFalse(v.check_candidates([f],[doc,source,run])[0])
 def test_scene_projects_the_same_source_into_task_and_finding(self):
  task={'task_id':'T1','attribute':'usability','behavior_steps':{'feedback':'对照反馈'}}
  evidence=[{'id':'DOC','file':'API.md','text':'1: Existing requests return ALREADY_DONE.'},
            {'id':'SRC','file':'Engine.java','text':'1: if (existing) return "DONE";'}]
  scene={'task_id':'T1','title':'回执相同','trigger':'已有的申请','behavior':'返回首次回执',
         'impact':'两种状态不可区分','judgment':'violation',
         'checks':[{'step':'feedback','observed':'已有申请返回首次回执','refs':[['DOC',1],['SRC',1]]}]}
  tasks,findings=v.scene_records({'scenes':[scene]},[task],evidence)
  self.assertEqual(tasks[0]['citations'],findings[0]['citations'])
  self.assertTrue(v.check_candidates([dict(findings[0],id='F1')],evidence,[task])[0])
  scene['checks'][0]['refs']=[['DOC',1],['SRC',2]]
  tasks,findings=v.scene_records({'scenes':[scene]},[task],evidence)
  self.assertEqual('unknown',tasks[0]['judgment'])
  self.assertEqual([],findings)
 def test_scene_count_claim_must_match_linked_execution(self):
  task={'task_id':'T1','attribute':'availability','behavior_steps':{'failure':'失败','caller':'调用'}}
  evidence=[{'id':'SRC','file':'Engine.java','text':'1: boolean success = service.call();'},
            {'id':'RUN','file':'runtime/calls.json','text':'1: status=FAILED calls=1','output_counts':{'calls':1}}]
  scene={'task_id':'T1','judgment':'clear','count_claims':[{'id':'RUN','field':'calls','value':2}],
         'checks':[{'step':step,'observed':'实际调用路径','refs':[['SRC',1],['RUN',1]]}
                   for step in task['behavior_steps']]}
  tasks,findings=v.scene_records({'scenes':[scene]},[task],evidence)
  self.assertEqual('unknown',tasks[0]['judgment'])
  self.assertIn('调用次数与引用的实测记录不一致或未绑定',tasks[0]['unknowns'])
  self.assertEqual([],findings)
 def test_scene_reuses_only_a_linked_approved_mismatch_basis(self):
  quote='Existing requests return ALREADY_DONE.'
  result={'status':'mismatch','test':{'basis':[{'quote':quote}],'expectation_review':{'verdict':'accept'}}}
  evidence=[{'id':'DOC','file':'API.md','text':'3: '+quote},
            {'id':'SRC','file':'Engine.java','text':'1: if (exists) return "DONE";'},
            {'id':'RUN','file':'runtime/result.json','origin':'contract_execution'}]
  task={'task_id':'T1','attribute':'usability','behavior_steps':{'feedback':'对照反馈'}}
  scene={'task_id':'T1','judgment':'violation','checks':[{'step':'feedback','observed':'回执相同',
          'refs':[['SRC',1],['RUN',1]]}]}
  for status in ('mismatch','matched'):
   result['status']=status
   evidence[-1]['text']='1: '+json.dumps(result)
   _,findings=v.scene_records({'scenes':[scene]},[task],evidence)
   self.assertEqual(status=='mismatch',bool(findings))
 def test_top_level_refs_become_one_scene_record(self):
  task={'task_id':'T1','attribute':'performance','behavior_steps':{'work':'工作','outcome':'结果'}}
  evidence=[{'id':'SRC','file':'Engine.java','text':'1: for (Seat seat : free) rank(seat);'}]
  proof={k:'随空位数量重复排序' for k in ('input_scale','execution_count','unit_cost','total_cost','avoidable_work','impact_basis')}
  scene={'task_id':'T1','title':'重复排序','trigger':'推荐一个空位','behavior':'对全部空位排序','impact':'比较次数随空位数增长','judgment':'risk','refs':[['SRC',1]],'performance_evidence':proof}
  tasks,findings=v.scene_records({'scenes':[scene]},[task],evidence)
  self.assertEqual('risk',tasks[0]['judgment'])
  kept,_=v.check_candidates([dict(findings[0],id='F1')],evidence,[task])
  self.assertEqual('有静态证据支持的候选风险，未经独立语义复核',kept[0]['candidate_note'])
 def test_count_claim_mismatch_is_rejected(self):
  evidence=[{'id':'SRC','file':'Engine.java','text':'1: service.call();'},
            {'id':'RUN1','file':'runtime/calls.json','origin':'contract_execution','output_counts':{'calls':1},'text':'1: calls=1'}]
  f={'id':'F1','attribute':'availability','title':'直接返回','judgment':'risk','trigger':'依赖失败','behavior':'调用一次后返回','impact':'没有继续补偿','citations':[{'evidence_id':'SRC','line':1,'quote':'service.call();'}],'count_claims':[{'id':'RUN1','field':'calls','value':2}]}
  kept,audit=v.check_candidates([f],evidence,[])
  self.assertEqual([],kept)
  self.assertIn('次数与引用的实测记录不一致',audit[0]['reason'])
if __name__=='__main__':unittest.main()
