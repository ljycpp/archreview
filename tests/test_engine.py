from tests import fixtures
import io
import json
import contextlib
import uuid
import unittest
from unittest.mock import patch
import zipfile
from pathlib import Path
import engine as e
import app
import validation as v

@contextlib.contextmanager
def retained_directory():
    path=app.DATA/'test-artifacts'/uuid.uuid4().hex
    path.mkdir(parents=True)
    yield str(path)

_original_data=app.DATA

def setUpModule():
    app.DATA=_original_data/'engine-tests'/uuid.uuid4().hex
    app.DATA.mkdir(parents=True)

def tearDownModule():
    app.DATA=_original_data

class EngineTests(unittest.TestCase):
    def review(self, mode='pa'):
        package=fixtures.package()
        pid=uuid.uuid4().hex;rid=uuid.uuid4().hex
        root=app.DATA/'projects'/pid;root.mkdir(parents=True)
        digest,files=e.unpack(package.read_bytes(),root)
        app.save({'id':pid,'sha256':digest,'files':files})
        options=app.review_options({'mode':mode,'scope_mode':'all'},None)
        app.save(dict(options,id=rid,version_id=pid,status='UPLOADED',events=[],calls=[],cancelled=False))
        return rid

    def test_no_goal_covers_all_without_false_pass(self):
        rid=self.review('tools_only');app.pipeline(rid);r=app.get(rid)
        self.assertEqual('all',r['review_scope']['mode'])
        self.assertEqual(set(e.ATTRS),set(r['review_scope']['focus_attributes']))
        self.assertTrue(all(c['runtime_status']=='not_executed' for c in r['coverage']))
        self.assertTrue(all(c['status']=='unverified' for c in r['coverage']))
        self.assertTrue(r['findings'])

    def test_invalid_plan_closes_automatically_after_retry(self):
        rid=self.review()
        with patch.object(e.Model,'call', return_value={'checks':['unregistered']}):
            app.pipeline(rid)
        report=app.get(rid)
        self.assertEqual('PARTIAL',report['status'])
        self.assertTrue(all(job['error']['code']=='invalid_response' for job in report['workflow']['attributes'].values()))
        self.assertEqual('SKIPPED',report['workflow']['advice']['status'])

    def test_model_error_preserves_evidence(self):
        rid=self.review()
        with patch.object(e.Model,'call',side_effect=ValueError('simulated model failure')):
            app.pipeline(rid)
        report=app.get(rid)
        self.assertEqual('PARTIAL',report['status'])
        self.assertTrue(report['evidence'])

    def test_review_failure_keeps_independent_source_patterns(self):
        rid=self.review()
        def fake(model,role,prompt,payload):
            if role=='P':
                return {'scenarios':[{'attribute':payload['attribute'],'scenario':'核查报名服务里该属性的实际路径',
                                     'focus':[{'file':'src/campus/ActivityService.java','method':'total'}]}]}
            if role=='Q':
                return {'action':'finish_partial','reason':'现有线索没有有效引用'}
            if role=='B':
                return {'recommendations':[]}
            self.assertTrue(role.startswith('A-'))
            return {'scenes':[{'task_id':t['task_id'],'title':'循环重复计数','trigger':'多次调用计数',
                               'behavior':'计数扫描报名表','impact':'需要重复扫描报名表','judgment':'risk',
                               'refs':[['MISSING',1]]} for t in payload['plan_tasks']]}
        with patch.object(e.Model,'call',fake):app.pipeline(rid)
        r=app.get(rid)
        self.assertEqual('PARTIAL',r['status'])
        self.assertEqual([],r['findings'])
        self.assertTrue(all(t.get('judgment')!='risk' for t in r['task_ledger']))
        self.assertTrue(r['pattern_observations'])
        self.assertEqual(6,len(r['coverage']))

    def test_cancellation(self):
        rid=self.review();app.change(rid,lambda o:o.update(cancelled=True,status='CANCELLED'))
        with patch.object(e.Model,'call') as model:app.pipeline(rid)
        model.assert_not_called()
        self.assertEqual('CANCELLED',app.get(rid)['status'])

    def test_design_revision(self):
        rid=self.review();app.change(rid,lambda o:o.update(status='COMPLETED'))
        bad={'nodes':[{'id':'a'}],'edges':[{'from':'a','to':'missing'}]}
        good={'nodes':[{'id':'a'},{'id':'b'}],'edges':[{'from':'a','to':'b'}],
              'decisions':[{'finding_ids':['F1'],'tactic_ids':['PERF']}],'migration':['step'],'tradeoffs':['cost'],'verification':['test']}
        app.change(rid,lambda o:o.update(findings=[{'id':'F1','attribute':'performance','review_status':'supported_static_risk'}]))
        with patch.object(e.Model,'call',side_effect=[bad,{'issues':[]},good,{'issues':[]}]) as model:app.design(rid,'保持单体')
        self.assertEqual(4,model.call_count)
        report=app.get(rid)
        self.assertEqual('READY',report['design_status'])
        self.assertEqual([],report['proposals'][0]['errors'])

    def test_unreviewed_findings_cannot_drive_design(self):
        rid=self.review()
        app.change(rid,lambda o:o.update(findings=[{'id':'F1','attribute':'security','origin':'heuristic'}]))
        with patch.object(e.Model,'call') as model:app.design(rid,'')
        model.assert_not_called()
        self.assertEqual('FAILED',app.get(rid)['design_status'])

    def test_quote_gate_rejects_fabrication(self):
        drafts=[{'id':'F1','attribute':'security'}]
        evidence=[{'id':'E1','file':'a.java','text':'10: store.cancel(id);'}]
        decisions=[{'finding_id':'F1','verdict':'supported','classification':'defect',
                    'failure_scenario':'学生取消他人的报名','expected_behavior':'仅所有者或者管理员可以取消',
                    'observed_behavior':'直接通过编号删除记录','citations':[{'evidence_id':'E1','line':10,'quote':'owner.equals(user)'}]}]
        self.assertEqual([],v.gate_reviews(drafts,decisions,evidence)[0])
        decisions[0]['citations'][0]['quote']='store.cancel(id);'
        self.assertEqual(1,len(v.gate_reviews(drafts,decisions,evidence)[0]))
        decisions[0]['verdict']='uncertain'
        self.assertEqual([],v.gate_reviews(drafts,decisions,evidence)[0])
        decisions[0].update(verdict='supported',classification='positive')
        self.assertEqual([],v.gate_reviews(drafts,decisions,evidence)[0])

    def test_tactic_gate(self):
        rec={'finding_ids':['F1'],'tactic_ids':['AVL'],'steps':['x'],'tradeoffs':['y'],'verification':['z']}
        accepted,rejected=v.recommendations([rec],[{'id':'F1','attribute':'security'}])
        self.assertFalse(accepted);self.assertTrue(rejected)

    def test_design_cannot_omit_findings(self):
        graph={'nodes':[{'id':'x'}],'edges':[],
               'decisions':[{'finding_ids':['F1'],'tactic_ids':['SEC']}],
               'migration':['modify'],'tradeoffs':['cost'],'verification':['test']}
        errors=v.proposal_errors(graph,[{'id':'F1'},{'id':'F2'}])
        self.assertTrue(any('F2' in error for error in errors))

    def test_merge_only_same_hotspot(self):
        findings=[{'id':'F1','attribute':'performance','citations':[{'file':'A.java','line':12}]},
                  {'id':'F2','attribute':'performance','citations':[{'file':'A.java','line':90}]}]
        fact={'id':'TPERF1','attribute':'performance','evidence_ids':['E1']}
        merged=v.merge_structural(findings,[fact],[{'id':'E1','file':'A.java','start':10,'end':15}])
        self.assertEqual(['F2','TPERF1'],[x['id'] for x in merged])

    def test_structural_summary(self):
        with retained_directory() as t:
            root=Path(t)
            (root/'One.java').write_text('class One { final Two value; One(Two value) { this.value=value; } }')
            (root/'Two.java').write_text('class Two { One value; }')
            result=v.structure(root,['One.java','Two.java'])
            self.assertTrue(result['cycle_signal'])
            self.assertTrue(any('Two value' in c['parameters'] for c in result['constructors']))

    def test_source_bundle(self):
        with retained_directory() as t:
            root=Path(t);(root/'A.java').write_text('class A {}')
            evidence=[];bundle=v.context_bundle(root,['A.java'],evidence)
            self.assertEqual(['A.java'],bundle['complete_files'])
            self.assertEqual('source_context',evidence[0]['origin'])

    def test_repeated_traversal_rule_and_control(self):
        rid=self.review();project=app.get(app.get(rid)['version_id'])
        root=app.DATA/'projects'/project['id'];evidence=[]
        facts=v.repeated_traversal(root,project['files'],evidence)
        self.assertEqual(1,len(facts));self.assertEqual('structural_rule',facts[0]['origin'])
        self.assertTrue(any(x['file'].endswith('Store.java') for x in evidence))
        # A batch-map lookup without a collection traversal must not trigger.
        path=root/'src/campus/Store.java'
        text=path.read_text(encoding='utf-8').replace('return (int) registrations.values().stream().filter(r -> r.activityId() == activity).count();','return 0;')
        path.write_text(text,encoding='utf-8')
        self.assertEqual([],v.repeated_traversal(root,project['files'],[]))

    def blob(self,path,text='class X {}'):
        b=io.BytesIO()
        with zipfile.ZipFile(b,'w') as z:z.writestr(path,text)
        return b.getvalue()
    def test_zip_boundary(self):
        with retained_directory() as t:
            for path in ['../escape.java','/absolute.java','C:/escape.java']:
                with self.assertRaises(ValueError):e.unpack(self.blob(path),Path(t))
    def test_secret_and_label_exclusion(self):
        with retained_directory() as t:
            for path in ['.env','evaluator-only/gold-findings.json','build/X.java']:
                with self.assertRaises(ValueError):e.unpack(self.blob(path),Path(t))
        self.assertNotIn('sk-abcdefghijklmnop',e.redact('key=sk-abcdefghijklmnop'))
    def test_read_boundary(self):
        with retained_directory() as t:
            with self.assertRaises(ValueError):e.source(Path(t),'../file.java')
    def test_evidence_validation(self):
        self.assertEqual([],e.validate_findings([{'attribute':'security','evidence_ids':['fake']}],[{'id':'E1'}]))
    def test_graph(self):
        self.assertTrue(e.validate_graph({'nodes':[{'id':'a'}],'edges':[{'from':'a','to':'a'}]}))
        self.assertEqual([],e.validate_graph({'nodes':[{'id':'a'},{'id':'b'}],'edges':[{'from':'a','to':'b'}]}))
    def test_sample(self):
        package=fixtures.package()
        with retained_directory() as t:
            e.unpack(package.read_bytes(),Path(t));result=e.scan(Path(t))
            self.assertTrue(result['files'])
            self.assertTrue(any(c['attribute']=='performance' for c in result['candidates']))
            self.assertTrue(any(c['attribute']=='security' for c in result['candidates']))
if __name__=='__main__':unittest.main()
