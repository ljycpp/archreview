import unittest
import taskflow as t,validation as v
class PlanTests(unittest.TestCase):
 def evidence(self):return [{'id':'E1','file':'A.java','start':1,'end':1,'text':'1: return value;'}]
 def test_applicability_does_not_wait_for_removed_review(self):
  task={'task_id':'T1','judgment':'not_applicable','status':'unverified','reason':'无外部调用','evidence_ids':['E1'],'citations':[{'evidence_id':'E1','line':1,'quote':'return value;'}],'unknowns':[]}
  t.settle_program([task],self.evidence());self.assertEqual('not_applicable',task['status']);self.assertEqual('recorded',task['review']['verdict'])
 def test_missing_project_blocks_clear(self):
  task={'task_id':'T1','judgment':'clear','status':'met','evidence_prep':{'omitted':[{'path':'Other.java'}]},'unknowns':[]}
  t.settle_program([task],self.evidence());self.assertEqual('unverified',task['status'])
 def test_candidate_requires_code_and_substance(self):
  f={'id':'F1','attribute':'usability','scenario_id':'USE-01','title':'错误反馈','reason':'a very long reason without a scenario','citations':[{'evidence_id':'E1','line':1,'quote':'return value;'}]}
  self.assertFalse(v.check_candidates([f],self.evidence(),[])[0])
  f.update(trigger='非法输入',behavior='返回成功',impact='错误被掩盖')
  self.assertTrue(v.check_candidates([f],self.evidence(),[])[0])
  docs=[dict(self.evidence()[0],file='README.md')]
  self.assertFalse(v.check_candidates([f],docs,[])[0])
if __name__=='__main__':unittest.main()
