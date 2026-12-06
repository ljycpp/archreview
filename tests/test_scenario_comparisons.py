import unittest
import taskflow as t
class ComparisonTests(unittest.TestCase):
 def task(self):return {'task_id':'T1','checkpoints':[{'checkpoint_id':'C1','condition':'业务条件','expected':'约定结果','basis':'requirement'}],'judgment':'clear','status':'met','unknowns':[]}
 def evidence(self):return [{'id':'E1','file':'X.java','text':'1: return result;'}]
 def test_missing_cannot_pass(self):
  task=self.task();self.assertTrue(t.validate_comparisons([task],[],self.evidence()));self.assertEqual('unknown',task['judgment'])
 def test_contradiction_cannot_pass(self):
  task=self.task();row={'task_id':'T1','judgment':'clear','comparisons':[{'checkpoint_id':'C1','actual':'返回不同结果','matches':False,'citations':[{'evidence_id':'E1','line':1,'quote':'return result;'}]}]}
  self.assertTrue(t.validate_comparisons([task],[row],self.evidence()));self.assertEqual('unverified',task['status'])
 def test_complete_agreement(self):
  task=self.task();row={'task_id':'T1','judgment':'clear','comparisons':[{'checkpoint_id':'C1','actual':'返回约定结果','matches':True,'citations':[{'evidence_id':'E1','line':1,'quote':'return result;'}]}]}
  self.assertFalse(t.validate_comparisons([task],[row],self.evidence()))
if __name__=='__main__':unittest.main()
