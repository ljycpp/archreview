"""Versioned quality scenarios and conservative source checks. No uploaded code runs.

These rules describe source patterns, not a Java/JS compiler or runtime proof.
They never read evaluator files, expected labels, project names, or reference fixes.
"""
import hashlib
import re
import engine as e

VERSION = 'scenario-review-2'
CHECKS = [
    {'id':'MOD-01','attribute':'modifiability','title':'业务变化是否集中',
     'criterion':'分析同类业务类别变化在解析、校验、计算、输出和配置中的传播；关注独立同步维护与漏改影响，不限于重复数值。跨文件、条件分支或硬编码本身不是失败。',
     'methods':['policy_branch_scan','dependency_review'],'runtime_required':False},
    {'id':'TEST-01','attribute':'testability','title':'关键依赖与输入是否可控',
     'criterion':'关键业务日期应可通过日期参数或Clock控制，外部业务依赖应可替换。Clock不控制Thread.sleep或网络超时；固定等待参数本身不构成业务日期不可控。日志时间不自动判错。',
     'methods':['clock_input_scan','dependency_review'],'runtime_required':False},
    {'id':'AVL-01','attribute':'availability','title':'依赖失败是否能有界结束',
     'criterion':'外部调用等待应有界；若实现自动重试，须有总次数或总时间预算，耗尽后有可观察的失败结果。单次有界调用失败后直接返回是合法策略，不要求必须重试。人工取消不替代自动预算。无外部依赖时此场景可不适用。',
     'methods':['retry_path_scan','failure_state_review'],'runtime_required':True},
    {'id':'PERF-01','attribute':'performance','title':'计算、复制、访问与竞争成本是否有依据',
     'criterion':'按输入规模、执行次数、单次成本、累计成本检查重复计算、集合与字符串复制、对象分配、数据访问和资源竞争。调用成本未知须标明，不得仅按算法名称判断。静态复杂度与实测延迟分开。',
     'methods':['traversal_scan','pagination_review'],'runtime_required':True},
    {'id':'SEC-01','attribute':'security','title':'无效数据或未授权操作是否越过边界',
     'criterion':'输入验证与认证授权分别检查。按文档核对数值、枚举或结构边界，追踪无效数据是否进入业务状态。存在角色策略时再验证服务端执行，演示身份机制按项目要求判断。',
     'methods':['authorization_review','scope_check'],'runtime_required':False},
    {'id':'USE-01','attribute':'usability','title':'输入、结果与操作反馈是否可区分',
     'criterion':'CLI或界面应区分非法输入、合法空结果与执行失败，提供可操作反馈；有异步任务时，成功、失败、取消等接口终态应有对应页面反馈，不应停止轮询却仍显示处理中；普通表单检查失败后的反馈与输入保留。没有异步任务只是不适用终态子场景。',
     'methods':['terminal_feedback_scan','form_feedback_review'],'runtime_required':True},
]
FAMILIES={
 'modifiability':['change_propagation','dependency_boundaries','rule_locality'],
 'testability':['input_control','dependency_replacement','state_observation'],
 'availability':['failure_detection','bounded_wait','failure_recovery'],
 'performance':['repeated_computation','copy_and_allocation','data_access','resource_contention'],
 'security':['authentication','authorization','input_validation'],
 'usability':['invalid_input','empty_result','execution_failure','operation_feedback']}
for check in CHECKS:check['risk_families']=FAMILIES[check['attribute']]
BY_ID = {c['id']:c for c in CHECKS}


def masked(text):
    """Keep offsets and newlines while masking comments and quoted literals."""
    pattern = r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|`(?:\\.|[^`\\])*`'
    return re.sub(pattern, lambda m: ''.join('\n' if c=='\n' else ' ' for c in m[0]), text, flags=re.S)


def close_brace(code, start):
    depth=0
    for i in range(start,len(code)):
        if code[i]=='{':depth+=1
        elif code[i]=='}':
            depth-=1
            if depth==0:return i+1
    return len(code)


def methods(text, javascript=False):
    code=masked(text);result=[]
    pattern = (r'\b(?:async\s+)?function\s+(\w+)\s*\([^)]*\)\s*\{' if javascript else
        r'(?m)^\s*(?:(?:public|private|protected|static|final|synchronized|abstract)\s+)*(?:[\w.<>?,\[\]]+\s+)+(\w+)\s*\([^;{}]*\)\s*(?:throws\s+[\w., ]+)?\{')
    for match in re.finditer(pattern,code):
        if match[1] in ('if','for','while','switch','catch'):continue
        start=match.end()-1;end=close_brace(code,start)
        result.append({'name':match[1],'start':match.start(),'end':end,'body':text[start:end],
                       'code':code[start:end],'line':text.count('\n',0,match.start())+1})
    return result


def collect(root, files, evidence):
    texts={p:(root/p).read_text(encoding='utf-8',errors='replace') for p in files
           if p.endswith(('.java','.js','.ts','.html','.md','.py'))}
    signals=[]
    def signal(check,path,start,end,title,detail,kind='candidate',extra_refs=None):
        first=max(1,start);last=max(first,end)
        item={'id':f'E{len(evidence)+1}','file':path,'start':first,'end':last,
              'text':e.source(root,path,first,last),'origin':'scenario_rule','rule_version':VERSION}
        evidence.append(item)
        signals.append({'id':f'S{len(signals)+1}','check_id':check,'attribute':BY_ID[check]['attribute'],
            'title':title,'detail':detail,'kind':kind,'evidence_ids':[item['id']]+(extra_refs or [])})

    for path,text in texts.items():
        if path.endswith('.java'):
            blocks=methods(text)
            policy={}
            for block in blocks:
                # Numeric policies tied to a shared domain enum; authorization/state checks
                # and merely having several if-statements are not this rule.
                for enum in set(re.findall(r'\b(\w+\.(?:Kind|Type|Category|Tier))\.\w+',block['code'])):
                    if re.search(r'\?\s*\d+\s*:\s*\d+',block['code']):
                        policy.setdefault(enum,[]).append(block)
            for enum,group in policy.items():
                if len({b['name'] for b in group})>=2:
                    refs=[]
                    for b in group:
                        signal('MOD-01',path,b['line'],text.count('\n',0,b['end'])+1,
                            '同一分类的数值规则分布于多个业务方法',
                            f'{enum} 在 '+', '.join(x['name'] for x in group)+' 中分别决定数值分支；需评估新增同类规则的改动传播。')
                        refs+=signals[-1]['evidence_ids']
                    signals[-1]['related_evidence_ids']=refs
            for block in blocks:
                direct=re.search(r'\b(?:LocalDate|LocalDateTime|Instant|ZonedDateTime)\.now\s*\(\s*\)',block['code'])
                if direct and re.search(r'(?:Service|Manager|Policy|Calculator)',path) and not re.search(r'(?i)^(log|audit|main)',block['name']):
                    signal('TEST-01',path,block['line'],text.count('\n',0,block['end'])+1,
                        '业务方法直接读取不可参数化的系统时间',
                        f'{block["name"]} 调用无参数 now()；需核对其是否影响业务计算，以及是否存在外部可控替代路径。')
                for loop in re.finditer(r'\bwhile\s*\(([^\n{]+)\)\s*\{',block['code']):
                    end=close_brace(block['code'],loop.end()-1);body=block['body'][loop.start():end]
                    if not re.search(r'catch\s*\(',body) or not re.search(r'(?:retryable|retry|重试)',body,re.I):continue
                    budget=bool(re.search(r'(?i)(max.?retr|attempt|deadline|budget|elapsed|nanoTime|currentTimeMillis|timeout|retryCount)',body))
                    signal('AVL-01',path,block['line'],text.count('\n',0,block['end'])+1,
                        '重试路径需要核对自动终止预算',
                        f'{block["name"]} 的重试循环'+('含预算相关线索，需检查预算实际控制退出。' if budget else '仅发现活动/中断条件，未见循环内次数或总时间预算；需追踪调用者是否另有限时。'))
            if re.search(r'\bClock\s+\w+',masked(text)) and re.search(r'\.now\s*\(\s*\w+\s*\)',masked(text)):
                signal('TEST-01',path,1,min(100,len(text.splitlines())),
                       '存在可传入时间源的正向证据','需确认关键业务路径使用传入Clock，而非仅存在未使用字段。','positive')
        if path.endswith(('.html','.js','.ts')):
            for block in methods(text,True):
                body=block['body']
                if not re.search(r'\.status\b',body) or not re.search(r'(setTimeout|setInterval|poll|observe)',body):continue
                statuses=set(re.findall(r'["\'](QUEUED|RUNNING|SUCCEEDED|FAILED|CANCELLED)["\']',body))
                has_render=bool(re.search(r'(textContent|innerText|innerHTML)',body))
                if has_render:
                    missing={'SUCCEEDED','FAILED'}-statuses
                    signal('USE-01',path,block['line'],text.count('\n',0,block['end'])+1,
                        '轮询与终态显示路径核查',
                        f'{block["name"]} 同时处理状态、显示与轮询；'+
                        ('未显式处理 '+', '.join(sorted(missing))+'，需追踪辅助渲染函数，不能仅凭字符串缺失判错。' if missing else '含成功/失败分支，需核对是否实际显示结果和原因。'),
                        'candidate' if missing else 'positive')
    docs={p:t for p,t in texts.items() if p.endswith('.md')}
    scope=[]
    for p,text in docs.items():
        for n,line in enumerate(text.splitlines(),1):
            if re.search(r'教学|演示|原型|内存|持久化|教师|管理员|权限|角色|prototype|demo|in.memory',line,re.I):
                item={'id':f'E{len(evidence)+1}','file':p,'start':n,'end':n,
                    'text':e.source(root,p,n,n),'origin':'scope_document','rule_version':VERSION}
                evidence.append(item);scope.append({'evidence_id':item['id'],'file':p,'line':n,'text':line[:600]})
    return {'version':VERSION,'checks':CHECKS,'signals':signals,'scope_evidence':scope[:60],
            'limitations':['规则仅产生可追溯线索，不以命名/文件名匹配实验答案','无上传代码执行；无运行证据不能宣布整体质量合格']}


def batches(plan):
    """One attribute per call, so a file named for one attribute is not judged as its partner."""
    priority=[a for a in plan.get('priorities',[]) if a in e.ATTRS]
    selected=plan.get('selected_attributes',e.ATTRS)
    order=[a for a in dict.fromkeys(priority+e.ATTRS) if a in selected]
    return [[e.IDS[a]] for a in order]


def prepare_plan(plan, files):
    """Bound the planner's output to real files and registered methods."""
    tasks=plan.get('tasks',[])
    if not isinstance(tasks,list):tasks=[]
    result=[]
    for check in CHECKS:
        raw=next((t for t in tasks if isinstance(t,dict) and t.get('check_id')==check['id']),{})
        proposed=raw.get('method_ids',[])
        selected=[m for m in proposed if m in check['methods']] if isinstance(proposed,list) else []
        focus=raw.get('focus_files',plan.get('focus_files',[]))
        result.append({'check_id':check['id'],'method_ids':selected or check['methods'],
            'focus_files':[p for p in focus if p in files] if isinstance(focus,list) else [],
            'reason':str(raw.get('reason','注册基础检查，保留全部场景覆盖'))[:500]})
    return dict(plan,tasks=result,scenario_version=VERSION)


def check_result(items, checks, evidence):
    """Validate A's per-scenario answers; a claimed pass requires exact evidence."""
    known={x['id'] for x in evidence};result=[]
    for check in checks:
        raw=next((x for x in items if isinstance(x,dict) and x.get('check_id')==check['id']),{}) if isinstance(items,list) else {}
        refs=[x for x in raw.get('evidence_ids',[]) if x in known] if isinstance(raw.get('evidence_ids',[]),list) else []
        status=raw.get('status','unverified')
        if status not in ('met','not_met','not_applicable','unverified'):status='unverified'
        reason=raw.get('reason','未提供此项的完整检查结论')
        if status!='unverified' and (not refs or not isinstance(reason,str) or len(reason)<8):status='unverified'
        # A's claim of failure is not authoritative until the independent finding gate.
        if status in ('met','not_applicable'):
            source={x['id']:x for x in evidence}
            valid=False
            for cite in raw.get('citations',[]) if isinstance(raw.get('citations'),list) else []:
                if not isinstance(cite,dict):continue
                entry=source.get(cite.get('evidence_id'));quote=cite.get('quote');line=cite.get('line')
                if not entry or not isinstance(quote,str) or len(quote)<5:continue
                for row in entry['text'].splitlines():
                    number,sep,content=row.partition(': ')
                    if sep and number.isdigit() and int(number)==line and quote in content:valid=True
            if not valid:status='unverified'
        if status=='met':
            families=raw.get('coverage_families',[])
            if not isinstance(families,list) or not set(check['risk_families']).issubset({x for x in families if isinstance(x,str)}):status='unverified'
        if status=='not_met':status='unverified'
        if status=='met' and (check['runtime_required'] or not raw.get('coverage_families') or not raw.get('counterexamples_checked') or raw.get('unknowns')!=[]):status='unverified'
        result.append(dict(check,status=status,reason=reason,evidence_ids=refs,method='source_review',runtime_status='not_executed'))
    return result


def coverage(assessments, findings, focus, tasks=None):
    """Project tasks decide the attribute. The fixed scenario only reminds what the review should cover."""
    result=[]
    for check in CHECKS:
        answer=next((a for a in assessments if a['id']==check['id']),dict(check,status='unverified',reason='检查未完成',evidence_ids=[]))
        group=[t for t in (tasks or []) if t.get('attribute')==check['attribute'] and t.get('status')!='deferred']
        fs=[f for f in findings if f['attribute']==check['attribute']]
        defects=[f for f in fs if f.get('classification')!='quality_risk']
        risks=[f for f in fs if f.get('classification')=='quality_risk']
        if tasks is None:
            status='not_met' if defects else ('risk' if risks else answer['status'])
            note=answer.get('reason','')
        elif any(t.get('status')=='not_met' for t in group) or defects:
            status,note='not_met','存在明确违例'
        elif risks or any(t.get('judgment')=='risk' for t in group):
            status,note='risk','存在质量风险，不代表整个属性不合格'
        elif any(t.get('judgment')=='unknown' or t.get('status')=='unverified' or (t.get('evidence_prep') or {}).get('context_omitted') or (t.get('evidence_prep') or {}).get('omitted') or (t.get('evidence_prep') or {}).get('unknown') for t in group):
            status,note='unverified','证据不足或范围内尚未完成检查'
        elif group and all(t.get('status')=='not_applicable' or t.get('judgment')=='not_applicable' for t in group):
            status,note='not_applicable','具体场景不适用'
        elif group and all(t.get('status')=='met' or t.get('judgment')=='clear' for t in group):
            status,note='met','已完成任务的范围内未发现风险'
        else:
            status,note='unverified','任务结果尚未闭合'
        result.append({'attribute':check['attribute'],'status':status,'static_status':'reviewed' if answer.get('evidence_ids') or fs else 'incomplete',
            'is_focus':check['attribute'] in focus,'runtime_status':'not_executed','check_id':check['id'],
            'criterion':check['criterion'],'framework':check['criterion'],'note':note,'finding_ids':[f['id'] for f in fs],
            'scope':'固定场景只提示覆盖方向；属性结论来自项目任务'})
    return result


def filter_scope(findings, audit, evidence, scope, goal=''):
    """Require grounded policy rather than guessed production or ownership requirements."""
    byid={x['id']:x for x in evidence};kept=[]
    for f in findings:
        claim=f.get('title','')+' '+f.get('reason','')
        basis=f.get('requirement_basis',{})
        basis_refs=basis.get('evidence_ids',[]) if isinstance(basis,dict) else []
        basis_refs=basis_refs if isinstance(basis_refs,list) else []
        quote=basis.get('quote','') if isinstance(basis.get('quote',''),str) else ''
        docs=[byid[x] for x in basis_refs if x in byid and byid[x]['file'].endswith('.md') and len(quote)>=5 and quote in byid[x]['text']]
        goal_quote=basis.get('goal_quote','')
        valid_goal=isinstance(goal_quote,str) and len(goal_quote)>=8 and goal_quote in goal
        if basis.get('kind')=='document' and not docs:
            audit.append({'finding_id':f['id'],'status':'rejected','reason':'要求依据不是可核对的项目文档原文'});continue
        if basis.get('kind')=='goal' and not valid_goal:
            audit.append({'finding_id':f['id'],'status':'rejected','reason':'目标依据不是用户原始目标'});continue
        spec=BY_ID.get(f.get('scenario_id'))
        if not spec or spec['attribute']!=f['attribute']:
            audit.append({'finding_id':f['id'],'status':'rejected','reason':'缺少适用且属性一致的质量场景'});continue
        kept.append(f)
    return kept
