"""Planning, evidence collection and advice for the review coordinator."""
import copy
import json
from dataclasses import dataclass
from pathlib import Path

import engine as e
import java_analysis
import prompts
import quality_rules
import scenarios
import taskflow
import validation as v


def scan_project(root):
    scan = e.scan(root)
    files, evidence = scan['files'], scan['evidence']
    structural = v.structure(root, files)
    structural['java_ast'] = java_analysis.analyze(root, files)
    scenario_scan = scenarios.collect(root, files, evidence)
    requirements = taskflow.index_requirements(root, files, evidence)
    patterns = quality_rules.facts(root, files, evidence, scenario_scan)
    scenario_scan['verified_patterns'] = patterns
    documents = taskflow.project_pack(root, [path for path in files if path.endswith('.md')])
    evidence.extend(documents['files'])
    return {
        'scan': dict({k: value for k, value in scan.items() if k not in ('evidence', 'candidates')}, structure=structural),
        'evidence': evidence,
        'scenario_scan': scenario_scan,
        'project_scope': {'catalog': taskflow.reading_catalog(root, files, structural['java_ast']),
                          'omitted_documents': documents['omitted']},
        'requirement_index': requirements,
        'pattern_observations': v.repeated_traversal(root, files, evidence) + patterns,
    }, scan['candidates']


@dataclass
class Project:
    root: Path
    report: dict
    model: e.Model

    @property
    def files(self):
        return self.report['scan']['files']

    @property
    def structure(self):
        return self.report['scan']['structure']

    @property
    def documents(self):
        return [item for item in self.report['evidence']
                if item['file'].endswith('.md') and item.get('origin') == 'complete_file']

    @property
    def planning_evidence(self):
        return [item for item in self.report['evidence']
                if not item['id'].startswith('RUN') and
                (item.get('origin') != 'complete_file' or item['file'].endswith('.md'))]


COORDINATOR = prompts.COMMON + """
你是统领角色 Q。根据评估角色的回报和程序校验结果，只给当前属性决定下一步。
可读到缺少的源码、需要从文档重新定位契约或调整场景时，优先考虑 replan，请 P 补充计划。
材料已齐但评估漏答、引文格式错误、结论冲突或解析失败时，可选 retry_assessment，请原角色重评。
无法补齐或预计重评无进展时，选择 finish_partial，保留结果和缺口。
只从 allowed_actions 取值。不能改变证据校验结果、引入其他属性或把缺口判为没有问题。
reason 写给操作者看，用一句话描述依据和下一步。只输出 {"action":"动作","reason":"简短理由"}。
"""


REPLAN = prompts.COMMON + """
你是P，负责为同一质量属性补充取证计划。Q已经核对并整理本次待解决的证据缺口。
只修订输入中待处理的task_id，保留场景中已经明确的业务条件和原文契约。
对每个缺口说明还要查哪条路径、为何这有助于判断。优先考虑A点名但尚未阅读的文件，
也可根据目录和类型的引用关系定位其他文件。只选目录中有的Java文件，不能假设已阅读方法体。
无法定位时用reason说明缺什么，可以返回空文件列表。不要宣称缺口已经解决。
输出 {"revisions":[{"task_id":"已有任务ID","focus_files":["目录中的精确路径"],
"question":"待检查的具体问题","reason":"计划补齐的证据或目前的限制"}]}。
"""


def plan_attribute(project, attribute, previous=None, feedback=None, direction=None):
    scope = project.report['project_scope']
    catalog = scope['catalog']
    payload = {
        'attribute': attribute, 'goal': project.report['goal'], 'scope_mode': 'selected',
        'requested_attributes': [attribute], 'registry': {attribute: e.IDS[attribute]},
        'quality_framework': [scenarios.BY_ID[e.IDS[attribute]]],
        'project': {'catalog': catalog, 'documents': project.documents,
                    'omitted_documents': scope['omitted_documents']},
    }
    if feedback:
        answer = project.model.call('P', REPLAN, dict(payload, feedback=feedback, coordinator_direction=direction))
        return revise_plan(previous, answer, feedback, catalog)
    evidence = project.planning_evidence
    obligations, _ = taskflow.collect_obligations(evidence)
    payload['requirement_id_catalog'] = [item['id'] for item in obligations
                                         if not item.get('attribute') or item['attribute'] == attribute]
    answer = project.model.call('P', prompts.PLANNER + """
本次属性已由操作者固定在attribute。只为该属性规划，不重新选择或增加属性。
没有合适场景时可返回空scenarios，并说明缺少什么。无权读取目录以外的文件。
""", payload)
    if not isinstance(answer, dict) or not isinstance(answer.get('scenarios'), list):
        raise e.ModelFailure('invalid_response', 'P 的回复缺少场景数组')
    raw = dict(answer, scenarios=[item for item in answer['scenarios']
                                  if isinstance(item, dict) and item.get('attribute') == attribute]
               [:taskflow.BUDGETS['planner_tasks_per_attribute']])
    valid_files = {item['file'] for item in catalog if item.get('readable') and item['file'].endswith('.java')}
    for scene in raw['scenarios']:
        focus = scene.get('focus')
        scene['focus'] = [item for item in focus if isinstance(item, dict)
                          and isinstance(item.get('file'), str) and item['file'] in valid_files] if isinstance(focus, list) else []
    plan = taskflow.apply_scope(
        taskflow.plan(raw, project.files, evidence, project.report['goal'], project.structure,
                      project.root, scenario_mode=True),
        {'scope_mode': 'selected', 'requested_attributes': [attribute]})
    tasks = plan['tasks'] or [dict(taskflow.baseline_task(attribute, []), program_added=True)]
    plan['tasks'] = tasks
    base = e.ATTRS.index(attribute) * 100
    for index, task in enumerate(tasks, 1):
        task.update(task_id=f'T{base + index}', behavior_steps=ASSESSORS[attribute].steps)
        if task.get('applicability') == 'absent':
            task.pop('applicability')
    return {key: plan[key] for key in ('tasks', 'project_understanding', 'contracts', 'unassigned_requirements',
                                       'obligation_limits', 'fact_coverage')}


def revise_plan(previous, answer, feedback, catalog):
    if not isinstance(answer, dict) or not isinstance(answer.get('revisions'), list):
        raise e.ModelFailure('invalid_response', 'P 的回复缺少取证修订数组')
    available = {item['file'] for item in catalog if item.get('readable') and item['file'].endswith('.java')}
    plan = copy.deepcopy(previous)
    gaps = {gap['task_id']: gap for gap in feedback['gaps']}
    revisions = {row['task_id']: row for row in answer['revisions'] if isinstance(row, dict)
                 and isinstance(row.get('task_id'), str) and row['task_id'] in gaps}
    assigned = {task['task_id'] for task in plan['tasks']}
    runtime_gaps = [gap for tid, gap in gaps.items() if tid not in assigned]
    for task in plan['tasks']:
        task_id = task['task_id']
        if task_id not in gaps and not runtime_gaps:
            continue
        pertinent = ([gaps[task_id]] if task_id in gaps else []) + runtime_gaps
        named, requested = [], []
        for gap in pertinent:
            paths = revisions.get(gap['task_id'], {}).get('focus_files', [])
            if isinstance(paths, list):
                named.extend(path for path in paths if isinstance(path, str) and path in available)
            requested.extend(path for path in gap['requested_files'] if path in available)
        revision = revisions.get(task_id, {})
        old = task.get('focus_files') or []
        previous_reads = set(feedback['provided_files'])
        priority = [path for path in named + requested if path not in previous_reads]
        selected = list(dict.fromkeys(priority + named + requested + old))
        task['focus_files'] = selected[:taskflow.BUDGETS['focus_files_per_scenario']]
        task['replan_context'] = {key: e.redact(revision[key])[:500] for key in ('question', 'reason')
                                  if isinstance(revision.get(key), str)}
        if task.get('program_added') and task['replan_context'].get('question'):
            task['question'] = task['replan_context']['question']
    return plan


@dataclass(frozen=True)
class Assessor:
    attribute: str
    method: str
    steps: dict

    @property
    def name(self):
        return 'A-' + e.IDS[self.attribute].split('-')[0]

    def static_context(self, project, tasks, source_paths):
        java = [path for path in source_paths if path.endswith('.java')]
        if self.attribute == 'modifiability':
            inventory = []
            for task in tasks:
                found = taskflow.change_inventory(task, project.root, java)
                inventory.append({'task_id': task['task_id'], 'symbols': found['symbols'],
                                  'locations': [{key: value for key, value in item.items() if key != 'text'}
                                                for item in found['locations']], 'truncated': found['truncated']})
            return {'change_inventory': inventory}
        if self.attribute == 'testability':
            facts = project.structure.get('java_ast', {}).get('facts', [])
            return {'entry_and_call_locations': [{key: fact.get(key) for key in ('file', 'line', 'method', 'kind')}
                                                  for fact in facts if fact.get('file') in java and
                                                  fact.get('kind') in ('METHOD', 'METHOD_INVOCATION')][:80]}
        return {}


ASSESSORS = {
    'modifiability': Assessor('modifiability', '从一条业务规则定位每个独立的变更点。区分由统一定义派生的位置和必须同步修改的位置。',
                              {'change_points': '列出独立变更位置', 'propagation': '核对漏改的实际影响'}),
    'testability': Assessor('testability', '从现有调用或测试入口追到时间、随机、外部依赖和状态。',
                             {'control': '核对影响结果的输入是否可控制', 'observation': '核对现有入口能观察哪些结果'}),
    'availability': Assessor('availability', '从故障起点追到重试、放弃或补偿，再核对最终状态。区分单条失败和整批终止。',
                              taskflow.BEHAVIOR_STEPS['availability']),
    'performance': Assessor('performance', '确定业务所需的结果。按相同条件核对输入规模、执行次数、单次成本和实际消费路径。计数不等于耗时。',
                             taskflow.BEHAVIOR_STEPS['performance']),
    'security': Assessor('security', '核对输入或身份到业务动作的路径。区分授权、格式解析、数值边界和越界数据去向。',
                          {'validation': '定位边界校验或授权检查', 'effect': '定位输入或身份实际能够触发的业务动作'}),
    'usability': Assessor('usability', '成对核对需要区分的输入或业务状态。根据文档对照输出文本、通道、编号、顺序和退出码。',
                           taskflow.BEHAVIOR_STEPS['usability']),
}


def assess_attribute(project, assessor, plan, previous=None, feedback=None, direction=None):
    attribute = assessor.attribute
    tasks = copy.deepcopy(plan['tasks'])
    if previous and feedback:
        retry_ids = {gap['task_id'] for gap in feedback['gaps']}
        settled = [task for task in previous['tasks'] if task['task_id'] not in retry_ids]
        tasks = [task for task in tasks if task['task_id'] in retry_ids]
        prior_drafts = [item for item in previous['drafts'] if not retry_ids.intersection(item.get('task_ids', []))]
        prior_findings = [item for item in previous['findings'] if not retry_ids.intersection(item.get('task_ids', []))]
        prior_ids = {item['id'] for item in prior_drafts}
        prior_audit = [item for item in previous['audit'] if item['finding_id'] in prior_ids]
    else:
        settled, prior_drafts, prior_findings, prior_audit = [], [], [], []
    active = [task for task in tasks if task.get('applicability') != 'absent']
    visible, unread = taskflow.detection_view(project.root, project.files, active)
    source_paths = [item['file'] for item in visible]
    gaps, drafts, response = [], [], {}
    for task in active:
        focus = task.get('focus_files') or []
        blocking = [{'path': item['file'], 'reason': item['reason']} for item in unread if item['file'] in focus]
        if not any(path in source_paths and path.endswith('.java') for path in focus):
            blocking.append({'path': '', 'reason': '本场景缺少可读取的 Java 源文件'})
        task['evidence_prep'] = {'read': [{'path': path, 'line': 1} for path in focus if path in source_paths],
                                 'omitted': blocking, 'context_omitted': blocking}
    if active and any(path.endswith('.java') for path in source_paths):
        check = e.IDS[attribute]
        task_fields = ('task_id', 'attribute', 'question', 'scenario', 'expected_behavior', 'inspection_target',
                       'behavior_steps', 'completion_condition', 'replan_context')
        context = {
            'agent': assessor.name, 'attributes': [attribute], 'goal': project.report['goal'],
            'methods': {attribute: prompts.A_DECISION_TARGETS[attribute]},
            'assigned_checks': [scenarios.BY_ID[check]],
            'plan_tasks': [{key: task[key] for key in task_fields if key in task} |
                           {'decision_target': prompts.A_DECISION_TARGETS[attribute]} for task in active],
            'obligations': [{'task_id': task['task_id'], 'id': item['id'], 'quote': item['quote']}
                            for task in active for item in taskflow.obligation_list(task)],
            'expected_task_ids': [task['task_id'] for task in active],
            'project_understanding': plan['project_understanding'], 'contracts': plan['contracts'],
            'files': project.files, 'source_context': {'provided_files': source_paths, 'omitted_files': unread},
            'evidence': visible, **assessor.static_context(project, active, source_paths),
        }
        if direction:
            context['coordinator_direction'] = direction
        if feedback:
            context['previous_feedback'] = feedback['gaps']
        response = project.model.call(assessor.name, assessor_prompt(assessor), context)
        if not isinstance(response, dict) or not isinstance(response.get('scenes'), list):
            raise e.ModelFailure('invalid_response', '评估回复缺少场景数组')
    rows = {}
    for scene in response.get('scenes', []):
        if isinstance(scene, dict) and isinstance(scene.get('task_id'), str):
            rows.setdefault(scene['task_id'], []).append(scene)
    unique = dict(response, scenes=[items[0] for items in rows.values() if len(items) == 1])
    records, candidates = v.scene_records(unique, active, visible, require_steps=True)
    by_task = {record['task_id']: record for record in records}
    taskflow.bind_paths(tasks, taskflow.collect_paths({'task_results': records}), visible)
    taskflow.update(tasks, records, visible)
    ast = project.structure.get('java_ast', {})
    for task in active:
        record = by_task.get(task['task_id'])
        if record and record['judgment'] == 'clear' and (not ast.get('available') or ast.get('truncated')):
            task['unknowns'].append('Java AST 解析不完整，暂不能确认场景未发现风险')
    prefix = 'F-' + e.IDS[attribute].split('-')[0] + '-'
    base = 0
    if previous and feedback:
        base = max([0] + [int(item['id'].rsplit('-', 1)[1]) for item in previous['drafts']])
    for candidate in e.validate_findings(candidates, visible):
        candidate.update(id=prefix + str(base + len(drafts) + 1), scenario_id=e.IDS[attribute])
        drafts.append(candidate)
    for candidate in taskflow.promote(tasks, visible):
        if not any(candidate.get('obligation_id') == old.get('obligation_id') and
                   candidate.get('task_ids') == old.get('task_ids') for old in drafts):
            candidate.update(id=prefix + str(base + len(drafts) + 1))
            drafts.append(candidate)
    findings, audit = v.check_candidates(drafts, visible, tasks)
    taskflow.settle_program(tasks, visible)
    taskflow.linked_findings(findings, tasks, visible)
    referenced = {tid for item in findings for tid in item['task_ids']}
    for task in active:
        tid = task['task_id']
        scenes = rows.get(tid, [])
        scene = scenes[0] if len(scenes) == 1 else {}
        if task['status'] in ('met', 'not_applicable') and len(scenes) == 1 and not response.get('_protocol_warning'):
            continue
        if tid in referenced and not taskflow.critical_gap(task) and len(scenes) == 1 and not response.get('_protocol_warning'):
            if task['judgment'] == 'risk':
                task['status'] = 'risk'
            continue
        requested = scene.get('read_files') or response.get('read_files', [])
        requested = [path for path in requested if isinstance(path, str)] if isinstance(requested, list) else []
        reasons = list(task.get('unknowns') or [])
        reasons.extend(item['reason'] for item in task['evidence_prep']['omitted'])
        if len(scenes) != 1:
            reasons.append('此场景未返回唯一一条评估记录')
        if response.get('_protocol_warning'):
            reasons.append('模型回复只解析到部分记录')
        details = scene.get('evidence_gaps', [])
        if isinstance(details, list):
            reasons.extend(e.redact(item)[:300] for item in details if isinstance(item, str))
        kind = scene.get('gap_kind')
        if kind not in ('missing_source', 'missing_contract', 'conflicting_evidence', 'unclear_scenario', 'incomplete_reply'):
            kind = 'incomplete_reply' if len(scenes) != 1 or response.get('_protocol_warning') else 'unresolved'
        affected = {item['id'] for item in drafts if tid in item.get('task_ids', [])}
        flagged = [item['reason'] for item in audit if item['finding_id'] in affected and item['status'] in ('pending', 'rejected')]
        gaps.append({'task_id': tid, 'question': task['question'], 'reason': task.get('reason', ''),
                     'kind': kind, 'reasons': list(dict.fromkeys(reasons + flagged))[:10] or ['未达到证据校验要求'],
                     'requested_files': list(dict.fromkeys(requested))[:8]})
    if previous and gaps:
        open_tasks = {gap['task_id'] for gap in gaps}
        checked = {item['fingerprint'] for item in findings if item.get('fingerprint')}
        retained = [item for item in previous['findings']
                    if open_tasks.intersection(item['task_ids']) and item.get('fingerprint') not in checked]
        retained_ids = {item['id'] for item in retained}
        prior_findings.extend(retained)
        prior_drafts.extend(item for item in previous['drafts'] if item['id'] in retained_ids)
        prior_audit.extend(item for item in previous['audit'] if item['finding_id'] in retained_ids)
    tasks = settled + tasks
    findings = prior_findings + findings
    drafts = prior_drafts + drafts
    audit = prior_audit + audit
    status = ('EVIDENCE_INSUFFICIENT' if gaps or not tasks else 'FINDINGS' if findings
              else 'NOT_APPLICABLE' if all(task['status'] == 'not_applicable' for task in tasks)
              else 'NO_FINDINGS')
    return {'status': status, 'tasks': tasks, 'findings': findings, 'drafts': drafts, 'audit': audit,
            'evidence': visible, 'feedback': {'gaps': gaps, 'provided_files': source_paths},
            'batch': {'check_ids': [e.IDS[attribute]], 'response': response,
                      'project_scope': {'provided_files': list(dict.fromkeys(
                          ((previous or {}).get('batch', {}).get('project_scope', {}).get('provided_files') or []) +
                          source_paths)), 'omitted': unread}}}


def assessor_prompt(assessor):
    step_names = '、'.join(assessor.steps)
    first_step = next(iter(assessor.steps))
    return prompts.COMMON + f"""
你是 {assessor.name}，只评估 {assessor.attribute}。本角色的执行方法：{assessor.method}
按每个场景的 decision_target、behavior_steps 和完成条件评估。先对照契约，再追实际代码，最后核对反例。
未提供的文件不可当作已查阅。需要更多证据时，返回 unknown，并在 evidence_gaps 说明缺少的路径、
条件或契约，在 read_files 里列出依赖的精确 Java 路径，并交给 Q 决定如何继续。
无法完成判断时，使用 gap_kind 区分缺少源码、缺少契约、证据冲突、场景不明确或回复未完整。
收到 coordinator_direction 和 previous_feedback 时，继续核对其中的未完成场景，保持原指标和证据要求。
clear 只用于有源码支持且当前场景未发现问题的情况。not_applicable 要指明场景不适用的依据。
对每个 task_id 恰好输出一条场景。checks 中 step 使用这组英文键：{step_names}。每一步单独列一条检查，
observed 说明这一步观察到的实际行为，refs 按 [evidence.id, 行号] 引用支持该步骤的 Java 源码。
逐字复制 evidence 中的 id（包括 FULL: 前缀），行号为正文行首的整数。场景顶层的 refs 不能代替逐步引用。
给出 clear、risk、violation 或 not_applicable 时，所有步骤都需要各自的 Java 引用。缺少引用时用 unknown。
有文档义务时，在该场景的 path_checks 中按义务提供 obligation_id、requirement_quote、input_condition、
actual_result、expected_result、matches（布尔值）和 citations（evidence_id、line、该行精确 quote）。
只输出 {{"scenes":[{{"task_id":"输入ID","title":"主题","trigger":"触发条件","behavior":"实际行为",
"impact":"影响","reason":"判断理由","judgment":"risk|violation|clear|unknown|not_applicable",
"refs":[["原有证据ID",1]],"checks":[{{"step":"{first_step}","observed":"该步骤观察到的行为","refs":[["原有Java证据ID",1]]}}],
"gap_kind":"missing_source|missing_contract|conflicting_evidence|unclear_scenario|incomplete_reply",
"evidence_gaps":["待补证内容"],"read_files":["项目中的路径"]}}]}}。
性能填写 performance_evidence 中的 input_scale、execution_count、unit_cost、total_cost、avoidable_work、
impact_basis。只根据源码和文档说明可推导的行为和次数。运行结果与耗时须标为未验证。
"""


def advise(report, model):
    findings = report['findings']
    workflow = report['workflow']
    retry_reason = workflow['advice'].get('retry_reason')
    pending = set(report.get('unadvised_findings', []))
    targets = [f for f in findings if f['id'] in pending] if retry_reason and pending else findings
    attribute_results = [
        {'attribute': attr, 'status': job['status'], 'finding_ids': [f['id'] for f in findings if f['attribute'] == attr],
         'gaps': (job.get('feedback') or {}).get('gaps', []), 'error': job.get('error'), 'resolution': job.get('note')}
        for attr, job in workflow['attributes'].items()
    ]
    refs = {ref for f in targets for ref in f.get('evidence_ids', [])}
    refs.update(ref for task in report['task_ledger'] for ref in task.get('evidence_ids', []))
    payload = {'findings': targets, 'attribute_results': attribute_results, 'task_ledger': report['task_ledger'],
               'evidence': [item for item in report['evidence'] if item['id'] in refs], 'goal': report['goal'], 'tactics': e.TACTICS}
    if retry_reason:
        payload['retry_feedback'] = {
            'reason': retry_reason,
            'pending_finding_ids': [f['id'] for f in targets],
            'rejections': [item.get('rejection_reason') for item in report.get('rejected_recommendations', [])
                           if item.get('rejection_reason')],
        }
    answer = model.call('B', prompts.ADVISOR + """
attribute_results 包含操作者选定的全部属性。INCOMPLETE 表示 Q 保留了未完成项，需要在总结里保留缺口。
没有通过校验的问题时 recommendations 和 conflicts 为空，不得为无发现或证据不足的属性编写修复建议。
提供 retry_feedback 时，只为本次 findings 中的编号重新交付建议，优先使用简明的 verification 字符串数组。
可另给 summary，概述已完成的检查范围与仍待验证的内容。
""", payload)
    return validate_advice(report, answer, targets)


def validate_advice(report, answer, targets):
    if not isinstance(answer, dict) or not isinstance(answer.get('recommendations'), list):
        raise e.ModelFailure('invalid_response', 'B 的回复缺少建议数组')
    conflicts = answer.get('conflicts', [])
    items = answer['recommendations'] + [dict(item, premise='conflict') for item in conflicts
                                         if isinstance(item, dict)] if isinstance(conflicts, list) else answer['recommendations']
    valid, rejected = v.recommendations(items, targets)
    answered = {fid for item in valid for fid in item['finding_ids']}
    valid += [item for item in report.get('recommendations', [])
              if not answered.intersection(item['finding_ids'])]
    missing = [f['id'] for f in report['findings'] if not any(f['id'] in item['finding_ids'] for item in valid)]
    summary = answer.get('summary')
    return {'recommendations': valid, 'rejected_recommendations': rejected, 'unadvised_findings': missing,
            'advice_summary': e.redact(summary)[:1200] if isinstance(summary, str) else report.get('advice_summary', '')}
