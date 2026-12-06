import unittest,inspect
import prompts,review_roles as roles,taskflow as t
class UsabilityProtocolTests(unittest.TestCase):
 def test_no_nested_comparison_contract(self):
  self.assertNotIn('comparisons:',prompts.DETECTOR)
  self.assertNotIn('validate_comparisons(',inspect.getsource(roles.assess_attribute))
 def test_one_method_card_covers_usability(self):
  prompt=roles.assessor_prompt(roles.ASSESSORS['usability'])
  self.assertIn('A-USE',prompt)
  self.assertIn('输出文本、通道、编号、顺序和退出码',prompt)
  self.assertNotIn('A-PERF',prompt)
  for business in ('座位','证书','排号'):self.assertNotIn(business,prompt)
 def test_positive_scenario_is_not_evidence(self):
  tasks,_=t.scenario_tasks({'scenarios':[{'attribute':'usability','scenario':'输出和退出码均可区分，满足反馈要求'}]},[])
  self.assertTrue(tasks[0]['question'].startswith('核查'))
if __name__=='__main__':unittest.main()
