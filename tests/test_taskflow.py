import unittest
import uuid
from pathlib import Path
import app
import taskflow as t
import engine

class TaskFlowTests(unittest.TestCase):
 def task(self):return {'attribute':'usability','question':'非法输入是否可区分','scenario':'输入未知编号','expected_behavior':'返回明确输入错误','completion_condition':'定位返回路径并核对','basis_evidence_ids':['E1'],'focus_files':['Main.java']}
 def evidence(self):return [{'id':'E1','file':'README.md','start':1,'end':1,'text':'1: 未知编号必须报告输入错误。'},{'id':'E2','file':'Main.java','start':1,'end':1,'text':'1: return "ERROR";'}]
 def test_grounding_and_six_attribute_coverage(self):
  p=t.plan({'tasks':[self.task()]},['Main.java'],self.evidence(),'')
  self.assertEqual(set(engine.ATTRS),{x['attribute'] for x in p['tasks']})
  self.assertTrue(any(x.get('question')==self.task()['question'] and not x.get('scope_discovery') for x in p['tasks']))
  obligation=next(x for x in p['tasks'] if x.get('obligation_id'))
  self.assertIn('必须报告输入错误',obligation['question'])
  self.assertEqual('mandatory',obligation['modality'])
  bad=self.task();bad['basis_evidence_ids']=['invented']
  self.assertIsNone(t.normalize(bad,['Main.java'],self.evidence(),''))
 def test_positive_needs_exact_citation(self):
  task=t.normalize(self.task(),['Main.java'],self.evidence(),'');task['task_id']='T1'
  answer={'task_id':'T1','status':'met','evidence_ids':['E2'],'unknowns':[],'counterevidence':['已核对空结果与非法输入不同']}
  t.update([task],[answer],self.evidence());self.assertEqual('unverified',task['status'])
  answer['citations']=[{'evidence_id':'E2','line':1,'quote':'return "ERROR";'}]
  t.update([task],[answer],self.evidence());self.assertEqual('met',task['status'])
 def test_read_tools_keep_boundary(self):
  root=app.ROOT/'data/taskflow-tests'/uuid.uuid4().hex;root.mkdir(parents=True)
  (root/'Main.java').write_text('class Main { int answer(){return 42;} }',encoding='utf-8')
  evidence=[]
  self.assertTrue(t.execute({'name':'search_code','query':'answer'},root,['Main.java'],evidence,{})['hits'])
  with self.assertRaises(ValueError):t.execute({'name':'read_file','path':'../secret'},root,['Main.java'],evidence,{})
  self.assertEqual('Main.java',t.execute({'name':'read_file','path':'Main.java'},root,['Main.java'],evidence,{})['file'])
 def test_valid_finding_creates_traceable_discovery(self):
  findings=[{'id':'F1','attribute':'usability','title':'错误与空结果混淆','review_status':'supported_static_risk','evidence_ids':['E2'],'expected_behavior':'输入错误有独立反馈','citations':[{'file':'Main.java','line':1}]}]
  ledger=[];t.linked_findings(findings,ledger,self.evidence())
  self.assertEqual('not_met',ledger[0]['status']);self.assertEqual([ledger[0]['task_id']],findings[0]['task_ids'])
  shared=[{'task_id':'T1','attribute':'usability','evidence_ids':['E2'],'obligations':[{'id':'E1#1'}]},{'task_id':'T2','attribute':'usability','evidence_ids':['E2'],'obligations':[{'id':'E1#2'}]}]
  named=dict(findings[0],task_ids=['T1'],obligation_id='E1#1')
  t.linked_findings([named],shared,self.evidence())
  self.assertEqual('not_met',shared[0]['status']);self.assertNotEqual('not_met',shared[1].get('status'));self.assertEqual(['T1'],named['task_ids'])
 def test_context_is_bounded_and_marks_truncation(self):
  evidence=self.evidence()+[{'id':'E3','file':'Main.java','text':'x'*1000}]
  selected,_,meta=t.context_pack(evidence,[dict(self.task(),basis_evidence_ids=['E1'])],{},limit=150)
  self.assertLessEqual(sum(len(x['text']) for x in selected),150);self.assertTrue(meta['truncated'])
  sent=[{'id':'E1','file':'README.md','start':1,'end':1,'text':'1: 要求'}]
  task={'task_id':'T9','basis_evidence_ids':['E1'],'basis':{'fact_ids':['FACT1']},'evidence_prep':{'read':[{'path':'Main.java','line':80}]}}
  t.note_context([task],sent,[{'id':'FACT1','file':'Main.java','line':80}])
  self.assertTrue(task['evidence_prep']['context_omitted'])
  task.update(status='met',judgment='clear',unknowns=[])
  t.hold_gaps([task]);self.assertEqual('unverified',task['status']);self.assertEqual('unknown',task['judgment']);self.assertIn('证据不足',task['unknowns'])
  report=t.coverage_report({'unassigned_requirements':[{'id':'E1#9'}],'obligation_limits':{'truncated_items':[{'id':'E2#1'}]},'deferred_tasks':[{'task_id':'D1'}],'fact_coverage':[]},[task])
  self.assertEqual('finished',report['process']);self.assertFalse(report['complete']);self.assertEqual(1,report['gaps']['unassigned_requirements']);self.assertEqual(1,report['gaps']['deferred_tasks'])

 def test_rich_check_metadata_does_not_drop_grounded_tasks(self):
  p=t.plan({'checks':[{'check_id':'USE-01'}],'tasks':[self.task()]},['Main.java'],self.evidence(),'')
  task=next(x for x in p['tasks'] if x['attribute']=='usability')
  self.assertFalse(task.get('scope_discovery',False))
  self.assertEqual(set(engine.IDS.values()),set(p['checks']))

 def test_nested_project_tasks_are_normalized_without_losing_grounding(self):
  p=t.plan({'checks':[{'id':'USE-01','attribute':'usability','tasks':[self.task()]}]},['Main.java'],self.evidence(),'')
  task=next(x for x in p['tasks'] if x.get('question')==self.task()['question'])
  self.assertFalse(task.get('scope_discovery',False));self.assertEqual(self.task()['question'],task['question'])
 def test_requirement_matrix_is_not_satisfied_by_citing_an_id(self):
  evidence=[{'id':'E1','file':'README.md','text':'1: 未知编号必须报告输入错误。'}]
  generic={'attribute':'usability','question':'反馈是否可区分','scenario':'反馈','expected_behavior':'能够区分','completion_condition':'核对','basis_evidence_ids':['E1']}
  p=t.plan({'tasks':[generic]},['Main.java'],evidence,'')
  self.assertTrue(any(x.get('obligation_quote')=='未知编号必须报告输入错误' for x in p['tasks']))
  self.assertFalse(t.covers(generic,t.obligations(evidence)[0]))
 def test_presupposed_edit_site_expands_to_every_file_hit(self):
  evidence=[{'id':'E1','file':'README.md','text':'1: dry 与 mild 的灌溉阈值不同。'},{'id':'E2','file':'Engine.java','text':'1: case "dry" -> 40;'},{'id':'E3','file':'Request.java','text':'1: Set.of("dry", "mild")'}]
  raw={'attribute':'modifiability','question':'新增模式是否只需修改 Engine','scenario':'模式','expected_behavior':'只需修改 Engine.liters','completion_condition':'核对修改点','basis_evidence_ids':['E1'],'focus_files':['Engine.java']}
  p=t.plan({'tasks':[raw]},['Engine.java','Request.java'],evidence,'')
  task=next(x for x in p['tasks'] if x.get('presupposed_scope'))
  self.assertIn('Request.java',task['focus_files']);self.assertIn('Engine.java',task['required_files'])
  self.assertNotIn('只需修改',task['expected_behavior'])
 def test_absent_clock_task_is_not_a_check(self):
  evidence=[{'id':'E1','file':'README.md','text':'1: 编号必须唯一。'},{'id':'E2','file':'Main.java','text':'1: return 1;'}]
  raw={'attribute':'testability','question':'关键业务日期是否可以通过 Clock 控制','scenario':'日期','expected_behavior':'注入 Clock','completion_condition':'核对','basis_evidence_ids':['E1'],'focus_files':['Main.java']}
  p=t.plan({'tasks':[raw]},['Main.java'],evidence,'')
  clock=next(x for x in p['tasks'] if 'Clock' in x['question'])
  self.assertNotEqual('absent',clock.get('applicability'));self.assertNotEqual('not_applicable',clock['status'])
 def test_cited_mismatch_is_a_candidate_until_review(self):
  evidence=[{'id':'E1','file':'README.md','text':'1: 未知编号必须报告输入错误。允许跳过可选步骤。'},{'id':'E2','file':'Main.java','text':'1: return "EMPTY";'}]
  p=t.plan({'tasks':[]},['Main.java'],evidence,'')
  mand=next(x for x in p['tasks'] if x.get('modality')=='mandatory')
  self.assertTrue(any(x['quote'].startswith('允许跳过') and x['status']=='pending_analysis' for x in p['unassigned_requirements']))
  paths=[{'task_id':mand['task_id'],'requirement_quote':'未知编号必须报告输入错误','input_condition':'未知编号','expected_result':'输入错误','actual_result':'return EMPTY','matches':False,'citations':[{'evidence_id':'E2','line':1,'quote':'return "EMPTY";'}]}]
  t.bind_paths(p['tasks'],paths,evidence)
  found=t.promote(p['tasks'],evidence)
  self.assertEqual([mand['task_id']],[x['task_ids'][0] for x in found])
  self.assertEqual('pending_review',found[0]['review_status'])
  self.assertEqual('document',found[0]['requirement_basis']['kind'])
  import validation as v
  found[0]['id']='F9'
  self.assertEqual([],v.gate_reviews(found,[],evidence)[0])
  decision={'finding_id':'F9','verdict':'supported','classification':'defect','scenario_id':found[0]['scenario_id'],
   'failure_scenario':'输入未知编号时','expected_behavior':'必须报告输入错误','observed_behavior':'return EMPTY',
   'requirement_basis':found[0]['requirement_basis'],'citations':[{'evidence_id':'E2','line':1,'quote':'return "EMPTY";'}]}
  reviewed=v.gate_reviews([dict(found[0])],[decision],evidence)[0]
  self.assertEqual('supported_static_risk',reviewed[0]['review_status'])
  import scenarios as q
  import quality_rules as rules
  audit=[]
  kept=rules.filter_mechanisms(q.filter_scope(reviewed,audit,evidence,[],''),audit,evidence)
  self.assertEqual(1,len(kept))
  mand['review']={'verdict':'supported','missing_paths':[],'evidence_ids':['E2']}
  t.settle(p['tasks'])
  self.assertEqual('unverified',mand['status'])
  cost={'task_id':'Tc','attribute':'performance','modality':'contract','obligation_id':'Ec','obligation_quote':'只推荐一个座位','basis_evidence_ids':['E1'],'path_checks':[]}
  t.bind_paths([cost],[{'task_id':'Tc','requirement_quote':'只推荐一个座位','input_condition':'推荐一个座位','expected_result':'单次扫描','actual_result':'EMPTY 选择排序','matches':False,'citations':[{'evidence_id':'E2','line':1,'quote':'return "EMPTY";'}]}],evidence)
  self.assertFalse(t.promote([cost],evidence))
  paths[0]['matches']=True
  mand['path_checks']=[]
  t.bind_paths([mand],[paths[0]],evidence)
  self.assertTrue(mand['path_confirmed']);self.assertFalse(t.promote([mand],evidence))
 def test_shared_success_output_is_not_an_input_error_match(self):
  evidence=[{'id':'E1','file':'README.md','text':'1: 未知编号是输入错误，合法空结果返回 EMPTY。'},{'id':'E2','file':'Main.java','text':'1: return "EMPTY";'}]
  p=t.plan({'tasks':[]},['Main.java'],evidence,'')
  host=next(x for x in p['tasks'] if any(o.get('quote')=='未知编号是输入错误' for o in t.obligation_list(x)))
  self.assertIn('相同输出文本和退出路径',host['decision_rules']['violation'])
  cited={'task_id':host['task_id'],'obligation_id':next(o['id'] for o in host['obligations'] if o['quote']=='未知编号是输入错误'),'requirement_quote':'未知编号是输入错误','input_condition':'未知编号','expected_result':'输入错误','actual_result':'return EMPTY，正常输出','matches':True,'citations':[{'evidence_id':'E2','line':1,'quote':'return "EMPTY";'}]}
  t.bind_paths(p['tasks'],[cited],evidence)
  self.assertFalse(host['path_checks'][0]['matches'])
  self.assertFalse(host['path_confirmed'])
  found=t.promote(p['tasks'],evidence)
  self.assertEqual(host['task_id'],found[0]['task_ids'][0])
  self.assertEqual('pending_review',found[0]['review_status'])
  distinct=dict(cited,actual_result='写标准错误并退出 2',matches=True)
  host['path_checks']=[]
  t.bind_paths([host],[distinct],evidence)
  self.assertTrue(host['path_checks'][0]['matches'])
  self.assertFalse(t.promote([host],evidence))
 def test_uncited_or_unanchored_path_stays_a_gap(self):
  evidence=[{'id':'E1','file':'README.md','text':'1: 重复申请必须返回 ALREADY。'},{'id':'E2','file':'Main.java','text':'1: return "ISSUED";'}]
  p=t.plan({'tasks':[]},['Main.java'],evidence,'')
  task=next(x for x in p['tasks'] if x.get('modality')=='mandatory')
  t.bind_paths(p['tasks'],[{'task_id':task['task_id'],'requirement_quote':'重复申请必须返回 ALREADY','input_condition':'重复申请','expected_result':'ALREADY','actual_result':'别的状态','matches':False,'citations':[{'evidence_id':'E2','line':1,'quote':'不存在的原文'}]}],evidence)
  self.assertFalse(t.promote(p['tasks'],evidence));self.assertFalse(task.get('path_confirmed'))
 def test_context_keeps_a_hit_outside_the_preset_focus(self):
  evidence=[{'id':'E1','file':'README.md','text':'1: dry 模式必须可识别。'},{'id':'E2','file':'Engine.java','text':'1: case "dry" -> 1;'},{'id':'E3','file':'Request.java','text':'1: Set.of("dry")'}]
  p=t.plan({'tasks':[{'attribute':'usability','question':'dry 模式必须可识别吗','scenario':'模式','expected_behavior':'识别 dry','completion_condition':'核对','basis_evidence_ids':['E1'],'focus_files':['Engine.java']}]},['Engine.java','Request.java'],evidence,'')
  task=next(x for x in p['tasks'] if x.get('question')=='dry 模式必须可识别吗')
  selected,_,meta=t.context_pack(evidence,[task],{},limit=500)
  self.assertIn('Request.java',{x['file'] for x in selected});self.assertFalse(meta['truncated'])
 def test_shared_fragment_does_not_swallow_another_clause(self):
  evidence=[{'id':'E1','file':'README.md','text':'1: 未知排号必须视为输入错误。未知排号必须视为空结果。'}]
  raw={'attribute':'usability','question':'未知排号必须视为输入错误','scenario':'排号','expected_behavior':'输入错误','completion_condition':'核对','basis_evidence_ids':['E1']}
  p=t.plan({'tasks':[raw]},['Main.java'],evidence,'')
  host=next(x for x in p['tasks'] if x.get('question')==raw['question'])
  self.assertEqual(['未知排号必须视为输入错误'],[o['quote'] for o in host['obligations']])
  self.assertTrue(any(x['quote']=='未知排号必须视为空结果' and x['status']=='pending_analysis' for x in p['unassigned_requirements']))
 def test_one_task_keeps_each_linked_obligation(self):
  evidence=[{'id':'E1','file':'README.md','text':'1: 未知编号必须报告输入错误。重复申请必须返回 ALREADY。'},{'id':'E2','file':'Main.java','text':'1: return "EMPTY";'}]
  raw={'attribute':'usability','question':'未知编号必须报告输入错误；重复申请必须返回 ALREADY','scenario':'反馈','expected_behavior':'分别核对两句','completion_condition':'逐条','basis_evidence_ids':['E1']}
  p=t.plan({'tasks':[raw]},['Main.java'],evidence,'')
  host=next(x for x in p['tasks'] if '分别核对' in x.get('expected_behavior',''))
  self.assertEqual({'未知编号必须报告输入错误','重复申请必须返回 ALREADY'},{o['quote'] for o in host['obligations']})
  t.bind_paths(p['tasks'],[{'task_id':host['task_id'],'requirement_quote':'未知编号必须报告输入错误','input_condition':'未知编号','expected_result':'输入错误','actual_result':'return EMPTY','matches':True,'citations':[{'evidence_id':'E2','line':1,'quote':'return "EMPTY";'}]}],evidence)
  self.assertFalse(host['path_confirmed'])
  pending=next(o for o in host['obligations'] if o['quote']=='重复申请必须返回 ALREADY')
  self.assertFalse(t.paths_for(host,pending))
  host['review']={'verdict':'supported','missing_paths':[],'evidence_ids':['E2']}
  host['unknowns']=['尚未完成路径对照','缺少带引文的路径对照']
  t.settle(p['tasks'])
  self.assertEqual('unverified',host['status'])
  self.assertEqual({'met','unverified'},{o['status'] for o in host['obligation_results']})
  self.assertFalse(any(u in ('尚未完成路径对照','缺少带引文的路径对照') for u in host['unknowns']))
 def test_attribute_cues_become_explicit_tasks_without_modal_words(self):
  evidence=[{'id':'E1','file':'README.md','text':'1: 按当前日期和温室模式制订灌溉计划。dry 的湿度最低阈值是 40，mild 是 30。'}]
  p=t.plan({'tasks':[]},['Engine.java'],evidence,'')
  dated=next(x for x in p['tasks'] if x['attribute']=='testability')
  modes=next(x for x in p['tasks'] if x['attribute']=='modifiability')
  self.assertIn('固定',dated['question']);self.assertNotEqual('absent',dated.get('applicability'))
  self.assertTrue(any('当前日期' in c.get('quote','') for c in dated['context_quotes']))
  self.assertIn('独立位置',modes['question'])
  self.assertTrue(any('阈值' in c.get('quote','') for c in modes['context_quotes']))
  self.assertNotEqual('not_applicable',next(x for x in p['tasks'] if x['attribute']=='security')['status'])
 def test_planner_description_still_becomes_a_task(self):
  evidence=self.evidence()
  raw={'id':'task_usability_input','description':'未知编号必须报告输入错误','related_requirement':'E1#1','completion_condition':'核对返回值'}
  p=t.plan({'tasks':[raw]},['Main.java'],evidence,'')
  self.assertTrue(any(x.get('question')=='未知编号必须报告输入错误' and x['attribute']=='usability' for x in p['tasks']))
 def test_keyword_extractor_records_duplicates_and_truncation(self):
  evidence=[{'id':'E1','file':'README.md','text':'1: '+'。'.join(f'条件{i:02d}必须给出结果{i:02d}' for i in range(13))+'。'},
   {'id':'E2','file':'API.md','text':'1: 条件00必须给出结果00。普通说明没有检查标记。'}]
  p=t.plan({'tasks':[]},['Main.java'],evidence,'')
  self.assertGreaterEqual(len(p['unassigned_requirements']),12)
  self.assertTrue(all(x['status']=='pending_analysis' and not x.get('attribute') for x in p['unassigned_requirements']))
  limits=p['obligation_limits']
  self.assertGreaterEqual(limits['duplicate_quotes'],1)
  self.assertGreaterEqual(limits['unmarked_clauses'],1)
  self.assertIn('不是完整需求识别',limits['note'])
 def test_planner_fields_stay_and_one_fact_does_not_cover_another(self):
  evidence=[{'id':'E1','file':'Engine.java','text':'1: LocalDate.now();\n2: Math.random();'}]
  raw={'attribute':'testability','title':'固定日期','question':'调用方能否固定日期','scenario':'周末规则','expected_behavior':'能传入固定时钟','completion_condition':'列出日期来源',
   'basis':{'type':'code_mechanism','requirement_ids':[],'fact_ids':['FACT1']},'questions':['now()能否由测试替换？'],'methods':['read_file'],
   'scope':{'seed_files':['Engine.java'],'seed_symbols':['now'],'expansion':'从 now() 追到所有调用方'},
   'decision_rules':{'violation':'需求要求可重复，但日期只能读本机时钟'},'completion':['给出读取点和可替换性']}
  p=t.plan({'tasks':[raw]},['Engine.java'],evidence,'')
  dated=next(x for x in p['tasks'] if x.get('questions')==['now()能否由测试替换？'])
  self.assertEqual(['FACT1'],dated['basis']['fact_ids'])
  self.assertEqual(['read_file'],dated['methods'])
  self.assertEqual('从 now() 追到所有调用方',dated['scope']['expansion'])
  self.assertEqual('需求要求可重复，但日期只能读本机时钟',dated['decision_rules']['violation'])
  self.assertEqual(['给出读取点和可替换性'],dated['completion'])
  random_row=next(x for x in p['fact_coverage'] if x['kind']=='random')
  self.assertTrue(random_row['task_ids']);self.assertNotEqual(random_row['task_ids'],[dated['task_id']])
  self.assertNotIn('未安排',random_row['reason'])
  only_new={'attribute':'usability','question':'只写了新依据','scenario':'输入','expected_behavior':'对照','completion_condition':'核对','basis':{'type':'requirement','requirement_ids':['E1#1'],'fact_ids':[]}}
  kept=t.normalize(only_new,['Engine.java'],evidence,'')
  self.assertIsNotNone(kept);self.assertEqual(['E1'],kept['basis_evidence_ids'])
  outside,repairs=t.adopt_tasks([{'attribute':'testability','question':'随机序列能否固定','scenario':'随机','expected_behavior':'可以固定','completion_condition':'核对','basis':{'type':'code_mechanism','fact_ids':['FACT2']},'questions':['Math.random 在哪里'],'methods':['search_code']}],['Engine.java'],evidence,'',p['project_facts'],{x['id'] for x in p['obligations']},p['tasks'])
  self.assertEqual('testability',outside[0]['attribute']);self.assertEqual(['FACT2'],outside[0]['basis']['fact_ids']);self.assertEqual([],repairs)
 def test_prepare_reads_methods_and_defers_new_tasks(self):
  root=app.ROOT/'data/taskflow-tests'/uuid.uuid4().hex
  (root/'src').mkdir(parents=True)
  (root/'src'/'Engine.java').write_text('class Engine {\n'+'\n'.join('  int pad%d;'%i for i in range(30))+'\n  int liters(){ return Request.help(); }\n}',encoding='utf-8')
  (root/'src'/'Request.java').write_text('class Request { static String help(){ return "dry"; } }',encoding='utf-8')
  files=['src/Engine.java','src/Request.java']
  evidence=[]
  ast={'facts':[{'file':'src/Engine.java','kind':'METHOD','method':'liters','line':32,'expression':'liters'},
   {'file':'src/Engine.java','kind':'METHOD_INVOCATION','method':'liters','line':32,'expression':'Request.help()'},
   {'file':'src/Request.java','kind':'METHOD','method':'help','line':1,'expression':'help'}]}
  ast['facts'].extend([{'file':'src/Engine.java','kind':'METHOD','method':'early','line':2,'expression':'early'},{'file':'src/Other.java','kind':'METHOD','method':'help','line':1,'expression':'help'}])
  task={'task_id':'T1','attribute':'modifiability','question':'追踪 liters','questions':['灌溉计算'],'required_files':['src/Engine.java'],'focus_files':[],'scope':{'seed_files':['src/Engine.java'],'seed_symbols':['help']},'symbols':['help'],'basis':{'fact_ids':['FACT1']}}
  facts=[{'id':'FACT1','file':'src/Engine.java','line':32,'kind':'rule_branch','attribute':'modifiability'}]
  prep=t.prepare_evidence([task],root,files,evidence,ast,facts)
  self.assertTrue(any(x.get('method')=='liters' for x in prep['read']))
  self.assertFalse(any(x.get('method')=='early' for x in prep['read']))
  self.assertTrue(any(x.get('file')=='src/Request.java' for x in evidence))
  self.assertTrue(any(x.get('reason')=='同名方法无法区分' for x in task['evidence_prep']['unknown']))
  deferred,repairs=t.defer_tasks([{'attribute':'testability','question':'随机序列能否固定','scenario':'随机','expected_behavior':'可以固定','completion_condition':'核对','basis':{'type':'code_mechanism','fact_ids':['FACT2']},'questions':['Math.random 在哪里']}],files,[{'id':'E1','file':'README.md','text':'1: 保持说明'}],'x',[{'id':'FACT2','kind':'random','attribute':'testability','file':'src/Engine.java'}],set(),[],[])
  self.assertEqual('D1',deferred[0]['task_id']);self.assertEqual('deferred',deferred[0]['status']);self.assertEqual([],repairs)
  open_task={'task_id':'T2','judgment':'clear','status':'met','unknowns':[],'evidence_prep':{'omitted':[{'path':'src/Request.java'}]},'review':{'verdict':'supported','evidence_ids':['E1'],'missing_paths':[]}}
  t.hold_gaps([open_task])
  self.assertEqual('unknown',open_task['judgment']);self.assertIn('证据不足',open_task['unknowns']);self.assertEqual('unverified',open_task['status'])
 def test_task_shape_uses_whole_file_facts_and_keeps_every_attribute(self):
  root=app.ROOT/'data/taskflow-tests'/uuid.uuid4().hex
  (root/'src').mkdir(parents=True)
  (root/'src'/'Engine.java').write_text('class Engine { int execute(){ for(int i=0;i<n;i++){} return LocalDate.now().getDayOfMonth(); } }',encoding='utf-8')
  (root/'src'/'Request.java').write_text('class Request { String mode(){ return "dry"; } }',encoding='utf-8')
  evidence=[{'id':'E1','file':'README.md','text':'1: 重复申请必须返回 ALREADY_ISSUED。'}]
  p=t.plan({'tasks':[{'attribute':'performance','question':'只需修改 Engine','scenario':'成本','expected_behavior':'只需修改 Engine','completion_condition':'核对','basis_evidence_ids':['E1'],'basis':{'type':'code_mechanism','fact_ids':['NO_SUCH']}}]},['src/Engine.java','src/Request.java'],evidence,'',root=root)
  perf=next(x for x in p['tasks'] if x['attribute']=='performance')
  self.assertEqual('code_mechanism',perf['basis']['type'])
  self.assertEqual([],perf['basis']['fact_ids']);self.assertNotIn('NO_SUCH',str(perf['basis']))
  self.assertTrue(any(r.get('dropped_fact_ids')==['NO_SUCH'] for r in p['plan_repairs']))
  self.assertIn('seed_files只是调查起点',perf['scope']['expansion'])
  self.assertIn('violation',perf['decision_rules']);self.assertNotIn('只需修改',perf['expected_behavior'])
  sec=next(x for x in p['tasks'] if x['attribute']=='security')
  self.assertIn('unknown',sec['decision_rules']);self.assertIn('seed_files只是调查起点',sec['scope']['expansion'])
  self.assertEqual(6,len(p['attribute_coverage']))
  self.assertTrue(all(x['state'] in ('tasked','pending_applicability','partial') for x in p['attribute_coverage']))
  self.assertTrue(any(f['kind']=='loop' and f['file']=='src/Engine.java' for f in p['project_facts']))
 def test_code_mechanisms_keep_attributes_without_document_keywords(self):
  evidence=[{'id':'E1','file':'Engine.java','text':'1: LocalDate.now(); for (int i=0;i<n;i++) { }'}]
  p=t.plan({'tasks':[]},['Engine.java'],evidence,'')
  dated=next(x for x in p['tasks'] if x['attribute']=='testability')
  perf=next(x for x in p['tasks'] if x['attribute']=='performance')
  self.assertNotEqual('absent',dated.get('applicability'));self.assertNotEqual('not_applicable',dated['status'])
  self.assertTrue(any(m['kind']=='time_read' for m in dated['mechanisms']))
  self.assertIn('轻量',perf['question']);self.assertTrue(any(m['kind']=='loop' for m in perf['mechanisms']))
  self.assertEqual(set(engine.ATTRS),{x['attribute'] for x in p['tasks']})

 def test_review_checklist_keeps_gaps_and_exact_links(self):
  evidence=[{'id':'E1','file':'README.md','text':'1: 未知编号必须报告输入错误。dry 阈值必须是 40。'},{'id':'E2','file':'Main.java','start':1,'end':1,'text':'1: return "EMPTY";'}]
  mapped={'attribute':'usability','question':'核对文档给出的反馈和阈值','scenario':'反馈','expected_behavior':'逐条对照','completion_condition':'核对','basis_evidence_ids':['E1'],'basis':{'type':'requirement','requirement_ids':['E1#1','E1#2'],'fact_ids':[]}}
  p=t.plan({'tasks':[mapped,{'attribute':'performance','question':'无效事实不能补依据','scenario':'成本','expected_behavior':'核对','completion_condition':'核对','basis':{'type':'code_mechanism','fact_ids':['NO_SUCH']}}]},['Main.java'],evidence,'')
  host=next(x for x in p['tasks'] if x.get('question')==mapped['question'])
  self.assertEqual({'未知编号必须报告输入错误','dry 阈值必须是 40'},{o['quote'] for o in host['obligations']})
  self.assertFalse(any('NO_SUCH' in ((x.get('basis') or {}).get('fact_ids') or []) for x in p['tasks']))
  self.assertTrue(any(r.get('rejected')=='无效事实编号' for r in p['plan_repairs']))
  self.assertIn('planner_tasks',p['stage_trace']);self.assertTrue(p['stage_trace']['rejected'])
  host.update(status='met',judgment='clear',unknowns=['证据不足'],review={'verdict':'supported','missing_paths':[],'evidence_ids':['E2']},evidence_prep={'context_omitted':[{'path':'Main.java','line':1,'end':30}]})
  t.settle([host])
  self.assertEqual('unverified',host['status']);self.assertNotEqual('met',host['status']);self.assertTrue(all(o['status']!='met' for o in host['obligation_results']))
  ranged={'task_id':'T9','basis_evidence_ids':[],'evidence_prep':{'read':[{'path':'Main.java','line':1,'end':30}]}}
  t.note_context([ranged],[{'id':'E2','file':'Main.java','start':1,'end':2,'text':'1: a\n2: b'}],[])
  self.assertTrue(ranged['evidence_prep']['context_omitted'])
  methods=[{'file':'src/A.java','kind':'METHOD','method':'go','line':1,'end':4},{'file':'src/B.java','kind':'METHOD','method':'other','line':8,'end':12}]
  self.assertEqual('resolved',t.resolve_call(methods,'B.other()','src/A.java','go')['status'])
  self.assertEqual('candidate',t.resolve_call(methods,'other()','src/A.java','go')['status'])
  span=t.method_span([{'file':'src/A.java','kind':'METHOD','method':'long','line':1,'end':400}],'src/A.java',line=1)
  self.assertTrue(span['clipped']);self.assertLess(span['end'],span['full_end'])
  import validation as v
  sibling=[{'task_id':'T1','attribute':'usability','obligations':[{'id':'E1#1','quote':'未知编号必须报告输入错误'}]},{'task_id':'T2','attribute':'usability','obligations':[{'id':'E1#9','quote':'另一句'}]}]
  draft=[{'id':'F1','attribute':'usability','scenario_id':'USE-01','task_ids':['T1','T2'],'evidence_ids':['E2'],'title':'只涉及第一项'}]
  decision={'finding_id':'F1','attribute':'usability','task_ids':['T1'],'requirement_id':'E1#1','verdict':'supported','classification':'defect','scenario_id':'USE-01','failure_scenario':'输入未知编号时','expected_behavior':'必须报告输入错误','observed_behavior':'return EMPTY','citations':[{'evidence_id':'E2','line':1,'quote':'return "EMPTY";'}]}
  kept,_=v.gate_reviews(draft,[decision],evidence,sibling)
  self.assertEqual(['T1'],kept[0]['task_ids']);self.assertTrue(kept[0]['link_confirmed'])
  t.linked_findings(kept,sibling,evidence)
  self.assertEqual('not_met',sibling[0]['status']);self.assertNotEqual('not_met',sibling[1].get('status'))
  import scenarios as q
  summary=q.coverage([],[{'id':'F9','attribute':'performance','classification':'quality_risk'}],[],[{'attribute':'performance','status':'unverified','judgment':'risk'}])
  self.assertEqual('risk',next(x for x in summary if x['attribute']=='performance')['status'])
  violated=q.coverage([],[{'id':'F8','attribute':'usability','classification':'defect'}],[],[{'attribute':'usability','status':'not_met','judgment':'violation'}])
  self.assertEqual('not_met',next(x for x in violated if x['attribute']=='usability')['status'])
  self.assertEqual({'arrangement','delivery','detection','review'},set(t.coverage_report(p,p['tasks'])['layers']))
  import prompts
  self.assertNotIn('tool_requests":[]',prompts.DETECTOR);self.assertIn('不要返回tool_requests',prompts.DETECTOR)
  root=app.ROOT/'data/taskflow-tests'/uuid.uuid4().hex
  (root/'src').mkdir(parents=True)
  (root/'src'/'A.java').write_text('class A { int go(){ return 1; } }',encoding='utf-8')
  (root/'src'/'B.java').write_text('class B { int other(){ return 2; } }',encoding='utf-8')
  files=['src/A.java','src/B.java']
  ast={'facts':[{'file':'src/A.java','kind':'METHOD','method':'go','line':1,'end':1},{'file':'src/B.java','kind':'METHOD','method':'other','line':1,'end':1}]}
  tasks=[{'task_id':'T1','attribute':'performance','basis':{'fact_ids':['F1']},'required_files':[],'focus_files':[],'scope':{},'symbols':[]},{'task_id':'T2','attribute':'usability','basis':{'fact_ids':['F2']},'required_files':[],'focus_files':[],'scope':{},'symbols':[]}]
  facts=[{'id':'F1','file':'src/A.java','line':1},{'id':'F2','file':'src/B.java','line':1}]
  prep=t.prepare_evidence(tasks,root,files,[],ast,facts,limit=1)
  self.assertEqual({'src/A.java','src/B.java'},{x['path'] for x in prep['read']})
 def test_small_project_budget_and_scenario_plan(self):
  root=app.ROOT/'data/taskflow-tests'/uuid.uuid4().hex
  root.mkdir(parents=True)
  (root/'A.java').write_text('class A { int value; }',encoding='utf-8')
  (root/'B.java').write_text('class B { int value; }',encoding='utf-8')
  pack=t.project_pack(root,['A.java','B.java'],limit=12)
  self.assertFalse(pack['within_budget'])
  self.assertTrue(pack['omitted'])
  self.assertIn('未纳入',pack['note'])
  self.assertEqual([], [x for x in pack['files'] if x['file'] in {o['file'] for o in pack['omitted']}])
  kept,unread=t.detection_view(root,['A.java','B.java'],[{'focus_files':['A.java']}])
  self.assertEqual(['A.java'],[x['file'] for x in kept])
  self.assertTrue(any(x['file']=='B.java' and '未列入' in x['reason'] for x in unread))
  self.assertNotIn('class B',''.join(x.get('text','') for x in kept))
  tight,tight_unread=t.detection_view(root,['A.java','B.java'],[{'focus_files':['A.java','B.java']}],limit=12)
  self.assertEqual([],tight)
  self.assertTrue(all('未纳入' in x['reason'] for x in tight_unread))
  focused,_=t.scenario_tasks({'scenarios':[{'attribute':'performance','scenario':'推荐一个座位时是否排序全部空位','focus':[{'file':'Engine.java','method':'execute','relation':'排序'}]}]},[])
  self.assertEqual(['Engine.java'],focused[0]['focus_files'])
  named=['src/Report.java']+['src/F%d.java'%i for i in range(10)]
  located=t.plan({'scenarios':[{'attribute':'performance','scenario':'汇总是否重复扫描同一批借阅','focus':[{'file':'src/Report.java','method':'summary','relation':'汇总'},{'file':'missing/Nope.java','method':'x','relation':'不存在'}]+[{'file':'src/F%d.java'%i,'method':'m','relation':'多余'} for i in range(10)]}]},named,[],' ',scenario_mode=True)
  perf=next(x for x in located['tasks'] if '汇总是否重复扫描' in x.get('question',''))
  self.assertEqual(8,len(perf['focus_files']))
  self.assertNotIn('missing/Nope.java',perf['focus_files'])
  self.assertTrue(any('不在目录中' in (r.get('rejected_scenario') or {}).get('reason','') for r in located['plan_repairs']))
  evidence=[{'id':'E1','file':'README.md','text':'1: 未知编号必须报告输入错误。'}]
  raw={'project':{'flows':['提交编号'],'modules':[{'name':'Main','responsibility':'入口'}],'states':['空结果']},
    'contracts':[{'quote':'未知编号必须报告输入错误','kind':'mandatory'},{'quote':'不存在的契约','kind':'mandatory'}],
    'scenarios':[{'attribute':'usability','scenario':'未知编号输入后，输出和退出码是否与合法空结果不同','basis':'requirement','requirement_quote':'未知编号必须报告输入错误'},
     {'attribute':'modifiability','scenario':'规则已经集中，所以没有问题','basis':'analysis'}]}
  p=t.plan(raw,['Main.java'],evidence,'',scenario_mode=True)
  self.assertTrue(any('未知编号输入后' in x.get('question','') for x in p['tasks']))
  self.assertEqual(set(t.e.ATTRS),{x['attribute'] for x in p['tasks']})
  self.assertFalse(any(x.get('question','').startswith('核对需求') for x in p['tasks']))
  self.assertEqual(['未知编号必须报告输入错误'],[c['quote'] for c in p['contracts']])
  self.assertTrue(any(r.get('rejected_scenario') for r in p['plan_repairs']))
  self.assertTrue(any(r.get('rejected_contract') for r in p['plan_repairs']))
 def test_contract_file_follows_the_sentence_not_the_other_attribute(self):
  catalog=[
   {'file':'src/hold/HoldDesk.java','names':['requestHold'],'types':['HoldDesk'],'uses':[]},
   {'file':'src/intake/Main.java','names':['main','run'],'types':['Main'],'uses':['HoldDesk']},
   {'file':'src/report/LoanReport.java','names':['summarizeLoans'],'types':['LoanReport'],'uses':[]}]
  tasks=[{'attribute':'modifiability','question':'增加一种预约规则时要改哪些位置','scenario':'预约规则如何分布',
    'focus_files':['src/hold/HoldDesk.java'],'focus_methods':[{'file':'src/hold/HoldDesk.java','method':'requestHold'}],'task_source':'scenario'},
   {'attribute':'usability','question':'P未点名该属性的源文件','scenario':'易用性','focus_files':[],'program_added':True,'task_source':'scenario'}]
  repairs=[]
  t.bind_contract_files(tasks,catalog,[{'quote':'预约请求遇到未知副本编号时须退出 2 并说明编号无效'}],repairs)
  use=next(x for x in tasks if x['attribute']=='usability')
  self.assertIn('src/hold/HoldDesk.java',use['focus_files'])
  self.assertIn('src/intake/Main.java',use['focus_files'])
  self.assertFalse(use.get('program_added'))
  tasks.append({'attribute':'performance','question':'P未点名该属性的源文件','scenario':'性能','focus_files':[],'program_added':True,'task_source':'scenario'})
  t.bind_contract_files(tasks,catalog,[{'quote':'summarizeLoans 的访问量必须随记录数线性增长'}],repairs)
  perf=next(x for x in tasks if x['attribute']=='performance')
  self.assertEqual(['src/report/LoanReport.java'],perf['focus_files'])
 def test_follow_up_reads_named_java_only(self):
  root=app.ROOT/'data/taskflow-tests'/uuid.uuid4().hex
  root.mkdir(parents=True)
  (root/'A.java').write_text('class A { int kept; }',encoding='utf-8')
  (root/'B.java').write_text('class B { int opened; }',encoding='utf-8')
  (root/'C.java').write_text('class C { int extra; }',encoding='utf-8')
  (root/'D.java').write_text('class D { int fourth; }',encoding='utf-8')
  (root/'E.java').write_text('class E { int fifth; }',encoding='utf-8')
  (root/'F.java').write_text('class F { int sixth; }',encoding='utf-8')
  (root/'N.md').write_text('# note',encoding='utf-8')
  files=['A.java','B.java','C.java','D.java','E.java','F.java','N.md']
  accepted,rejected=t.load_requested(root,files,['B.java','missing.java','N.md','B.java','C.java','D.java','E.java','F.java'],[{'file':'A.java'}],0)
  self.assertEqual(['B.java','C.java','D.java','E.java'],[x['file'] for x in accepted])
  self.assertTrue(any(x.get('file')=='F.java' and '4' in x.get('reason','') for x in rejected))
  self.assertTrue(any(x['file']=='missing.java' for x in rejected))
  self.assertTrue(any(x['file']=='N.md' for x in rejected))
  self.assertIn('class B',accepted[0]['text'])
  tight,_=t.load_requested(root,files,['B.java'],[{'file':'A.java'}],0,limit=1)
  self.assertEqual([],tight)
