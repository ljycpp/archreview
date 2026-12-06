"""Q coordinates durable P → attribute assessor → B handoffs."""
import http.client
import time
import urllib.error
import uuid

import engine as e
import review_roles as roles
import scenarios
import taskflow
import validation as v


ACTIVE = {'UPLOADED', 'SCANNING', 'PLANNING', 'DETECTING', 'VALIDATING', 'ADVISING'}
NEEDS_INPUT = {'ERROR', 'EVIDENCE_INSUFFICIENT'}
COMPLETE = {'FINDINGS', 'NO_FINDINGS', 'NOT_APPLICABLE', 'ACCEPTED_INCOMPLETE'}
MODEL_BLOCKERS = {'configuration', 'quota_exhausted', 'call_budget'}
TRANSIENT_FAILURES = {'rate_limit', 'timeout', 'network', 'connection_interrupted', 'upstream_error'}
SHARED_FAILURES = MODEL_BLOCKERS | TRANSIENT_FAILURES
DEFAULT_ROUNDS = 2
MAX_ROUNDS = 5
ATTRIBUTE_NAMES = dict(zip(e.ATTRS, ('可修改性', '可测试性', '可用性', '性能', '防护性', '易用性')))
RESULT_NAMES = {'FINDINGS': '发现风险', 'NO_FINDINGS': '所查场景未发现风险',
                'NOT_APPLICABLE': '所查场景不适用', 'EVIDENCE_INSUFFICIENT': '还有场景未完成校验'}
ERROR_GUIDANCE = {
    'configuration': '检查模型与 API 设置，保存后重试。',
    'quota_exhausted': '补充供应商额度或切换到有额度的 API，再重试。',
    'call_budget': '在模型与 API 设置中提高本轮调用次数上限，再重试。',
    'rate_limit': '等待供应商限流解除后重试。',
    'timeout': '确认接口可用后重试。超时请求可能已经由供应商处理。',
    'network': '检查网络或代理后重试。',
    'connection_interrupted': '接口中途断开，连接恢复后重试。',
    'upstream_error': '等待模型服务恢复后重试。',
    'request_rejected': '核对接口地址、模型和服务商支持的请求参数。',
    'output_limit': '可重试当前步骤。如果再次截断，可以在模型设置中更换该步骤使用的模型。',
    'invalid_response': '可重试当前步骤，或调整对应模型后重试。',
    'local_error': '检查项目文件或本地运行环境后重试。',
    'interrupted': '任务已中断。重试会从当前步骤继续，已保存结果会保留。',
    'worker_start': '后台任务未能启动，可以重试当前步骤。',
}


class ActionConflict(ValueError):
    pass


def selected_attributes(mode, scope, requested):
    if not isinstance(requested, list) or any(attr not in e.ATTRS for attr in requested):
        raise ValueError('无效质量属性')
    if scope == 'all' or (mode == 'tools_only' and scope == 'auto'):
        return list(e.ATTRS)
    if scope != 'selected' or not requested:
        raise ValueError('请先选择本轮质量属性，或选择全部六项')
    return [attr for attr in e.ATTRS if attr in requested]


def new_workflow(attributes, max_rounds=DEFAULT_ROUNDS):
    return {'version': 2, 'coordinator': 'Q', 'revision': 0, 'runner': None, 'active': None,
            'max_rounds': max_rounds, 'messages': [],
            'scan': {'status': 'QUEUED', 'phase': 'SCAN', 'attempt': 0},
            'attributes': {attr: {'agent': roles.ASSESSORS[attr].name, 'status': 'QUEUED', 'phase': 'PLAN',
                                  'attempt': 0, 'round': 1, 'history': []} for attr in attributes},
            'advice': {'status': 'PENDING', 'phase': 'ADVICE', 'attempt': 0}}


def transition(report, status, message):
    report['status'] = status
    report.setdefault('events', []).append({'time': time.time(), 'status': status, 'message': message})


def automatic(workflow):
    return workflow.get('version', 1) >= 2


def speak(workflow, speaker, text, target=None, recipient=None, *, kind=None):
    if not automatic(workflow):
        return
    messages = workflow['messages']
    if kind is None:
        if recipient:
            kind = 'report' if recipient == 'Q' else 'dispatch'
        else:
            kind = 'status' if speaker == 'Q' else 'work'
    entry = {'seq': len(messages) + 1, 'time': time.time(), 'speaker': speaker,
             'kind': kind, 'text': e.redact(text)[:600]}
    if recipient:
        entry['recipient'] = recipient
    if target in workflow['attributes']:
        entry.update(attribute=target, round=workflow['attributes'][target]['round'])
    messages.append(entry)


def error_record(exc):
    if isinstance(exc, e.ModelFailure):
        code = exc.code
    elif isinstance(exc, TimeoutError) or isinstance(getattr(exc, 'reason', None), TimeoutError):
        code = 'timeout'
    elif isinstance(exc, (urllib.error.URLError, ConnectionError, http.client.HTTPException)):
        code = 'network'
    elif isinstance(exc, (ValueError, KeyError, TypeError, AttributeError, IndexError)):
        code = 'invalid_response'
    else:
        code = 'local_error'
    return {'code': code, 'message': e.redact(str(exc))[:260] or type(exc).__name__,
            'guidance': ERROR_GUIDANCE.get(code, ERROR_GUIDANCE['local_error'])}


def job_for(workflow, target):
    if target in ('scan', 'advice'):
        return workflow[target]
    if not isinstance(target, str) or target not in workflow['attributes']:
        raise ValueError('该指标不在本轮审查中')
    return workflow['attributes'][target]


def next_job(report):
    workflow = report['workflow']
    if workflow['scan']['status'] != 'DONE':
        return 'scan' if workflow['scan']['status'] == 'QUEUED' else None
    if report['mode'] == 'tools_only':
        return None
    if workflow.get('pause'):
        return None
    queued = [attr for attr, job in workflow['attributes'].items() if job['status'] == 'QUEUED']
    if queued:
        if not automatic(workflow):
            return queued[0]
        if workflow.get('resume_target') in queued:
            return workflow['resume_target']
        def priority(attr):
            job = workflow['attributes'][attr]
            return ((job.get('error') or {}).get('code') not in TRANSIENT_FAILURES, job['round'])
        return min(queued, key=priority)
    done = COMPLETE | {'INCOMPLETE'} if automatic(workflow) else COMPLETE
    if all(job['status'] in done for job in workflow['attributes'].values()):
        if workflow['advice']['status'] in ('PENDING', 'QUEUED'):
            return 'advice'
    return None


def interrupt(report, code='interrupted'):
    workflow = report['workflow']
    target = workflow.get('active') or next_job(report)
    if not target:
        settle(report)
        return
    job = job_for(workflow, target)
    job.update(status='ERROR', error={'code': code, 'message': ERROR_GUIDANCE[code],
                                      'guidance': ERROR_GUIDANCE[code]})
    if automatic(workflow):
        workflow['pause'] = {'target': target, 'code': code}
        speak(workflow, 'Q', ERROR_GUIDANCE[code], target, kind='error')
    workflow.update(runner=None, active=None, revision=workflow['revision'] + 1)
    transition(report, 'WAITING_INPUT', ERROR_GUIDANCE[code])


def cancel(report):
    report['cancelled'] = True
    if (workflow := report.get('workflow')) and report.get('status') in ACTIVE | {'WAITING_INPUT'}:
        jobs = [workflow['scan'], *workflow['attributes'].values(), workflow['advice']]
        for job in jobs:
            if job['status'] in ('QUEUED', 'RUNNING', 'PENDING'):
                job['status'] = 'CANCELLED'
        workflow.pop('pause', None)
        speak(workflow, 'Q', '已停止审查，当前结果已保存。', kind='decision')
        workflow.update(runner=None, active=None, revision=workflow['revision'] + 1)
    transition(report, 'CANCELLED', '操作者已取消审查，保留已有结果')


def apply_action(report, target, action, revision):
    workflow = report.get('workflow')
    if not workflow or report.get('status') != 'WAITING_INPUT' or workflow['runner']:
        raise ActionConflict('任务当前无法接受人工处置，请刷新报告')
    if type(revision) is not int or revision != workflow['revision']:
        raise ActionConflict('任务状态已变化，请刷新报告后再操作')
    job = job_for(workflow, target)
    status = job['status']
    if automatic(workflow):
        if action != 'retry' or status != 'ERROR' or (workflow.get('pause') or {}).get('target') != target:
            raise ActionConflict('Q 已自动处理该步骤。仅可恢复因外部故障暂停的任务。')
        workflow.pop('pause', None)
        workflow['resume_target'] = target
        speak(workflow, 'Q', '从暂停的步骤继续。', target, kind='decision')
    if action == 'retry' and status == 'ERROR':
        job['status'] = 'QUEUED'
    elif action == 'replan' and status == 'EVIDENCE_INSUFFICIENT' and target in workflow['attributes']:
        job.update(status='QUEUED', phase='PLAN', round=job['round'] + 1)
    elif action == 'accept_incomplete' and status in NEEDS_INPUT and target != 'scan':
        job['status'] = 'SKIPPED' if target == 'advice' else 'ACCEPTED_INCOMPLETE'
    else:
        raise ActionConflict('该操作与当前步骤的状态不匹配')
    entry = {'status': status, 'action': action, 'phase': job['phase'], 'time': time.time()}
    if job.get('error'):
        entry['error'] = job['error']
    if target in workflow['attributes']:
        job['history'].append(entry)
    workflow['revision'] += 1
    label = {'retry': '重试当前步骤', 'replan': '补充证据并重新评估', 'accept_incomplete': '保留未完成结果'}[action]
    transition(report, 'UPLOADED', 'Q 正在恢复执行' if automatic(workflow) else f'Q 已收到人工指令：{label}')
    publish(report)
    if next_job(report) is None:
        settle(report)


def unique_evidence(current, received):
    return list({item['id']: item for item in current + received}.values())


def publish(report):
    workflow = report['workflow']
    attributes = workflow['attributes']
    offline = report['mode'] == 'tools_only'
    ledger, findings, batches, drafts, audit = [], [], [], [], []
    for job in attributes.values():
        result = job.get('result')
        if result:
            ledger.extend(result['tasks'])
            findings.extend({k: value for k, value in item.items() if not k.startswith('same_path_')}
                            for item in result['findings'])
            drafts.extend(result['drafts'])
            audit.extend(result['audit'])
            batches.append(dict(result['batch'], tasks=result['tasks']))
        elif job.get('plan'):
            ledger.extend(job['plan']['tasks'])
    if offline:
        findings = report.get('findings', [])
    v.mark_same_paths(findings)
    coverage = scenarios.coverage([], findings, attributes, ledger)
    notes = {'QUEUED': '等待执行', 'RUNNING': '正在取证或评估', 'ERROR': '执行异常，等待人工处理',
             'EVIDENCE_INSUFFICIENT': '证据不足，等待人工补查或结束该项',
             'ACCEPTED_INCOMPLETE': '已保存当前结果'}
    if automatic(workflow):
        notes.update(ERROR='任务已暂停', INCOMPLETE='已保存当前结果',
                     SKIPPED='本轮未执行此指标')
    decisions = []
    for item in coverage:
        attr = item['attribute']
        job = attributes.get(attr)
        decisions.append({'attribute': attr, 'status': 'selected' if job else 'not_selected',
                          'reason': '本轮已选' if job else '本轮未选'})
        item['tasks'] = [task for task in ledger if task['attribute'] == attr]
        if not job:
            item.update(status='not_checked', note='本轮未选择此指标')
        elif offline:
            item.update(status='unverified', static_status='heuristic_only', note='仅本地结构扫描')
        else:
            if job['status'] in notes:
                item.update(status='unverified', note=notes[job['status']])
            elif job['status'] == 'NO_FINDINGS':
                item.update(status='met', note='已评估的场景内未发现风险')
            elif job['status'] == 'NOT_APPLICABLE':
                item.update(status='not_applicable', note='已评估的场景均不适用')
            item['workflow_status'] = job['status']
            if (runtime := job.get('runtime')) and runtime.get('status') == 'executed':
                item['runtime_status'] = 'executed'
    scope = {'mode': report.get('scope_mode', 'selected'), 'goal': report['goal'],
             'focus_attributes': list(attributes), 'selected_attributes': list(attributes),
             'baseline_attributes': list(e.ATTRS), 'attribute_decisions': decisions}
    plan = {'selected_attributes': list(attributes), 'attribute_decisions': decisions, 'tasks': ledger,
            'unassigned_requirements': [item for job in attributes.values()
                                        for item in (job.get('plan') or {}).get('unassigned_requirements', [])]}
    record = taskflow.coverage_report(plan, ledger)
    record.update(selected_attributes=list(attributes), unchecked_attributes=[attr for attr in e.ATTRS if attr not in attributes])
    if offline or any(job['status'] not in COMPLETE - {'ACCEPTED_INCOMPLETE'} for job in attributes.values()):
        record['complete'] = False
    cli = {attr: job['runtime'] for attr, job in attributes.items() if job.get('runtime')}
    pending_reasons = {item['finding_id']: item['reason'] for item in audit if item['status'] == 'pending'}
    report.update(coverage=coverage, task_ledger=ledger, findings=findings, draft_findings=drafts,
                  inspection_batches=batches, finding_reviews=audit, review_scope=scope, plan=plan,
                  coverage_report=record, attribute_coverage=taskflow.attribute_coverage(ledger),
                  pending_findings=[dict(item, pending_reason=pending_reasons[item['id']])
                                    for item in drafts if item['id'] in pending_reasons])
    if cli:
        report['cli_by_attribute'] = cli


def settle(report):
    workflow = report['workflow']
    jobs = [workflow['scan'], *workflow['attributes'].values(), workflow['advice']]
    workflow.update(runner=None, active=None, revision=workflow['revision'] + 1)
    if automatic(workflow):
        if workflow.get('pause'):
            transition(report, 'WAITING_INPUT', 'Q 已暂停任务，待外部条件恢复后可继续')
            return
        if workflow['scan']['status'] != 'DONE':
            speak(workflow, 'Q', '项目扫描未能完成，本轮审查已结束。', kind='error')
            transition(report, 'FAILED', '项目扫描未能完成')
            return
    elif any(job['status'] in NEEDS_INPUT for job in jobs):
        transition(report, 'WAITING_INPUT', 'Q 等待人工决定重试、补查或保留未完成结果')
        return
    partial = (report['mode'] == 'tools_only' or workflow['advice']['status'] == 'SKIPPED' or
               bool(report.get('unadvised_findings')) or
               any(job['status'] in ('ACCEPTED_INCOMPLETE', 'INCOMPLETE') for job in workflow['attributes'].values()))
    message = ('本地结构扫描已完成' if report['mode'] == 'tools_only' else
               '已汇总本轮结果，保留未完成项' if partial else '已汇总选定指标和建议')
    speak(workflow, 'Q', message + '。')
    transition(report, 'PARTIAL' if partial else 'COMPLETED', 'Q ' + message)


def public_report(report):
    result = dict(report, tactic_guide=[
        {'id': key, 'attribute': tactic['attribute'], 'name': tactic['name'],
         'example': e.TACTIC_EXAMPLES[key]}
        for key, tactic in e.TACTICS.items()
    ])
    workflow = report.get('workflow')
    if not workflow:
        return result
    fields = ('agent', 'status', 'phase', 'attempt', 'round', 'error', 'feedback', 'history', 'note')
    return dict(result, workflow={key: workflow[key] for key in
                                  ('version', 'coordinator', 'revision', 'active', 'max_rounds', 'messages', 'pause')
                                  if key in workflow} |
                {'scan': {key: value for key, value in workflow['scan'].items() if key in fields},
                 'advice': {key: value for key, value in workflow['advice'].items() if key in fields},
                 'attributes': {attr: {key: value for key, value in job.items() if key in fields}
                                for attr, job in workflow['attributes'].items()}})


class Coordinator:
    def __init__(self, key, get, change, data):
        self.key, self.get, self.change, self.data = key, get, change, data
        self.runner = uuid.uuid4().hex

    def read(self):
        return self.get(self.key)

    def write(self, update):
        def owned(report):
            if report.get('cancelled') or report['workflow']['runner'] != self.runner:
                raise InterruptedError('审查已停止或已移交')
            update(report)
        self.change(self.key, owned)

    def run(self, finish=settle):
        claimed = False

        def claim(report):
            nonlocal claimed
            if report.get('cancelled') or report.get('status') != 'UPLOADED':
                return
            workflow = report['workflow']
            if not workflow['runner']:
                workflow['runner'] = self.runner
                claimed = True

        self.change(self.key, claim)
        if not claimed:
            return
        try:
            while target := next_job(self.read()):
                self.write(lambda report: self.start_step(report, target))
                report = self.read()
                job = job_for(report['workflow'], target)
                try:
                    result = self.perform(report, target, job)
                    self.write(lambda latest: self.finish_step(latest, target, result))
                except InterruptedError:
                    return
                except Exception as exc:
                    error = error_record(exc)
                    self.write(lambda latest: self.fail_step(latest, target, error))
                    workflow = self.read()['workflow']
                    if workflow.get('pause') or (not automatic(workflow) and error['code'] in SHARED_FAILURES):
                        break
                    if error['code'] in TRANSIENT_FAILURES and job_for(workflow, target)['status'] == 'QUEUED':
                        time.sleep(1)
            self.write(finish)
        except InterruptedError:
            return

    def start_step(self, report, target):
        workflow = report['workflow']
        job = job_for(workflow, target)
        # A saved job from the previous workflow can resume using its existing plan.
        if job['phase'] == 'CLI':
            job['phase'] = 'ASSESS'
        phase = job['phase']
        if workflow.get('resume_target') == target:
            workflow.pop('resume_target')
        job.update(status='RUNNING', attempt=job['attempt'] + 1)
        job.pop('error', None)
        workflow['active'] = target
        label = ATTRIBUTE_NAMES.get(target)
        if phase == 'SCAN':
            speak(workflow, 'Q', '先扫描源码和文档。', kind='work')
        elif phase == 'PLAN':
            task = f'请补查「{label}」的证据。' if job.get('feedback') else f'请找出检查「{label}」需要的文件。'
            speak(workflow, 'Q', task, target, 'P')
            speak(workflow, 'P', '收到，正在查找相关文件。', target)
        elif phase == 'ASSESS':
            speak(workflow, 'Q', f'请检查「{label}」的场景，汇报结果。', target, job['agent'])
            speak(workflow, job['agent'], '收到，正在逐项核对源码。', target)
        elif phase == 'DECIDE':
            speak(workflow, 'Q', f'收到「{label}」的结果，我来决定下一步。', target, kind='work')
        else:
            speak(workflow, 'Q', '本轮评估结束，请根据结果整理建议。', recipient='B')
            speak(workflow, 'B', '收到，正在整理建议。')
        state, description = {'SCAN': ('SCANNING', '扫描项目'),
                              'PLAN': ('PLANNING', f'P 为 {job.get("agent")} 准备取证计划'),
                              'ASSESS': ('DETECTING', f'{job.get("agent")} 评估并校验本项证据'),
                              'DECIDE': ('VALIDATING', 'Q 根据评估回报决定下一步'),
                              'ADVICE': ('ADVISING', 'B 正在整理建议')}[phase]
        transition(report, state, description)

    def perform(self, report, target, job):
        if target == 'advice':
            return roles.advise(report, self.model(report, 'B', None))
        phase = job['phase']
        if phase == 'DECIDE':
            return self.decide(report, target, job)
        project = self.get(report['version_id'])
        root = self.data / 'projects' / project['id']
        if target == 'scan':
            return roles.scan_project(root)
        agent = 'P' if phase == 'PLAN' else job['agent']
        context = roles.Project(root, report, self.model(report, agent, target))
        if phase == 'PLAN':
            return roles.plan_attribute(context, target, job.get('plan'), job.get('feedback'), job.get('direction'))
        return roles.assess_attribute(context, roles.ASSESSORS[target], job['plan'],
                                      job.get('result'), job.get('feedback'), job.get('direction'))

    def decision_context(self, report, target, job):
        feedback = job.get('feedback') or {}
        paths = feedback.get('provided_files', [])
        unread = [item['file'] for item in report.get('project_scope', {}).get('catalog', [])
                  if item.get('readable') and item['file'].endswith('.java') and item['file'] not in paths]
        gaps = feedback.get('gaps', [])
        actions = ['finish_partial']
        if any(path.endswith('.java') for path in paths) or job.get('assessment_error'):
            actions.append('retry_assessment')
        if gaps and (unread or any(row['kind'] in ('missing_contract', 'unclear_scenario') for row in gaps)):
            actions.append('replan')
        return {'attribute': target, 'round': job['round'], 'max_rounds': report['workflow']['max_rounds'],
                'allowed_actions': actions, 'gaps': gaps, 'provided_files': paths, 'unread_java_files': unread[:40],
                'checked_findings': len((job.get('result') or {}).get('findings', [])),
                'execution_error': job.get('assessment_error')}

    def decide(self, report, target, job):
        context = self.decision_context(report, target, job)
        if len(context['allowed_actions']) == 1:
            return {'action': 'finish_partial', 'reason': '现有计划没有可重评的源码，也没有可补查的范围。'}
        answer = self.model(report, 'Q', target).call('Q', roles.COORDINATOR, context)
        action, reason = answer.get('action'), answer.get('reason')
        if action not in context['allowed_actions'] or not isinstance(reason, str) or not reason.strip():
            raise e.ModelFailure('invalid_response', 'Q 的分流回复缺少有效的动作或理由')
        return {'action': action, 'reason': e.redact(reason.strip())[:220]}

    def fallback_decision(self, report, target, job):
        context = self.decision_context(report, target, job)
        if 'replan' in context['allowed_actions'] and (
                'retry_assessment' not in context['allowed_actions'] or any(row['requested_files'] for row in context['gaps'])):
            return {'action': 'replan', 'reason': '按回传中可定位的取证缺口，请 P 补充材料。'}
        if 'retry_assessment' in context['allowed_actions']:
            return {'action': 'retry_assessment', 'reason': '请评估角色用已有证据重新检查未完成的场景。'}
        return {'action': 'finish_partial', 'reason': '暂时没有可用于下一步的取证方向。'}

    def model(self, report, agent, attribute):
        def record(log):
            def append(latest):
                latest.setdefault('calls', []).append(dict(log, agent=agent, attribute=attribute))
            self.write(append)

        def cancelled():
            latest = self.read()
            return latest.get('cancelled') or latest['workflow']['runner'] != self.runner

        return e.Model(record, cancelled, calls=len(report.get('calls', [])), automatic_retries=False)

    def finish_step(self, report, target, result):
        workflow = report['workflow']
        job = job_for(workflow, target)
        phase = job['phase']
        if phase == 'SCAN':
            project, candidates = result
            report.update(project)
            job['status'] = 'DONE'
            speak(workflow, 'Q', f'已扫描 {len(project["scan"]["files"])} 个文件。')
            if report['mode'] == 'tools_only':
                report['findings'] = [dict(item, id=f'F{index}', origin='heuristic',
                                          reason='本地结构扫描生成的文本候选，仍待验证')
                                      for index, item in enumerate((item for item in candidates if
                                                                  item['attribute'] in workflow['attributes']), 1)]
                for attr_job in workflow['attributes'].values():
                    attr_job['status'] = 'SCAN_ONLY'
                workflow['advice']['status'] = 'SKIPPED'
        elif phase == 'PLAN':
            job['plan'] = result
            job.update(status='QUEUED', phase='ASSESS')
            job.pop('phase_retries', None)
            files = {path for task in result['tasks'] for path in task.get('focus_files', [])}
            speak(workflow, 'P', f'已整理 {len(result["tasks"])} 个检查场景和 {len(files)} 个相关文件。', target, 'Q')
        elif phase == 'ASSESS':
            status = result['status']
            report['evidence'] = unique_evidence(report['evidence'], result.pop('evidence'))
            job.update(status=status, result=result)
            job['history'].append({'status': status, 'round': job['round'], 'phase': phase,
                                   'time': time.time(), 'gap_count': len(result['feedback']['gaps'])})
            if status == 'EVIDENCE_INSUFFICIENT':
                job['feedback'] = self.feedback(report, result['feedback'])
            else:
                job.pop('feedback', None)
            if automatic(workflow):
                job.pop('phase_retries', None)
                job.pop('assessment_error', None)
                gaps = len(result['feedback']['gaps'])
                summary = RESULT_NAMES[status] + f'。共检查 {len(result["tasks"])} 个场景，提交 {len(result["findings"])} 条发现。'
                if gaps:
                    summary += f'其中 {gaps} 个场景仍待确认。'
                speak(workflow, job['agent'], summary, target, 'Q')
                if status == 'EVIDENCE_INSUFFICIENT':
                    self.queue_decision(workflow, target, job)
                else:
                    speak(workflow, 'Q', '这项已确认。', target, kind='decision')
            transition(report, 'VALIDATING', f'Q 已收到 {job["agent"]} 的评估与证据校验结果')
        elif phase == 'DECIDE':
            self.apply_decision(workflow, target, job, result)
        else:
            report.update(result)
            missing = result['unadvised_findings']
            if missing:
                error = {
                    'code': 'invalid_response', 'message': 'B 未给出有效建议或前提说明：' + '、'.join(missing),
                    'guidance': ERROR_GUIDANCE['invalid_response'],
                }
                self.fail_step(report, target, error)
                return
            else:
                job['status'] = 'DONE'
                job.pop('retry_reason', None)
                speak(workflow, 'B', f'已完成建议整理，共 {len(result["recommendations"])} 条。', recipient='Q')
        workflow['active'] = None
        publish(report)

    def feedback(self, report, assessment):
        available = {item['file'] for item in report['project_scope']['catalog']
                     if item.get('readable') and item['file'].endswith('.java')}
        provided = set(assessment['provided_files'])
        gaps = []
        for row in assessment['gaps']:
            requested = [path for path in row['requested_files'] if path in available and path not in provided]
            gaps.append(dict(row, requested_files=requested,
                             kind='missing_source' if requested else row.get('kind', 'unresolved')))
        return {'gaps': gaps, 'provided_files': assessment['provided_files']}

    def queue_decision(self, workflow, target, job):
        if job['round'] < workflow['max_rounds']:
            job.update(status='QUEUED', phase='DECIDE')
        else:
            self.apply_decision(workflow, target, job, {'action': 'finish_partial',
                                'reason': f'已达到 {workflow["max_rounds"]} 轮评估上限。'})

    def apply_decision(self, workflow, target, job, decision):
        action, reason = decision['action'], decision['reason']
        job['history'].append({'phase': 'DECIDE', 'action': action, 'reason': reason,
                               'round': job['round'], 'time': time.time()})
        job.pop('phase_retries', None)
        if action == 'finish_partial':
            job.update(status='INCOMPLETE', note=reason)
            if job.get('assessment_error'):
                job['error'] = job['assessment_error']
            speak(workflow, 'Q', '我会保留当前证据和未完成项。' + reason, target, kind='decision')
            return
        job.update(status='QUEUED', phase='PLAN' if action == 'replan' else 'ASSESS',
                   round=job['round'] + 1, direction=reason)
        job.pop('error', None)
        recipient = 'P' if action == 'replan' else job['agent']
        choice = '请先补证。' if action == 'replan' else '请使用现有材料重评。'
        speak(workflow, 'Q', choice + reason, target, recipient, kind='decision')

    def fail_step(self, report, target, error):
        workflow = report['workflow']
        job = job_for(workflow, target)
        if error['code'] == 'invalid_response' and target == 'scan':
            error = dict(error, code='local_error', guidance=ERROR_GUIDANCE['local_error'])
        job.update(status='ERROR', error=error)
        workflow['active'] = None
        transition(report, report['status'], f'Q 收到执行异常：{error["message"]}')
        if automatic(workflow) or (target == 'advice' and error['code'] in ('invalid_response', 'output_limit')):
            self.handle_error(report, target, job, error)
        publish(report)

    def handle_error(self, report, target, job, error):
        workflow, phase, code = report['workflow'], job['phase'], error['code']
        actor = {'PLAN': 'P', 'ASSESS': job.get('agent'), 'ADVICE': 'B'}.get(phase)
        if actor:
            speak(workflow, actor, '本次执行未完成。' + error['message'], target, 'Q', kind='error')
        if code in MODEL_BLOCKERS:
            workflow['pause'] = {'target': target, 'code': code}
            speak(workflow, 'Q', '任务已暂停。' + error['guidance'], target, kind='decision')
            return
        if phase == 'DECIDE':
            speak(workflow, 'Q', '模型未能决定下一步，先按现有证据处理。', target, kind='error')
            self.apply_decision(workflow, target, job, self.fallback_decision(report, target, job))
            return
        retryable = code in TRANSIENT_FAILURES or (phase in ('PLAN', 'ADVICE') and code in ('invalid_response', 'output_limit'))
        room = phase != 'ASSESS' or job['round'] < workflow['max_rounds']
        if retryable and room and not job.get('phase_retries'):
            job.update(status='QUEUED', phase_retries=1)
            if phase == 'ASSESS':
                job['round'] += 1
            if phase == 'ADVICE' and code in ('invalid_response', 'output_limit'):
                job['retry_reason'] = error['message']
                speak(workflow, 'Q', '请按反馈再补写一次。', target, actor, kind='decision')
            else:
                speak(workflow, 'Q', '再试一次。', target, actor, kind='decision')
        elif code in TRANSIENT_FAILURES:
            workflow['pause'] = {'target': target, 'code': code}
            speak(workflow, 'Q', '重试仍失败，已保存进度并暂停。' + error['guidance'], target, kind='decision')
        elif phase == 'ASSESS' and code in ('invalid_response', 'output_limit', 'request_rejected'):
            job['assessment_error'] = error
            self.queue_decision(workflow, target, job)
        elif phase == 'SCAN':
            speak(workflow, 'Q', '项目扫描失败，已停止后续角色。' + error['message'], kind='error')
        else:
            job.update(status='SKIPPED' if target == 'advice' else 'INCOMPLETE', note=error['message'])
            speak(workflow, 'Q', '本项无法继续。我会保留已取得的材料和异常。', target, kind='decision')

