import io
import json
import os
import tempfile
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

import app
import engine as e
import prompts
import review_roles as roles
import review_workflow as q


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        data = Path(temp.name)
        override = patch.object(app, 'DATA', data)
        override.start()
        self.addCleanup(override.stop)
        project_id = uuid.uuid4().hex
        root = data / 'projects' / project_id
        root.mkdir(parents=True)
        (root / 'Entry.java').write_text('class Entry {\n  int calculate() { return 10; }\n}', encoding='utf-8')
        (root / 'Details.java').write_text('class Details {\n  int size() { return 12; }\n}', encoding='utf-8')
        app.save({'id': project_id, 'files': ['Entry.java', 'Details.java']})
        self.project_id = project_id

    def create(self, attributes=None, *, legacy=False, **options):
        self.rid = uuid.uuid4().hex
        request = {'mode': 'pa', 'scope_mode': 'selected' if attributes else 'all',
                   'requested_attributes': attributes or [], **options}
        options = app.review_options(request, None)
        if legacy:
            options['workflow']['version'] = 1
            options['workflow'].pop('messages')
            options['workflow'].pop('max_rounds')
        app.save(dict(options, id=self.rid, version_id=self.project_id, status='UPLOADED', events=[], calls=[]))

    def run_review(self, fake):
        with patch.object(e.Model, 'call', fake):
            app.pipeline(self.rid)
        return app.get(self.rid)

    def action(self, target, name, revision=None):
        if revision is None:
            revision = app.get(self.rid)['workflow']['revision']
        app.change(self.rid, lambda report: q.apply_action(report, target, name, revision))

    def planned(self, attribute, file='Entry.java', scenario='检查计算路径的项目场景'):
        return {'attribute': attribute, 'scenario': scenario, 'focus': [{'file': file}]}

    def scene(self, task, path='Entry.java', judgment='clear', **extra):
        refs = [['FULL:' + path, 2]]
        return dict(task_id=task['task_id'], title='计算路径核查', trigger='调用计算方法',
                    behavior='按固定值完成计算', impact='影响调用方获取的结果', reason='已核对实际计算路径',
                    judgment=judgment, refs=refs, checks=[{'step': step, 'refs': refs, 'observed': '核对计算源码'}
                                                         for step in task['behavior_steps']], **extra)

    def test_all_six_roles_get_separate_scope_and_b_gets_confirmed_no_findings(self):
        self.create()
        seen = []

        def fake(model, role, prompt, payload):
            seen.append(role)
            if role == 'P':
                attr = payload['attribute']
                self.assertEqual([attr], payload['requested_attributes'])
                self.assertEqual([attr], list(payload['registry']))
                self.assertNotIn('return 10', str(payload))
                # Program scope wins over an out-of-scope planner response.
                other = next(option for option in e.ATTRS if option != attr)
                return {'project': {'flows': ['计算']}, 'scenarios': [self.planned(attr), self.planned(other, 'Details.java')]}
            if role == 'B':
                self.assertEqual(e.ATTRS, [result['attribute'] for result in payload['attribute_results']])
                self.assertTrue(all(result['status'] == 'NO_FINDINGS' for result in payload['attribute_results']))
                self.assertEqual([], payload['findings'])
                return {'recommendations': [], 'summary': '已评估的场景内未发现风险'}
            attr, = payload['attributes']
            self.assertEqual(role, roles.ASSESSORS[attr].name)
            self.assertEqual([attr], list(payload['methods']))
            self.assertEqual({'Entry.java'}, {item['file'] for item in payload['evidence']})
            self.assertTrue(all(task['attribute'] == attr for task in payload['plan_tasks']))
            self.assertEqual({'flows': ['计算']}, payload['project_understanding'])
            return {'scenes': [self.scene(task) for task in payload['plan_tasks']]}

        report = self.run_review(fake)
        self.assertEqual(['P', 'A-MOD', 'P', 'A-TEST', 'P', 'A-AVL', 'P', 'A-PERF', 'P', 'A-SEC', 'P', 'A-USE', 'B'], seen)
        self.assertEqual('COMPLETED', report['status'])
        self.assertEqual('SKIPPED', report['design_status'])
        self.assertEqual({'met'}, {item['status'] for item in report['coverage']})

    def test_q_replans_source_gaps_and_keeps_the_other_attribute(self):
        self.create(['testability', 'performance'])
        seen = []
        reason = '补充工作量统计文件'

        def fake(model, role, prompt, payload):
            seen.append(role)
            if role == 'Q':
                self.assertEqual('Q', app.get(self.rid)['workflow']['messages'][-1]['speaker'])
                self.assertEqual('performance', payload['attribute'])
                gap, = payload['gaps']
                self.assertEqual('missing_source', gap['kind'])
                self.assertEqual(['Details.java'], gap['requested_files'])
                self.assertIn('缺少工作次数来源', gap['reasons'])
                return {'action': 'replan', 'reason': reason}
            if role == 'P':
                dispatch, start = app.get(self.rid)['workflow']['messages'][-2:]
                self.assertEqual(('Q', 'P', 'P'), (dispatch['speaker'], dispatch['recipient'], start['speaker']))
                if not payload.get('feedback'):
                    return {'scenarios': [self.planned(payload['attribute'])]}
                self.assertEqual('performance', payload['attribute'])
                self.assertEqual(reason, payload['coordinator_direction'])
                gap, = payload['feedback']['gaps']
                return {'revisions': [{'task_id': gap['task_id'], 'focus_files': ['Details.java']}]}
            if role == 'A-TEST':
                return {'scenes': [self.scene(task) for task in payload['plan_tasks']]}
            if role == 'A-PERF' and 'previous_feedback' not in payload:
                return {'scenes': [self.scene(task, judgment='unknown', evidence_gaps=['缺少工作次数来源'],
                                              read_files=['Details.java', '../outside.java', 'Entry.java'])
                                   for task in payload['plan_tasks']]}
            if role == 'A-PERF':
                self.assertIn('Details.java', payload['source_context']['provided_files'])
                return {'scenes': [self.scene(task, 'Details.java') for task in payload['plan_tasks']]}
            self.assertEqual('B', role)
            self.assertEqual(['NO_FINDINGS', 'NO_FINDINGS'], [result['status'] for result in payload['attribute_results']])
            return {'recommendations': []}

        report = self.run_review(fake)
        self.assertEqual(['P', 'A-TEST', 'P', 'A-PERF', 'Q', 'P', 'A-PERF', 'B'], seen)
        self.assertEqual('COMPLETED', report['status'])
        job = report['workflow']['attributes']['performance']
        self.assertEqual(2, job['round'])
        self.assertEqual(['replan'], [event['action'] for event in job['history'] if 'action' in event])
        messages = report['workflow']['messages']
        self.assertEqual(list(range(1, len(messages) + 1)), [message['seq'] for message in messages])
        exchange = [(m['speaker'], m['recipient']) for m in messages
                    if m.get('attribute') == 'performance' and m['kind'] in ('dispatch', 'report')]
        self.assertEqual([('Q', 'P'), ('P', 'Q'), ('Q', 'A-PERF'), ('A-PERF', 'Q'),
                          ('Q', 'P'), ('P', 'Q'), ('Q', 'A-PERF'), ('A-PERF', 'Q')], exchange)
        decision, = [m for m in messages if m.get('attribute') == 'performance' and m['kind'] == 'decision'
                     and m.get('recipient')]
        self.assertEqual(('Q', 'P', 2), (decision['speaker'], decision['recipient'], decision['round']))
        self.assertIn(reason, decision['text'])
        self.assertEqual('B', messages[-2]['speaker'])
        self.assertEqual('Q', messages[-2]['recipient'])

    def test_q_retries_the_original_assessor_and_stops_at_the_round_limit(self):
        self.create(['testability'], max_rounds=3)
        seen = []

        def fake(model, role, prompt, payload):
            seen.append(role)
            if role == 'P':
                return {'scenarios': [self.planned('testability')]}
            if role == 'Q':
                self.assertEqual('conflicting_evidence', payload['gaps'][0]['kind'])
                return {'action': 'retry_assessment', 'reason': '对照现有证据核实冲突。'}
            if role == 'B':
                self.assertEqual('INCOMPLETE', payload['attribute_results'][0]['status'])
                self.assertIn('3 轮', payload['attribute_results'][0]['resolution'])
                return {'recommendations': []}
            if seen.count('A-TEST') > 1:
                self.assertEqual('对照现有证据核实冲突。', payload['coordinator_direction'])
                self.assertEqual('conflicting_evidence', payload['previous_feedback'][0]['kind'])
            return {'scenes': [self.scene(task, judgment='unknown', gap_kind='conflicting_evidence')
                               for task in payload['plan_tasks']]}

        report = self.run_review(fake)
        self.assertEqual(['P', 'A-TEST', 'Q', 'A-TEST', 'Q', 'A-TEST', 'B'], seen)
        self.assertEqual('PARTIAL', report['status'])
        self.assertEqual([], report['findings'])
        self.assertEqual('INCOMPLETE', report['workflow']['attributes']['testability']['status'])
        self.assertEqual('DONE', report['workflow']['advice']['status'])

    def test_timeout_stops_shared_provider_and_retry_reuses_completed_plan(self):
        self.create(['modifiability', 'testability'])
        seen = []

        def fail(model, role, prompt, payload):
            seen.append(role)
            if role == 'P':
                return {'scenarios': [self.planned(payload['attribute'])]}
            raise TimeoutError('模拟网络超时')

        report = self.run_review(fail)
        attrs = report['workflow']['attributes']
        self.assertEqual(['P', 'A-MOD', 'A-MOD'], seen)
        self.assertEqual('WAITING_INPUT', report['status'])
        self.assertEqual('timeout', attrs['modifiability']['error']['code'])
        self.assertEqual('ASSESS', attrs['modifiability']['phase'])
        self.assertEqual('QUEUED', attrs['testability']['status'])
        self.assertFalse(report['coverage_report']['layers']['review']['complete'])
        self.action('modifiability', 'retry')
        seen.clear()

        def resume(model, role, prompt, payload):
            seen.append(role)
            if role == 'P':
                self.assertEqual('testability', payload['attribute'])
                return {'scenarios': [self.planned('testability')]}
            if role == 'B':
                return {'recommendations': []}
            return {'scenes': [self.scene(task) for task in payload['plan_tasks']]}

        self.assertEqual('COMPLETED', self.run_review(resume)['status'])
        self.assertEqual(['A-MOD', 'P', 'A-TEST', 'B'], seen)

    def test_q_handles_bad_detector_reply_and_invalid_routing_output(self):
        self.create(['testability'])
        calls = []

        def fake(model, role, prompt, payload):
            calls.append(role)
            if role == 'P':
                return {'scenarios': [self.planned(payload['attribute'])]}
            if role == 'Q':
                self.assertEqual('invalid_response', payload['execution_error']['code'])
                self.assertEqual(['finish_partial', 'retry_assessment'], payload['allowed_actions'])
                return {'action': 'unbounded_loop'}
            if role == 'B':
                self.assertEqual('NO_FINDINGS', payload['attribute_results'][0]['status'])
                return {'recommendations': []}
            if calls.count('A-TEST') == 1:
                return {}
            self.assertIn('重新检查', payload['coordinator_direction'])
            return {'scenes': [self.scene(task) for task in payload['plan_tasks']]}

        report = self.run_review(fake)
        self.assertEqual(['P', 'A-TEST', 'Q', 'A-TEST', 'B'], calls)
        self.assertEqual('COMPLETED', report['status'])
        self.assertIsNone(report['workflow']['attributes']['testability'].get('error'))
        self.assertTrue(any(line['speaker'] == 'Q' and line['kind'] == 'error' and line.get('attribute') == 'testability'
                            for line in report['workflow']['messages']))

    def test_removed_execution_option_and_legacy_step_resume_with_static_evidence(self):
        self.create(['performance'], execute_cli=True, max_rounds=1)
        self.assertNotIn('execute_cli', app.get(self.rid))

        def interrupted(model, role, prompt, payload):
            if role == 'P':
                return {'scenarios': [self.planned('performance')]}
            self.assertEqual('A-PERF', role)
            self.assertIn('plan_tasks', payload)
            raise TimeoutError('模拟评估超时')

        report = self.run_review(interrupted)
        self.assertNotIn('cli_by_attribute', report)

        def restore_old_step(report):
            report['execute_cli'] = True
            legacy = {'origin': 'contract_execution', 'id': 'RUN301', 'file': 'runtime/contract-301.json'}
            report['workflow']['attributes']['performance'].update(
                phase='CLI', runtime={'status': 'executed', 'evidence': [legacy]})

        app.change(self.rid, restore_old_step)
        self.action('performance', 'retry')
        calls = []

        def static_only(model, role, prompt, payload):
            calls.append(role)
            if role == 'B':
                return {'recommendations': []}
            self.assertEqual('A-PERF', role)
            self.assertEqual({'Entry.java'}, {item['file'] for item in payload['evidence']})
            return {'scenes': [self.scene(task) for task in payload['plan_tasks']]}

        report = self.run_review(static_only)
        self.assertEqual(['A-PERF', 'B'], calls)
        self.assertEqual('COMPLETED', report['status'])
        self.assertEqual('ASSESS', report['workflow']['attributes']['performance']['phase'])
        self.assertEqual('executed', report['cli_by_attribute']['performance']['status'])

    def test_legacy_report_retains_manual_actions(self):
        self.create(['testability'], legacy=True)

        def fake(model, role, prompt, payload):
            if role == 'P':
                return {'scenarios': []}
            if role == 'B':
                self.assertEqual('ACCEPTED_INCOMPLETE', payload['attribute_results'][0]['status'])
                raise e.ModelFailure('quota_exhausted', '额度已用尽')
            self.fail('缺少 Java 取证范围时不能运行评估')

        report = self.run_review(fake)
        self.assertEqual('EVIDENCE_INSUFFICIENT', report['workflow']['attributes']['testability']['status'])
        self.action('testability', 'accept_incomplete')
        report = self.run_review(fake)
        self.assertEqual('WAITING_INPUT', report['status'])
        self.assertEqual('quota_exhausted', report['workflow']['advice']['error']['code'])
        self.action('advice', 'accept_incomplete')
        self.assertEqual('PARTIAL', app.get(self.rid)['status'])

    def test_invalid_advice_is_retried_once_without_restarting_the_review(self):
        for legacy, fixed_on_retry in ((False, True), (True, False)):
            with self.subTest(legacy=legacy):
                self.create(['testability'], legacy=legacy)
                calls = []

                def fake(model, role, prompt, payload):
                    if prompt == prompts.DESIGN:
                        calls.append('DESIGN')
                        snapshot = app.get(self.rid)
                        self.assertEqual('DESIGNING', snapshot['design_status'])
                        self.assertIn(snapshot['status'], ('COMPLETED', 'PARTIAL'))
                        finding, = payload['findings']
                        return {'nodes': [{'id': 'module'}], 'edges': [], 'migration': ['注入依赖'],
                                'tradeoffs': ['增加参数'], 'verification': ['核对返回值'],
                                'decisions': [{'finding_ids': [finding['id']], 'tactic_ids': ['TEST']}]}
                    if prompt == prompts.DESIGN_REVIEW:
                        calls.append(role)
                        return {'issues': []}
                    calls.append(role)
                    if role == 'P':
                        return {'scenarios': [self.planned('testability')]}
                    if role == 'A-TEST':
                        return {'scenes': [self.scene(task, judgment='risk') for task in payload['plan_tasks']]}
                    self.assertEqual('B', role)
                    finding, = payload['findings']
                    retry = calls.count('B') == 2
                    if retry:
                        self.assertEqual([finding['id']], payload['retry_feedback']['pending_finding_ids'])
                        self.assertTrue(any('verification' in reason for reason in payload['retry_feedback']['rejections']))
                    return {'recommendations': [{'finding_ids': [finding['id']], 'tactic_ids': ['TEST'],
                        'steps': ['注入依赖'], 'tradeoffs': ['增加构造参数'],
                        'verification': ['固定依赖并核对返回值'] if retry and fixed_on_retry else [{'type': '检查'}]}]}

                report = self.run_review(fake)
                self.assertEqual(['P', 'A-TEST', 'B', 'B', 'DESIGN', 'B_REVIEW'], calls)
                self.assertEqual('COMPLETED' if fixed_on_retry else 'PARTIAL', report['status'])
                self.assertEqual('DONE' if fixed_on_retry else 'SKIPPED', report['workflow']['advice']['status'])
                self.assertEqual(1, len(report['findings']))
                self.assertEqual('READY', report['design_status'])
                self.assertEqual('READY', report['proposals'][0]['status'])
                self.assertEqual(report['proposals'], self.run_review(fake)['proposals'])

    def test_call_budget_survives_worker_restart_and_can_be_raised(self):
        self.create(['testability'])

        def response(content):
            return io.BytesIO(json.dumps({'choices': [{'finish_reason': 'stop',
                'message': {'content': json.dumps(content)}}]}).encode())

        def fake(request, **options):
            sent = json.loads(json.loads(request.data)['messages'][1]['content'])
            if 'registry' in sent:
                return response({'scenarios': [self.planned('testability')]})
            if 'plan_tasks' in sent:
                return response({'scenes': [self.scene(task) for task in sent['plan_tasks']]})
            return response({'recommendations': []})

        with patch.dict(os.environ, {'API_KEY': 'test-key', 'PLANNER_MODEL': 'p', 'DETECTOR_MODEL': 'a',
                                      'ADVISOR_MODEL': 'b', 'API_STREAM': 'false', 'MAX_MODEL_CALLS': '1'}):
            with patch.object(e.urllib.request, 'urlopen', side_effect=fake) as send:
                app.pipeline(self.rid)
                report = app.get(self.rid)
                self.assertEqual('call_budget', report['workflow']['attributes']['testability']['error']['code'])
                self.assertEqual(1, send.call_count)
                self.action('testability', 'retry')
                app.pipeline(self.rid)
                self.assertEqual(1, send.call_count)
                self.action('testability', 'retry')
                os.environ['MAX_MODEL_CALLS'] = '3'
                app.pipeline(self.rid)
                self.assertEqual(3, send.call_count)
        report = app.get(self.rid)
        self.assertEqual('COMPLETED', report['status'])
        self.assertEqual(['P', 'A-TEST', 'B'], [log['role'] for log in report['calls']])

    def test_recovery_invalidates_old_worker_and_preserves_completed_step(self):
        self.create(['testability'])
        original = q.Coordinator(self.rid, app.get, app.change, app.DATA)

        def interrupted(report):
            report['workflow']['runner'] = original.runner
            original.start_step(report, 'scan')
            q.interrupt(report)

        app.change(self.rid, interrupted)
        with self.assertRaises(InterruptedError):
            original.write(lambda report: report.update(status='COMPLETED'))
        actual = app.get(self.rid)
        self.assertEqual('WAITING_INPUT', actual['status'])
        self.assertEqual('interrupted', actual['workflow']['scan']['error']['code'])
        self.action('scan', 'retry')
        self.assertEqual('UPLOADED', app.get(self.rid)['status'])

    def test_public_report_adds_six_tactic_examples_to_historical_reports(self):
        saved = {'recommendations': []}
        report = q.public_report(saved)
        self.assertEqual(e.ATTRS, [item['attribute'] for item in report['tactic_guide']])
        self.assertTrue(all(item['name'] and item['example'] for item in report['tactic_guide']))
        self.assertNotIn('tactic_guide', saved)

    def test_advice_application_descriptions_follow_selected_tactics(self):
        findings = [{'id': 'F1', 'attribute': 'usability'}]
        advice = {'finding_ids': ['F1'], 'tactic_ids': ['USE'], 'steps': ['更新状态提示'],
                  'tradeoffs': ['调整终态映射'], 'verification': ['核对失败提示']}
        result = roles.validate_advice({'findings': findings}, {'recommendations': [advice]}, findings)
        self.assertNotIn('applications', result['recommendations'][0])
        advice['applications'] = [
            {'tactic_id': 'SEC', 'description': '未选用的战术'},
            {'tactic_id': 'USE', 'description': ' 失败后显示实际的任务状态。 '},
            {'tactic_id': 'USE', 'description': '重复说明'},
            {'tactic_id': 'AVL', 'description': ' '},
        ]
        result = roles.validate_advice({'findings': findings}, {'recommendations': [advice]}, findings)
        self.assertEqual([{'tactic_id': 'USE', 'description': '失败后显示实际的任务状态。'}],
                         result['recommendations'][0]['applications'])

    def test_advice_separates_attributes_even_when_findings_share_a_path(self):
        findings = [{'id': 'F1', 'attribute': 'usability', 'same_path_id': 'P1'},
                    {'id': 'F2', 'attribute': 'availability', 'same_path_id': 'P1'}]
        fields = {'steps': ['调整处理分支'], 'tradeoffs': ['增加分支维护'], 'verification': ['复查失败终态']}
        mixed = dict(fields, finding_ids=['F1', 'F2'], tactic_ids=['USE', 'AVL'])
        foreign = dict(fields, finding_ids=['F1'], tactic_ids=['USE', 'AVL'])
        mismatched = dict(fields, attribute='availability', finding_ids=['F1'], tactic_ids=['USE'])
        report = {'findings': findings}
        result = roles.validate_advice(report, {'recommendations': [mixed, foreign, mismatched]}, findings)
        self.assertEqual([], result['recommendations'])
        self.assertEqual(['F1', 'F2'], result['unadvised_findings'])
        self.assertEqual(3, len(result['rejected_recommendations']))
        scoped = [dict(fields, finding_ids=['F1'], tactic_ids=['USE']),
                  dict(fields, finding_ids=['F2'], tactic_ids=['AVL'])]
        result = roles.validate_advice(report, {'recommendations': scoped}, findings)
        self.assertEqual(['usability', 'availability'], [item['attribute'] for item in result['recommendations']])
        self.assertEqual([], result['unadvised_findings'])
