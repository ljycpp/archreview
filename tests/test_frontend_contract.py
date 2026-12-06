"""Static UI/API contract guards. Real browser validation is separate."""
from html.parser import HTMLParser
from pathlib import Path
import unittest

class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids = []
        self.appearance = 0
        self.palette = []
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a: self.ids.append(a['id'])
        if tag == 'button' and 'data-appearance' in a: self.appearance += 1
        if a.get('name') == 'appearancePalette': self.palette.append(a['value'])

class FrontendContractTests(unittest.TestCase):
    def test_real_controls_and_unique_appearance_entry(self):
        text = (Path(__file__).resolve().parents[1] / 'web' / 'web.html').read_text(encoding='utf-8')
        page = Page(text)
        self.assertEqual(len(page.ids), len(set(page.ids)))
        self.assertEqual(1, page.appearance)
        self.assertEqual(7, len(page.palette))
        for ident in ['workspaceScroll', 'file', 'start', 'scopeMode',
                      'configForm', 'apiKey', 'modelCallLimit', 'workflowJobs', 'workflowConversation', 'workflowMessages',
                      'workflowHistoryToggle', 'workflowMessageScopes', 'maxRounds',
                      'findingList', 'designRetry', 'designBody', 'historyList', 'reportBack',
                      'reportLoading', 'reportError', 'retryReport', 'recheckResult']:
            self.assertIn(ident, page.ids)
        self.assertIn('<div class="review-method"><h3>AI 架构审查</h3>', text)
        self.assertNotIn('mode', page.ids)
        self.assertNotIn('name="mode"', text)
        self.assertNotIn('本地结构扫描', text)
        self.assertIn('id="recheckUpload"', text)
        self.assertIn('/review_controls.js', text)
        self.assertNotIn('executeCli', text)
        self.assertNotIn('execute_cli', text)
        self.assertNotIn('goal', page.ids)
        self.assertNotIn('designGoal', page.ids)
        self.assertIn('reportFilename', page.ids)
        self.assertIn("$('#reportFilename').textContent=r?.project_filename||'未记录文件名';", text)
        self.assertIn('const v=await uploadProject(f);', text)
        self.assertNotIn('非运行验证', text)
        self.assertNotIn("$('#goal')", text)
        self.assertNotIn('留空则由系统决定审查重点', text)
        self.assertIn('data-tab="overview"', text)
        self.assertFalse('data-sample' in text, 'prototype sample control leaked')
        self.assertFalse('usageDrawer' in text, 'billing UI must remain removed')

if __name__ == '__main__':
    unittest.main()
