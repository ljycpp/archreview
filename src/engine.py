import hashlib
import io
import json
import os
import re
import stat
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

ATTRS = ['modifiability', 'testability', 'availability', 'performance', 'security', 'usability']
DEFAULT_MODEL_CALLS = 24
IDS = dict(zip(ATTRS, ['MOD-01', 'TEST-01', 'AVL-01', 'PERF-01', 'SEC-01', 'USE-01']))
TACTICS = {
 'MOD': {'attribute':'modifiability','name':'重新分配职责、封装、限制依赖关系','precondition':'存在可确认的变更传播风险','tradeoff':'抽象与适配维护成本'},
 'TEST': {'attribute':'testability','name':'控制和观察系统状态、限制复杂性','precondition':'依赖阻碍隔离测试','tradeoff':'增加测试边界与替身维护'},
 'AVL': {'attribute':'availability','name':'异常处理、重试、柔性降级','precondition':'明确故障及业务允许状态','tradeoff':'延迟、资源与一致性影响'},
 'PERF': {'attribute':'performance','name':'减少计算开销、管理资源','precondition':'有重复工作或瓶颈证据','tradeoff':'批量、缓存与一致性成本'},
 'SEC': {'attribute':'security','name':'授权参与者、限制访问','precondition':'明确身份与资源权限边界','tradeoff':'授权规则维护与额外检查'},
 'USE': {'attribute':'usability','name':'取消、维护任务模型、维护系统模型','precondition':'明确任务状态与用户操作','tradeoff':'取消一致性与资源清理复杂度'}
}
# 应用示例根据《软件架构实践（原书第4版）》的对应章节编写。
# 示例用来解释战术。模型仍根据本轮发现与证据提出项目建议。
TACTIC_EXAMPLES = {
    'MOD': '将分散的业务规则集中到一个模块，其他模块通过接口使用，减少一项变更影响的范围。',
    'TEST': '通过接口传入时钟或外部依赖，使测试能固定输入并核对结果。',
    'AVL': '为可重试的故障设置次数上限，耗尽后按业务要求返回失败或降级结果。',
    'PERF': '将重复计算或数据访问合并，比较修改前后的耗时并核对结果。',
    'SEC': '在资源访问入口核对权限和资源归属，将操作限制在授权范围内。',
    'USE': '允许用户取消长任务，使页面提示与系统的实际任务状态一致。',
}
EXTS = {'.java','.json','.yaml','.yml','.xml','.md','.properties','.toml'}
EXCLUDED = {'evaluator-only','evaluation','node_modules','build','.git','__pycache__','runner','data','.venv'}

def redact(text):
    text = re.sub(r'sk-[A-Za-z0-9_-]{12,}', '[REDACTED]', text)
    return re.sub(r'(?im)((?:api[_-]?key|password|secret|token)\s*[:=]\s*)[^\s,;]+', r'\1[REDACTED]', text)

def unpack(blob, target):
    if len(blob) > 8 * 1024 * 1024: raise ValueError('ZIP 超过 8MB')
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        infos = z.infolist()
        if len(infos) > 1200 or sum(i.file_size for i in infos) > 20*1024*1024:
            raise ValueError('文件数或解压大小超过限制')
        retained = []
        for i in infos:
            p = PurePosixPath(i.filename.replace('\\','/'))
            if p.is_absolute() or '..' in p.parts or any(':' in s for s in p.parts):
                raise ValueError('不安全 ZIP 路径')
            if stat.S_ISLNK(i.external_attr >> 16): raise ValueError('不支持符号链接')
            if i.flag_bits & 1: raise ValueError('不支持加密 ZIP')
            if i.is_dir() or any(s in EXCLUDED for s in p.parts): continue
            if p.suffix.lower()=='.java' and i.file_size>300000:raise ValueError('Java文件过大，无法完整分析，请缩小项目范围')
            if p.name.startswith('.') or p.suffix.lower() not in EXTS or i.file_size > 300000: continue
            if any(s in p.name.lower() for s in ['credential','gold-findings','observed-results']): continue
            if p.as_posix() in retained: raise ValueError('重复文件路径')
            q = target.joinpath(*p.parts)
            q.parent.mkdir(parents=True, exist_ok=True)
            try:text=z.read(i).decode('utf-8-sig')
            except UnicodeDecodeError:raise ValueError('源码与配置文件须使用UTF-8编码，拒绝静默替换内容') from None
            q.write_text(text,encoding='utf-8')
            retained.append(p.as_posix())
        if not any(p.endswith('.java') for p in retained): raise ValueError('请上传包含Java源码的ZIP；仅配置、文档或其他语言不支持审查')
    return hashlib.sha256(blob).hexdigest(), retained

def source(root, path, start=1, end=100):
    q = (root/path).resolve()
    if not q.is_relative_to(root.resolve()) or any(s in EXCLUDED for s in Path(path).parts):
        raise ValueError('读取路径被拒绝')
    if q.name.startswith('.') or q.suffix not in (EXTS | {'.js','.html'}): raise ValueError('不支持读取')
    lines = redact(q.read_text(encoding='utf-8')).splitlines()
    start = max(1,int(start)); end = min(int(end), start+149)
    return '\n'.join(f'{i+1}: {v}' for i,v in enumerate(lines) if start <= i+1 <= end)

def scan(root):
    files = sorted(p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and p.suffix.lower() in EXTS)
    texts = {p:redact((root/p).read_text(encoding='utf-8')) for p in files}
    evidence=[]; candidates=[]
    def add(path, line, title, attr):
        eid=f'E{len(evidence)+1}'
        evidence.append({'id':eid,'file':path,'start':max(1,line-2),'end':min(line+12,len(texts[path].splitlines())),
                         'text':source(root,path,max(1,line-2),line+12),'origin':'heuristic','rule_version':'1'})
        candidates.append({'attribute':attr,'title':title,'evidence_ids':[eid], 'status':'risk'})
    for path,text in texts.items():
        lines=text.splitlines()
        for n,line in enumerate(lines,1):
            if re.search(r'new\s+\w*(Client|Gateway)\s*\(',line) and 'Service' in path:
                add(path,n,'业务内构造具体外部客户端，需核对替换与测试边界','modifiability')
            if re.search(r'(LocalDate\.now|System\.currentTimeMillis|datetime\.now)\(',line):
                add(path,n,'直接读取时间，需核对测试输入可控性','testability')
            if re.search(r'HttpClient\.newHttpClient\(',line):
                add(path,n,'默认客户端配置，需追踪调用级超时及异常处理','availability')
            if re.search(r'\b(for|while)\s*\(',line) and re.search(r'\.(count|find|query|send|fetch)\(', '\n'.join(lines[n-1:n+9])):
                add(path,n,'循环内数据/外部访问候选，需核对重复工作','performance')
            if re.search(r'\.(cancel|delete|remove)\(',line):
                add(path,n,'资源修改操作，需核对认证与归属授权','security')
            if re.search(r'(cancel|取消)',line,re.I) and (path.endswith('.html') or path.endswith('.js')):
                add(path,n,'取消交互，需核对后台状态与界面一致性','usability')
    docs={p:text[:10000] for p,text in texts.items() if p.lower().endswith('.md')}
    return {'files':files,'project_documents':dict(list(docs.items())[:6]),'counts':{ext:sum(p.endswith(ext) for p in files) for ext in EXTS},
            'limitations':['仅启发式文本候选，尚非 Java AST/符号解析','未执行上传代码、运行或浏览器测试'],
            'evidence':evidence[:120], 'candidates':candidates[:120]}

def validate_findings(items, evidence):
    valid={e['id'] for e in evidence}; result=[]
    for f in items[:60] if isinstance(items,list) else []:
        if not isinstance(f,dict):
            continue
        refs=f.get('evidence_ids',[])
        if f.get('attribute') not in ATTRS or not isinstance(refs,list) or not all(isinstance(x,str) and x in valid for x in refs): continue
        if not (refs or f.get('citations') or f.get('behavior_checks')):continue
        raw_scenario=f.get('feedback_scenario_id')
        f={k:f.get(k) for k in ['attribute','scenario_id','task_ids','title','reason','severity','evidence_ids','citations','trigger','behavior','mechanism','impact','judgment','classification','performance_evidence','constraint_checks','expected_behavior','observed_behavior','inspection_object','runtime_evidence_ids','behavior_checks','count_claims']}
        if f['attribute']=='usability' and isinstance(raw_scenario,str):
            f['feedback_scenario_id']=raw_scenario
        f.update(id=f'F{len(result)+1}',status='risk',origin='model')
        result.append(f)
    return result

def validate_graph(graph):
    errors=[]; nodes=graph.get('nodes',[]); edges=graph.get('edges',[])
    ids=[n.get('id') for n in nodes]
    if not ids or any(not isinstance(x,str) or not x for x in ids) or len(ids)!=len(set(ids)):
        return ['节点为空或 ID 无效/重复']
    adjacency={i:[] for i in ids}
    for edge in edges:
        a,b=edge.get('from'),edge.get('to')
        if a not in adjacency or b not in adjacency: errors.append('无效边引用')
        else: adjacency[a].append(b)
    seen=set(); active=set()
    def visit(n):
        if n in active: return True
        if n in seen:return False
        seen.add(n);active.add(n)
        if any(visit(v) for v in adjacency[n]):return True
        active.remove(n);return False
    if any(visit(n) for n in ids):errors.append('目标依赖图存在循环；需结合边语义复核')
    return errors

def recover_complete_records(text):
    """Recover only complete records in top-level detector arrays; never repair claims."""
    decoder=json.JSONDecoder();result={};pos=text.find('{')+1
    if pos<=0:return None
    allowed={'task_results','findings','path_checks','additional_tasks','cost_analysis','change_propagation'}
    try:
        while pos<len(text):
            while pos<len(text) and text[pos] in ' \r\n\t,':pos+=1
            if text[pos:pos+1]=='}':break
            key,pos=decoder.raw_decode(text,pos)
            while pos<len(text) and text[pos].isspace():pos+=1
            if text[pos:pos+1]!=':':break
            pos+=1
            while pos<len(text) and text[pos].isspace():pos+=1
            if key in allowed and text[pos:pos+1]=='[':
                pos+=1;records=[]
                while pos<len(text):
                    while pos<len(text) and text[pos].isspace():pos+=1
                    if text[pos:pos+1]==']':pos+=1;break
                    value,pos=decoder.raw_decode(text,pos)
                    if isinstance(value,dict):records.append(value)
                    result[key]=records
                    while pos<len(text) and text[pos].isspace():pos+=1
                    if text[pos:pos+1]==',':pos+=1;continue
                    if text[pos:pos+1]==']':pos+=1;break
                    raise ValueError('invalid array delimiter')
                result[key]=records
            else:_,pos=decoder.raw_decode(text,pos)
    except (ValueError,IndexError):pass
    if not any(result.get(k) for k in ('task_results','findings','path_checks')):return None
    result['_protocol_warning']='模型JSON语法错误，仅保留顶层数组中完整解码的记录；其他项未恢复，需标记不完整'
    return result

def parse_model_object(content, role, review=False):
    if not isinstance(content,str) or not content.strip():
        raise ValueError('模型返回空内容或非文字内容')
    text=re.sub(r'^```(?:json)?\s*|\s*```$', '', content.strip())
    try:result=json.loads(text)
    except json.JSONDecodeError:
        recovered=recover_complete_records(text) if role=='A' and not review else None
        if recovered is None:raise
        return recovered
    # A bare task list is an unambiguous planner format, not a completed detection.
    if role=='P' and isinstance(result,list) and result and all(isinstance(x,dict) and x.get('attribute') and (x.get('question') or x.get('description')) for x in result):
        result={'tasks':result}
    if not isinstance(result,dict):raise ValueError('模型输出不是JSON对象')
    if review and (not isinstance(result.get('reviews'),list) or not isinstance(result.get('task_audits'),list)):
        raise ValueError('复核输出缺少reviews或task_audits数组')
    return result

class ModelFailure(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


class UpstreamRateLimit(ModelFailure):
    def __init__(self, message):
        super().__init__('rate_limit', message)


def provider_failure(status, error):
    fields = error if isinstance(error, dict) else {'message': error}
    detail = redact(' '.join(str(fields.get(k) or '') for k in ('code', 'type', 'message')).strip())[:250]
    marker = detail.lower()
    message = '模型接口' + (f' HTTP {status}' if status else '流式错误')
    if detail:
        message += '：' + detail
    quota = re.search(r'(insufficient|exhausted|exceeded|out of).{0,25}quota|quota.{0,25}(exceed|exhaust)', marker)
    if status == 402 or quota or any(word in marker for word in ('insufficient_balance', 'billing_hard_limit', 'credit balance', '额度不足', '额度用尽', '余额不足')):
        return ModelFailure('quota_exhausted', message)
    if status in (408, 504) or 'timeout' in marker:
        return ModelFailure('timeout', message)
    if status == 429 or 'rate_limit' in marker:
        return UpstreamRateLimit(message)
    if status in (401, 403, 404):
        return ModelFailure('configuration', message)
    if status is not None and status >= 500:
        return ModelFailure('upstream_error', message)
    return ModelFailure('request_rejected', message)


def read_chat_response(response, streaming, cancelled, log, started):
    if not streaming:return json.load(response)
    chunks=[];finish=None;done=False;request_id=None;usage=None
    for line in response:
        if cancelled():raise InterruptedError('任务已取消')
        if time.monotonic()-started>int(os.getenv('API_TOTAL_TIMEOUT','240')):
            raise TimeoutError('流式响应超过总时限')
        if not line.startswith(b'data:'):continue
        value=line[5:].strip()
        if not value:continue
        if value==b'[DONE]':done=True;break
        obj=json.loads(value)
        if obj.get('error'):raise provider_failure(None, obj['error'])
        if 'first_chunk_seconds' not in log:log['first_chunk_seconds']=round(time.monotonic()-started,3)
        request_id=obj.get('id') or request_id
        usage=obj.get('usage') or usage
        for choice in obj.get('choices',[]):
            if choice.get('index',0)!=0:continue
            content=choice.get('delta',{}).get('content')
            if isinstance(content,str):chunks.append(content)
            finish=choice.get('finish_reason') or finish
    log.update(stream_done=done,usage=usage,request_id=request_id)
    if not done or not finish:raise ModelFailure('connection_interrupted', '流式响应提前中断，未收到完整内容')
    return {'id':request_id,'usage':usage,'choices':[{'finish_reason':finish,'message':{'content':''.join(chunks)}}]}

class Model:
    def __init__(self, record, cancelled, *, calls=0, automatic_retries=True):
        self.record = record
        self.cancelled = cancelled
        self.calls = calls
        self.automatic_retries = automatic_retries

    def call(self, role, prompt, payload):
        retries=min(1,max(0,int(os.getenv('API_RATE_LIMIT_RETRIES','1')))) if self.automatic_retries else 0
        for attempt in range(retries+1):
            try:return self._call_once(role,prompt,payload,attempt)
            except UpstreamRateLimit:
                if attempt>=retries or self.calls>=int(os.getenv('MAX_MODEL_CALLS',str(DEFAULT_MODEL_CALLS))):raise
                delay=min(10,max(0,float(os.getenv('API_RATE_LIMIT_DELAY','5'))))
                until=time.monotonic()+delay
                while time.monotonic()<until:
                    if self.cancelled():raise InterruptedError('任务已取消')
                    time.sleep(min(0.2,max(0,until-time.monotonic())))
    def _call_once(self, role, prompt, payload, attempt=0):
        if self.cancelled(): raise InterruptedError('任务已取消')
        if self.calls>=int(os.getenv('MAX_MODEL_CALLS',str(DEFAULT_MODEL_CALLS))):
            raise ModelFailure('call_budget', '本轮审查的模型调用次数已达上限')
        transport_role='A' if role.startswith('A-') else role
        model=os.getenv({'Q':'PLANNER_MODEL','P':'PLANNER_MODEL','A':'DETECTOR_MODEL',
                         'B':'ADVISOR_MODEL','B_REVIEW':'DETECTOR_MODEL'}[transport_role],'')
        key=os.getenv('API_KEY','')
        if not key or not model:raise ModelFailure('configuration', f'{role} 模型或 API_KEY 未配置')
        base_url=os.getenv('API_BASE_URL','https://api.vveai.com/v1')
        body={'model':model,'messages':[{'role':'system','content':prompt},{'role':'user','content':json.dumps(payload,ensure_ascii=False)}],
              'max_tokens':4000 if role=='P' else (6000 if 'drafts' in payload else 4000),'temperature':0}
        if model.lower().startswith('qwen3.5-'):
            body['enable_thinking']=False
        elif urlsplit(base_url).hostname == 'api.deepseek.com' and model.lower().startswith('deepseek-'):
            # DeepSeek counts reasoning toward max_tokens. Reserve the budget for the structured reply.
            body['thinking']={'type':'disabled'}
        streaming=os.getenv('API_STREAM','true').lower() in ('1','true')
        if streaming:
            body['stream']=True
            body['stream_options']={'include_usage':True}
        req=urllib.request.Request(base_url.rstrip('/')+'/chat/completions',
            data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
        if os.getenv('API_JSON_MODE','').lower() in ('1','true'):
            body['response_format']={'type':'json_object'}
            req.data=json.dumps(body).encode()
        started=time.monotonic(); log={'role':role,'model':model,'cost':None,'cost_note':'未配置供应商计费规则','input_chars':len(json.dumps(payload,ensure_ascii=False)),'stream':streaming,'attempt':attempt+1,'retry':attempt>0}
        self.calls+=1
        try:
            with urllib.request.urlopen(req,timeout=int(os.getenv('API_TIMEOUT','90'))) as r: obj=read_chat_response(r,streaming,self.cancelled,log,started)
            if isinstance(obj,dict) and obj.get('error'):
                raise provider_failure(None, obj['error'])
            log['usage']=obj.get('usage');log['request_id']=obj.get('id')
            choice=obj['choices'][0]
            content=choice.get('message',{}).get('content')
            log['finish_reason']=choice.get('finish_reason')
            log['response_type']=type(content).__name__
            log['response_chars']=len(content) if isinstance(content,str) else 0
            log['response_preview']=redact(str(content))[:16000]
            log['response_tail']=redact(str(content))[-6000:]
            if choice.get('finish_reason') == 'length':
                raise ModelFailure('output_limit', '模型回复达到输出或上下文上限，结果不完整')
            if choice.get('finish_reason') not in (None,'stop'):
                raise ValueError('模型输出未正常结束，拒绝把截断结果当作完整报告')
            return parse_model_object(content,transport_role,'drafts' in payload)
        except urllib.error.HTTPError as exc:
            log['error']=f'HTTP {exc.code}'
            try:log['error_detail']=redact(exc.read(8192).decode('utf-8',errors='replace'))
            except Exception:log['error_detail']='无法读取错误正文'
            try: detail=json.loads(log['error_detail']).get('error',log['error_detail'])
            except (ValueError,AttributeError): detail=log['error_detail']
            log['provider_error_code']=detail.get('code') if isinstance(detail,dict) else None
            raise provider_failure(exc.code,detail) from None
        except Exception as exc:
            log['error']=type(exc).__name__;log['error_detail']=redact(str(exc))[:500];raise
        finally:
            log['seconds']=round(time.monotonic()-started,3);self.record(log)
