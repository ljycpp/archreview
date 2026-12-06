import base64
from contextlib import contextmanager
import subprocess
import sys
import json
import os
import sqlite3
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

import engine as e
import prompts
import validation as v
import review_workflow as workflow

ROOT = Path(__file__).resolve().parents[1]
WEB_ROOT = ROOT / 'web'
DATA=Path(os.getenv('ARCHREVIEW_DATA',str(ROOT/'data'))).resolve(); DATA.mkdir(parents=True,exist_ok=True)
LOCK=threading.RLock()
def dispatch(kind, key, goal=''):
    args=[sys.executable, str(Path(__file__).resolve()), '--worker', kind, key]
    if goal: args.append(goal)
    subprocess.Popen(args, cwd=ROOT, creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))

def load_env():
    path=Path(os.getenv('ARCHREVIEW_CONFIG',str(ROOT/'.env')))
    if path.exists():
        for line in path.read_text(encoding='utf-8').splitlines():
            if '=' in line and not line.startswith('#'):
                k,v=line.split('=',1);os.environ[k.strip()]=v.strip()

CONFIG_KEYS=('API_BASE_URL','PLANNER_MODEL','DETECTOR_MODEL','ADVISOR_MODEL')

def public_config():
    with LOCK:
        load_env()
        return {'configured':bool(os.getenv('API_KEY')),
                'base_url':os.getenv('API_BASE_URL','https://api.vveai.com/v1'),
                'max_model_calls':os.getenv('MAX_MODEL_CALLS',str(e.DEFAULT_MODEL_CALLS)),
                'models':{r:os.getenv(r+'_MODEL','') for r in ('PLANNER','DETECTOR','ADVISOR')}}

def update_config(obj):
    with LOCK:
        load_env()
        values={k:os.getenv(k,'') for k in (*CONFIG_KEYS,'API_KEY')}
        for k in CONFIG_KEYS:
            if k in obj:
                value=obj[k]
                if not isinstance(value,str) or not value.strip() or len(value)>500 or any(c in value for c in ('\n','\r','\0')):
                    raise ValueError('配置值不能为空或包含换行')
                values[k]=value.strip()
        url=urlsplit(values['API_BASE_URL'])
        if url.scheme!='https' or not url.hostname or url.username or url.password or url.query or url.fragment:
            raise ValueError('API地址必须为不含账号、查询参数的HTTPS地址')
        key=obj.get('API_KEY','')
        if not isinstance(key,str) or len(key)>1000 or any(c in key for c in ('\n','\r','\0')):
            raise ValueError('密钥格式无效')
        if key.strip():values['API_KEY']=key.strip()
        if obj.get('clear_key') is True:values['API_KEY']=''
        if 'MAX_MODEL_CALLS' in obj:
            limit=obj['MAX_MODEL_CALLS']
            if type(limit) is not int or not 1 <= limit <= 200:
                raise ValueError('本轮模型调用上限须为 1 至 200 次')
            values['MAX_MODEL_CALLS']=str(limit)
        path=Path(os.getenv('ARCHREVIEW_CONFIG',str(ROOT/'.env')))
        lines=path.read_text(encoding='utf-8').splitlines() if path.exists() else []
        lines=[line for line in lines if line.split('=',1)[0].strip() not in values]
        lines.extend(k+'='+value for k,value in values.items())
        temporary=path.with_name(path.name+'.tmp')
        temporary.write_text('\n'.join(lines)+'\n',encoding='utf-8')
        os.replace(temporary,path)
        os.environ.update(values)
        return public_config()

@contextmanager
def db():
    c=sqlite3.connect(DATA/'reviews.sqlite',timeout=30)
    try:
        c.execute('CREATE TABLE IF NOT EXISTS objects (id TEXT PRIMARY KEY, value TEXT NOT NULL)')
        with c:
            yield c
    finally:
        c.close()

def save(obj):
    with db() as c: c.execute('INSERT OR REPLACE INTO objects VALUES (?,?)',(obj['id'],json.dumps(obj,ensure_ascii=False)))

def get(key):
    with db() as c: row=c.execute('SELECT value FROM objects WHERE id=?',(key,)).fetchone()
    if not row:raise KeyError('记录不存在')
    return json.loads(row[0])

def change(key,fn):
    # SQLite serializes cross-process updates; read-modify-write stays one transaction.
    with db() as c:
        c.execute('BEGIN IMMEDIATE')
        row=c.execute('SELECT value FROM objects WHERE id=?',(key,)).fetchone()
        if not row:raise KeyError(key)
        obj=json.loads(row[0]);fn(obj)
        c.execute('UPDATE objects SET value=? WHERE id=?',(json.dumps(obj,ensure_ascii=False),key))

def pipeline(key):
    load_env()
    generate = False

    def finish(report):
        nonlocal generate
        workflow.settle(report)
        if report['status'] in ('COMPLETED', 'PARTIAL') and not report.get('design_status'):
            if report['mode'] != 'tools_only' and design_findings(report):
                reserve_design(report)
                generate = True
            else:
                report['design_status'] = 'SKIPPED'

    workflow.Coordinator(key, get, change, DATA).run(finish)
    if generate:
        design(key, '')


def queue_review(key):
    try:
        dispatch('review', key)
    except OSError:
        change(key, lambda report: workflow.interrupt(report, 'worker_start')
               if report.get('status') == 'UPLOADED' else None)


def review_options(obj, baseline):
    mode = obj.get('mode', 'pa')
    scope = obj.get('scope_mode', 'auto')
    requested = obj.get('requested_attributes', [])
    goal = obj.get('goal', '')
    max_rounds = obj.get('max_rounds', workflow.DEFAULT_ROUNDS)
    if baseline:
        if 'mode' not in baseline:
            raise ValueError('基准记录不是审查报告')
        mode = 'pa' if baseline['mode'] == 'a_only' else baseline['mode']
        goal = baseline.get('goal', '')
        max_rounds = (baseline.get('workflow') or {}).get('max_rounds', max_rounds)
        if baseline.get('scope_mode') == 'all':
            scope = 'all'
        else:
            previous = ((baseline.get('review_scope') or {}).get('selected_attributes') or
                        (baseline.get('plan') or {}).get('selected_attributes') or baseline.get('requested_attributes', []))
            if previous:
                scope, requested = 'selected', previous
    if mode not in ('pa', 'tools_only'):
        raise ValueError('请选择 AI 架构审查或本地结构扫描')
    if type(max_rounds) is not int or not 1 <= max_rounds <= workflow.MAX_ROUNDS:
        raise ValueError(f'每个指标的评估轮数须为 1 至 {workflow.MAX_ROUNDS}')
    attrs = workflow.selected_attributes(mode, scope, requested)
    return {'mode': mode, 'scope_mode': scope, 'requested_attributes': attrs, 'goal': str(goal)[:4000],
            'workflow': workflow.new_workflow(attrs, max_rounds)}

def design_findings(report):
    conflicts = {fid for rec in report.get('recommendations', []) if rec.get('premise') == 'conflict'
                 for fid in rec.get('finding_ids', [])}
    findings = [item for item in report.get('findings', []) if item['id'] not in conflicts]
    valid = {'supported_static_risk', 'pattern_verified_not_runtime', 'static_candidate'}
    return findings if all(item.get('review_status') in valid for item in findings) else []


def reserve_design(report):
    if report['status'] not in ('COMPLETED', 'PARTIAL') or report.get('cancelled'):
        raise ValueError('审查未完成')
    if report.get('design_status') == 'DESIGNING':
        raise ValueError('架构方案正在生成')
    if report['mode'] == 'tools_only' or not design_findings(report):
        raise ValueError('没有经过校验且可用于方案的发现')
    report['design_status'] = 'DESIGNING'
    report.pop('design_error', None)
    if work := report.get('workflow'):
        workflow.speak(work, 'Q', '请根据审查结果拟定架构方案。', recipient='B')


def design_failed(report, message):
    if report.get('cancelled'):
        report['design_status'] = 'CANCELLED'
        return
    report.update(design_status='FAILED', design_error=message)
    if work := report.get('workflow'):
        workflow.speak(work, 'B', '目标架构生成异常。' + message, recipient='Q', kind='error')


def design(key,goal):
    try:
        load_env()
        r = get(key)
        model = e.Model(lambda log: change(key, lambda o: o.setdefault('calls', []).append(log)),
                        lambda: get(key).get('cancelled', False), calls=len(r.get('calls', [])))
        payload={'goal':goal or r['goal'],'findings':design_findings(r),
              'task_ledger':r.get('task_ledger',[]),'recommendations':r.get('recommendations',[]),'project':r.get('scan'),
              'evidence':r.get('evidence',[]),'tactics':e.TACTICS}
        if not payload['findings']:raise ValueError('没有经过校验的问题，不生成无依据改造方案')
        graph=model.call('B',prompts.DESIGN,payload)
        semantic={}
        for attempt in range(2):
            errors=v.proposal_errors(graph,payload['findings'])
            semantic=model.call('B_REVIEW',prompts.DESIGN_REVIEW,dict(payload,graph=graph))
            issues=semantic.get('issues')
            if not isinstance(issues,list):raise ValueError('架构复核输出缺少 issues')
            errors+=['语义复核: '+str(issue) for issue in issues]
            if not errors or attempt==1:break
            graph=model.call('B',prompts.DESIGN,dict(payload,previous=graph,errors=errors))
        def publish_design(report):
            if report.get('cancelled'):
                report['design_status'] = 'CANCELLED'
                return
            status = 'NEEDS_REVISION' if errors else 'READY'
            report.setdefault('proposals', []).append({'id': uuid.uuid4().hex, 'graph': graph, 'errors': errors,
                'semantic_review': semantic, 'status': status, 'note': '已完成结构检查和方案复核'})
            report['design_status'] = status
            if work := report.get('workflow'):
                message = '方案已提交，复核后仍需修订。' if errors else '方案已提交并通过复核。'
                workflow.speak(work, 'B', message, recipient='Q')

        change(key, publish_design)
    except Exception as exc:
        change(key, lambda report: design_failed(report, e.redact(str(exc))[:300]))

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def output(self,code,obj):
        data=json.dumps(obj,ensure_ascii=False).encode();self.send_response(code)
        self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(data)))
        self.end_headers();self.wfile.write(data)
    def do_GET(self):
        try:
            path=urlsplit(self.path).path
            if path=='/':
                data=(WEB_ROOT / 'web.html').read_bytes();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers();self.wfile.write(data);return
            if path=='/cover-mark.png':
                data=(WEB_ROOT / 'cover-mark.png').read_bytes();self.send_response(200);self.send_header('Content-Type','image/png');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data);return
            if path=='/review_controls.js':
                data=(WEB_ROOT / 'review_controls.js').read_bytes();self.send_response(200);self.send_header('Content-Type','text/javascript; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data);return
            if path=='/api/config':
                self.output(200,public_config());return
            if path=='/api/reviews':
                with db() as c: rows=c.execute("SELECT value FROM objects WHERE json_extract(value, '$.mode') IS NOT NULL ORDER BY rowid DESC LIMIT 200").fetchall()
                reviews=[json.loads(row[0]) for row in rows]
                self.output(200,[{k:o.get(k) for k in ('id','status','mode','goal','version_id','created_at','experiment','design_status')} for o in reviews if 'mode' in o]);return
            if path.startswith('/api/reviews/'):
                self.output(200,workflow.public_report(get(path.split('/')[3])));return
            self.output(404,{'error':'不存在'})
        except KeyError:self.output(404,{'error':'记录不存在'})
    def do_POST(self):
        try:
            # Local-only application. Reject browser cross-origin mutations.
            origin=self.headers.get('Origin')
            if origin and origin not in ('http://127.0.0.1:'+os.getenv('PORT','8088'),'http://localhost:'+os.getenv('PORT','8088')):raise ValueError('跨源请求被拒绝')
            length=int(self.headers.get('Content-Length','0'))
            if length>12*1024*1024:raise ValueError('请求过大')
            obj=json.loads(self.rfile.read(length));parts=self.path.split('/')
            if self.path=='/api/config':
                self.output(200,update_config(obj));return
            if self.path=='/api/projects':
                filename = obj.get('filename', '')
                if not isinstance(filename, str):
                    raise ValueError('上传文件名无效')
                filename = filename.replace('\\', '/').rsplit('/', 1)[-1].strip()
                if len(filename) > 255 or any(ord(char) < 32 for char in filename):
                    raise ValueError('上传文件名无效')
                key = uuid.uuid4().hex
                root = DATA / 'projects' / key
                root.mkdir(parents=True)
                digest, files = e.unpack(base64.b64decode(obj['zip'], validate=True), root)
                save({'id': key, 'sha256': digest, 'files': files, 'filename': filename})
                self.output(201, {'version_id': key})
                return
            if self.path=='/api/reviews':
                project=get(obj['version_id'])
                if 'files' not in project:raise ValueError('请选择已上传的项目')
                baseline_id=obj.get('baseline_review_id')
                baseline=get(baseline_id) if baseline_id else None
                options=review_options(obj,baseline)
                key=uuid.uuid4().hex
                save(dict(options,id=key,version_id=project['id'],project_filename=project.get('filename',''),
                          baseline_review_id=baseline_id,created_at=time.time(),
                          status='UPLOADED',events=[],calls=[],cancelled=False))
                queue_review(key);self.output(202,{'review_id':key});return
            if len(parts)==5 and parts[1:3]==['api','reviews']:
                key=parts[3];r=get(key)
                if parts[4]=='delete':
                    with db() as c:
                        c.execute('BEGIN IMMEDIATE')
                        row=c.execute('SELECT value FROM objects WHERE id=?',(key,)).fetchone()
                        if not row:raise KeyError('记录不存在')
                        latest=json.loads(row[0])
                        if 'mode' not in latest:raise ValueError('只能删除审查记录')
                        if latest.get('status') not in ('COMPLETED','PARTIAL','CANCELLED','FAILED') or latest.get('design_status')=='DESIGNING':
                            raise ValueError('任务仍在运行，请等待结束后删除')
                        c.execute('DELETE FROM objects WHERE id=?',(key,))
                    self.output(200,{'deleted':True});return
                if parts[4]=='cancel':
                    change(key,workflow.cancel);self.output(200,{'status':'CANCELLED'});return
                if parts[4]=='actions':
                    change(key,lambda o:workflow.apply_action(o,obj.get('target'),obj.get('action'),obj.get('revision')))
                    if get(key)['status']=='UPLOADED':queue_review(key)
                    self.output(202,{'review_id':key});return
                if parts[4]=='proposals':
                    change(key, reserve_design)
                    try:
                        dispatch('design',key,str(obj.get('goal',''))[:4000])
                    except OSError:
                        change(key, lambda report: design_failed(report, '目标架构后台任务未能启动'))
                        self.output(503, {'error': '目标架构后台任务未能启动'});return
                    self.output(202,{'review_id':key});return
                if parts[4]=='compare':
                    other=get(obj['other_review_id'])
                    def signature(f):return (f.get('attribute'),f.get('title'))
                    old={signature(f) for f in r.get('findings',[])};new={signature(f) for f in other.get('findings',[])}
                    self.output(200,{'disappeared_candidates':list(old-new),'retained':list(old&new),'new_candidates':list(new-old),'note':'对比按指标和问题标题匹配，修复结果以回归测试为准。'});return
            self.output(404,{'error':'不存在'})
        except workflow.ActionConflict as exc:self.output(409,{'error':str(exc)})
        except (ValueError,KeyError,TypeError) as exc:self.output(400,{'error':e.redact(str(exc))[:200]})
        except Exception:self.output(500,{'error':'服务器错误，请重试'})

if __name__=='__main__':
    load_env()
    if len(sys.argv)>1 and sys.argv[1]=='--worker':
        if sys.argv[2]=='review':pipeline(sys.argv[3])
        else:design(sys.argv[3],sys.argv[4] if len(sys.argv)>4 else '')
        sys.exit(0)
    with db() as c:
        placeholders=','.join('?' for _ in workflow.ACTIVE)
        active=[row[0] for row in c.execute(
            f"SELECT id FROM objects WHERE json_extract(value,'$.status') IN ({placeholders}) "
            "OR json_extract(value,'$.design_status')='DESIGNING'", tuple(workflow.ACTIVE))]
    def recover(report):
        if report.get('status') in workflow.ACTIVE:
            if report.get('workflow'):workflow.interrupt(report)
            else:report.update(status='PARTIAL',error='旧流程中断，已有结果仍可查看')
        if report.get('design_status') == 'DESIGNING':
            design_failed(report, '目标架构生成中断，可以重试')
    for key in active:change(key,recover)
    port=int(os.getenv('PORT','8088'))
    print(f'ArchReview http://127.0.0.1:{port} (local only)',flush=True)
    ThreadingHTTPServer(('127.0.0.1',port),Handler).serve_forever()
