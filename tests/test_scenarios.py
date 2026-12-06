import uuid
import unittest
from pathlib import Path
import app
import scenarios as q
import validation as v
import quality_rules as rules


class ScenarioTests(unittest.TestCase):
    def collect(self, files):
        root=app.ROOT/'data'/'scenario-tests'/uuid.uuid4().hex
        root.mkdir(parents=True)
        for path,text in files.items():
            target=root/path;target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text(text,encoding='utf-8')
        evidence=[];result=q.collect(root,list(files),evidence)
        return result,evidence

    def test_rules_find_distinct_quality_scenarios(self):
        result,_=self.collect({'PricingService.java':'''class PricingService {
 long charge(Person p) { return p.tier() == Person.Tier.PLUS ? 20 : 10; }
 int allowance(Person p) { return p.tier() == Person.Tier.PLUS ? 4 : 2; }
 LocalDate deadline() { return LocalDate.now().plusDays(10); }
 void send(Job job) {
   while (job.active()) {
     try { gateway.send(); return; }
     catch (Failure e) { if (!e.retryable) return; }
     Thread.sleep(10);
   }
 }
}''','ui.js':'''function render(job) {
 output.textContent='processing';
 if (job.status === 'CANCELLED') return;
 if (!active(job)) return;
 setTimeout(()=>load(job),100);
}'''})
        checks={s['check_id'] for s in result['signals'] if s['kind']=='candidate'}
        self.assertTrue({'MOD-01','TEST-01','AVL-01','USE-01'} <= checks)

    def test_comments_and_injected_clock_do_not_become_clock_risk(self):
        result,_=self.collect({'PricingService.java':'''class PricingService {
 private final Clock clock;
 PricingService(Clock c) { clock=c; }
 LocalDate date() { return LocalDate.now(clock); }
 // LocalDate.now() must not be a live dependency.
 String help() { return "LocalDate.now()"; }
}'''})
        self.assertFalse(any(s['check_id']=='TEST-01' and s['kind']=='candidate' for s in result['signals']))
        self.assertTrue(any(s['kind']=='positive' for s in result['signals']))

    def test_one_policy_or_role_checks_are_not_distributed_numeric_policy(self):
        result,_=self.collect({'PricingService.java':'''class PricingService {
 int rate(Person p) { return p.tier() == Person.Tier.PLUS ? 4 : 2; }
 boolean authorized(Person p) { return p.role() == Person.Role.ADMIN; }
 boolean authorizedAgain(Person p) { return p.role() == Person.Role.ADMIN; }
}'''})
        self.assertFalse(any(s['check_id']=='MOD-01' for s in result['signals']))

    def test_bounded_retry_is_not_declared_failure(self):
        result,_=self.collect({'Worker.java':'''class Worker {
 void execute() {
   int attempts=0;
   while (attempts++ < MAX_RETRIES) {
     try { remote.send(); return; } catch(Failure f) { if (!f.retryable) return; }
   }
 }
}'''})
        self.assertTrue(all(s['kind']=='candidate' for s in result['signals']))
        self.assertIn('预算相关线索',result['signals'][0]['detail'])

    def test_quality_risk_survives_but_general_improvement_does_not(self):
        evidence=[{'id':'E1','file':'PricingService.java','text':'3: return LocalDate.now();'}]
        draft=[{'id':'F1','attribute':'testability','evidence_ids':['E1']}]
        review={'finding_id':'F1','verdict':'supported','classification':'quality_risk',
            'failure_scenario':'固定日期边界测试无法提供日期','expected_behavior':'可以由调用者控制业务日期',
            'observed_behavior':'业务计算直接读取系统日期','citations':[{'evidence_id':'E1','line':3,'quote':'LocalDate.now()'}]}
        findings,_=v.gate_reviews(draft,[review],evidence)
        self.assertEqual(1,len(findings))
        review['classification']='improvement'
        self.assertEqual([],v.gate_reviews(draft,[review],evidence)[0])

    def test_missing_evidence_and_dynamic_claims_cannot_be_passes(self):
        evidence=[{'id':'E1','file':'X.java','text':'1: return items.subList(start,end);'}]
        raw=[{'check_id':'PERF-01','status':'met','reason':'分页与列表实现存在源码证据',
              'evidence_ids':['E1'],'citations':[{'evidence_id':'E1','line':1,'quote':'items.subList(start,end)'}]}]
        self.assertEqual('unverified',q.check_result(raw,[q.BY_ID['PERF-01']],evidence)[0]['status'])
        raw[0]['check_id']='MOD-01';raw[0]['citations']=[]
        self.assertEqual('unverified',q.check_result(raw,[q.BY_ID['MOD-01']],evidence)[0]['status'])
        self.assertEqual('unverified',q.check_result([],q.CHECKS,evidence)[0]['status'])

    def test_policy_requires_actual_ownership_rule(self):
        evidence=[{'id':'D1','file':'API.md','text':'1: 教师可以查询和取消所有任务。'}]
        f={'id':'F1','attribute':'security','scenario_id':'SEC-01','title':'教师间任务归属未校验',
           'requirement_basis':{'kind':'document','evidence_ids':['D1'],'quote':'教师可以查询和取消所有任务。'}}
        audit=[]
        self.assertEqual([f],q.filter_scope([f],audit,evidence,[]))
        self.assertEqual([],audit)

    def test_planner_controls_order_but_cannot_drop_or_invent_checks(self):
        plan=q.prepare_plan({'priorities':['security'],'tasks':[{'check_id':'SEC-01',
            'method_ids':['shell','authorization_review'],'focus_files':['missing','X.java']}]},['X.java'])
        self.assertEqual(6,len(plan['tasks']))
        task=next(x for x in plan['tasks'] if x['check_id']=='SEC-01')
        self.assertEqual(['authorization_review'],task['method_ids'])
        self.assertEqual(['X.java'],task['focus_files'])
        groups=q.batches(plan)
        self.assertEqual('SEC-01',groups[0][0])
        self.assertEqual(set(q.BY_ID),{i for group in groups for i in group})

    def source_facts(self, files):
        root=app.ROOT/'data'/'scenario-tests'/uuid.uuid4().hex;root.mkdir(parents=True)
        for path,text in files.items():
            target=root/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(text,encoding='utf-8')
        evidence=[];scan=q.collect(root,list(files),evidence)
        return rules.facts(root,list(files),evidence,scan)

    def test_direct_removal_needs_ownership_but_guarded_delegation_is_correct(self):
        store='''class Repository {
 public boolean delete(int id) { return rows.remove(id) != null; }
}'''
        route='''class Api {
 private final Repository repo = new Repository();
 void handle() {
  if (url.equals("/remove")) {
   repo.delete(id);
  }
 }
}'''
        docs='POST /remove?id=1 | 仅本人或管理员可删除自己的记录。'
        files={'Api.java':route,'Repository.java':store,'API.md':docs}
        self.assertEqual(['security'],[f['attribute'] for f in self.source_facts(files)])
        files['Api.java']=route.replace('repo.delete(id);','if (!authorized(user,id)) throw new Forbidden();\n   repo.delete(id);')
        self.assertEqual([],self.source_facts(files))
        files['Api.java']=route
        files['API.md']='POST /remove?id=1 | 管理员可删除全部记录。'
        self.assertEqual([],self.source_facts(files))

    def test_outer_route_guard_is_not_ignored(self):
        files={'API.md':'POST /remove?id=1 | 仅本人可删除。',
            'Repository.java':'class Repository {\n boolean delete(int id) { return rows.remove(id) != null; }\n}',
            'Api.java':'''class Api {
 private final Repository repo = new Repository();
 void handle() {
  if (authorized(user,id)) {
   if (url.equals("/remove")) { repo.delete(id); }
  }
 }
}'''}
        self.assertEqual([],self.source_facts(files))
        files['Api.java']='''class Api {
 private final Repository repo = new Repository();
 void handle() {
  verifyOwner(user,id);
  if (url.equals("/remove")) { repo.delete(id); }
 }
}'''
        self.assertEqual([],self.source_facts(files))

    def test_explicit_terminal_rendering_and_numeric_retry_budget_are_controls(self):
        files={'ui.js':'''function active(t) { return ['QUEUED','RUNNING'].includes(t.status); }
function show(t) {
 state.textContent='processing';
 if(t.status==='SUCCEEDED') { state.textContent=t.result; return; }
 if(t.status==='FAILED') { state.textContent=t.error; return; }
 if(!active(t)) return;
 setTimeout(()=>load(t),100);
}''','Worker.java':'''class Worker {
 void send() {
  int remaining=3;
  while(remaining-- > 0) {
   try { external.send(); return; } catch(Failure e) { if(!e.retryable) return; }
  }
 }
}'''}
        self.assertEqual([],self.source_facts(files))

    def test_sleep_is_not_business_clock_and_not_retrying_is_not_unbounded_retry(self):
        drafts=[{'id':'F1','attribute':'testability','title':'时间不可控','citations':[{'quote':'Thread.sleep(100);'}]},
                {'id':'F2','attribute':'availability','title':'无自动重试导致失败','citations':[{'quote':'return FAILED;'}]}]
        audit=[]
        self.assertEqual([d['id'] for d in drafts],[f['id'] for f in rules.filter_mechanisms(drafts,audit,[])])
        self.assertEqual([],audit)

    def test_displaying_real_state_is_not_missing_terminal_feedback(self):
        finding={'id':'F1','attribute':'usability','title':'终态反馈不明确，无法区分成功失败',
            'requirement_basis':{'kind':'scenario'},
            'citations':[{'quote':"label.textContent=job.status+' '+job.progress;"}]}
        audit=[]
        self.assertEqual([finding],rules.filter_mechanisms([finding],audit,[]))
        # A separate documented language requirement is not this generic criterion.
        finding['requirement_basis']={'kind':'document'}
        self.assertEqual([finding],rules.filter_mechanisms([finding],[],[]))


if __name__=='__main__':unittest.main()
