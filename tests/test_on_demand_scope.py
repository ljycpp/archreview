import unittest
import engine as e,taskflow as t,scenarios as q
class ScopeTests(unittest.TestCase):
 def base(self):return {'tasks':[{'task_id':a,'attribute':a} for a in e.ATTRS],'obligation_limits':{},'selected_attributes':['testability'],'attribute_decisions':[{'attribute':'performance','status':'pending','reason':'规模不明'}]}
 def test_auto_runs_only_selected(self):
  p=t.apply_scope(self.base(),{});self.assertEqual(['testability'],[x['attribute'] for x in p['tasks']]);self.assertEqual([['TEST-01']],q.batches(p))
 def test_explicit_cannot_be_cancelled_by_p(self):
  p=t.apply_scope(self.base(),{'scope_mode':'selected','requested_attributes':['performance']});self.assertEqual(['performance'],p['selected_attributes'])
 def test_all_covers_six(self):
  p=t.apply_scope(self.base(),{'scope_mode':'all'});self.assertEqual(6,len(q.batches(p)));self.assertEqual(6,len(p['tasks']))
 def test_unselected_is_not_inapplicable(self):
  p=t.apply_scope(self.base(),{});self.assertFalse(any(x['status']=='not_applicable' for x in p['attribute_decisions']))
 def test_failed_p_does_not_default_to_six(self):
  p=self.base();p.pop('selected_attributes');p=t.apply_scope(p,{});self.assertEqual([],q.batches(p))
 def test_selection_validated(self):
  with self.assertRaises(ValueError):t.apply_scope(self.base(),{'scope_mode':'selected'})
if __name__=='__main__':unittest.main()
