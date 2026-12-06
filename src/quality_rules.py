"""Narrow source proofs that complement, rather than simulate, runtime testing."""
import hashlib
import re
import engine as e
import scenarios as q


def facts(root, files, evidence, scan):
    texts={p:(root/p).read_text(encoding='utf-8',errors='replace') for p in files
           if p.endswith(('.java','.js','.ts','.html'))}
    byid={x['id']:x for x in evidence};result=[]

    def make(attr,title,reason,refs,key,basis=None):
        refs=list(dict.fromkeys(refs));citations=[]
        for ref in refs:
            item=byid[ref]
            for row in item['text'].splitlines():
                number,sep,content=row.partition(': ')
                if sep and number.isdigit() and re.search(r'now\(|\?|while|retry|sleep|remove\(|cancel\(|status|textContent|仅本人',content,re.I):
                    citations.append({'evidence_id':ref,'file':item['file'],'line':int(number),'quote':content.strip()})
        result.append({'id':'Q'+hashlib.sha256(key.encode()).hexdigest()[:10],'attribute':attr,
            'scenario_id':e.IDS[attr],'title':title,'reason':reason,'classification':'quality_risk',
            'status':'risk','severity':'medium','origin':'scenario_rule','review_status':'pattern_verified_not_runtime',
            'evidence_ids':refs,'citations':citations[:20],'fingerprint':hashlib.sha256(key.encode()).hexdigest(),
            'requirement_basis':basis or {'kind':'scenario','check_id':e.IDS[attr]},
            'expected_behavior':q.BY_ID[e.IDS[attr]]['criterion'],
            'observed_behavior':reason,'failure_scenario':title,
            'limitations':'有界词法与局部路径规则；不是完整AST或运行证明'})

    groups={}
    for signal in scan['signals']:
        if signal['kind']!='candidate':continue
        item=byid[signal['evidence_ids'][0]];path=item['file']
        if signal['check_id']=='MOD-01':
            enum=signal['detail'].split(' 在 ',1)[0]
            groups.setdefault(('modifiability',path,enum),[]).extend(signal['evidence_ids'])
        elif signal['check_id']=='TEST-01':
            # Clock controls a business date; it does not virtualize sleep/network timeouts.
            body='\n'.join(x.partition(': ')[2] for x in item['text'].splitlines())
            code=q.masked(body)
            if re.search(r'\b(?:LocalDate|LocalDateTime|Instant|ZonedDateTime)\.now\s*\(\s*\)',code):
                groups.setdefault(('testability',path,'business_clock'),[]).extend(signal['evidence_ids'])
        elif signal['check_id']=='AVL-01':
            snippet='\n'.join(x.partition(': ')[2] for x in item['text'].splitlines())
            code=q.masked(snippet)
            if not re.search(r'(?i)(attempt|deadline|budget|elapsed|nanoTime|currentTimeMillis|max.?retr|retryCount)|<|>|!=\s*0|\+\+|--',code):
                all_code='\n'.join(q.masked(t) for p,t in texts.items() if p.endswith('.java'))
                if not re.search(r'(?i)(orTimeout|cancelAfter|ScheduledExecutor|\.get\([^;\n]*TimeUnit|deadline)',all_code):
                    make('availability','可重试失败循环缺少自动结束预算',
                        f'{path} 的持续可重试错误路径会回到活动/中断循环，未见次数、截止时间或调用层定时终止；人工取消不等于自动预算。仅确认此静态路径。',
                        signal['evidence_ids'],'retry|'+path+'|'+str(item['start']))
    for (attr,path,key),refs in groups.items():
        title='同类数值规则分散在多个业务方法' if attr=='modifiability' else '业务日期直接依赖系统时间，无法从调用边界指定'
        reason=(f'{path} 中 {key} 决定的数值规则分布于至少两个方法；新增同类规则需同步检查这些核心分支。不是因出现if或未用框架而判错。'
            if attr=='modifiability' else f'{path} 的业务计算调用无参数now()。该调用未使用传入Clock或日期，固定日期边界无法由此调用边界直接控制；不把sleep或固定网络超时当成同类问题。')
        make(attr,title,reason,refs,attr+'|'+path+'|'+key)

    # A narrowly recognized polling path: false active() guard returns before any
    # success/failure rendering, after writing a fixed pending message.
    for path,text in texts.items():
        if not path.endswith(('.html','.js','.ts')):continue
        functions=q.methods(text,True);names={m['name']:m for m in functions}
        for function in functions:
            body=function['body']
            if re.search(r'["\'](?:SUCCEEDED|FAILED)["\']',body):continue
            for guard in re.finditer(r'if\s*\(\s*!\s*(\w+)\s*\(\s*(\w+)\s*\)\s*\)\s*return\s*;',body):
                active=names.get(guard[1]);obj=guard[2]
                if not active:continue
                active_body=active['body']
                states=set(re.findall(r'["\']([A-Z_]+)["\']',active_body))
                if states!={'QUEUED','RUNNING'} or not re.search(r'\.includes\([^)]*\.status\)',active_body):continue
                prefix=body[:guard.start()]
                if not re.search(r'\.textContent\s*=\s*["\'][^"\']+["\']',prefix):continue
                if re.search(r'\.textContent\s*=\s*(?:'+re.escape(obj)+r'\.|JSON\.stringify)',prefix):continue
                # Delegated renderers are unknown, so leave those to A instead of proof.
                if re.search(r'\b(?:render|display|showResult|showStatus)\w*\s*\(',prefix,re.I):continue
                refs=[]
                for block in (function,active):
                    item={'id':f'E{len(evidence)+1}','file':path,'start':block['line'],
                        'end':text.count('\n',0,block['end'])+1,'origin':'terminal_path_rule','rule_version':q.VERSION}
                    item['text']=e.source(root,path,item['start'],item['end']);evidence.append(item);byid[item['id']]=item;refs.append(item['id'])
                make('usability','成功和失败终态提前返回，未更新页面结果',
                    f'{path} 的 {function["name"]} 先写固定处理中信息，随后由 {guard[1]} 排除非QUEUED/RUNNING状态并返回，且该函数没有成功/失败状态的显示分支。需用浏览器确认实际交互。',
                    refs,'terminal|'+path+'|'+function['name'])

    # Direct route -> simple map removal, with an explicit ownership requirement.
    classes={}
    for path,text in texts.items():
        if path.endswith('.java'):
            decl=re.search(r'\bclass\s+(\w+)',q.masked(text))
            if decl:classes[decl[1]]=(path,text)
    for path,text in texts.items():
        if not path.endswith('.java'):continue
        code=q.masked(text)
        fields={name:typ for typ,name in re.findall(r'\b(?:private|public|protected)\s+(?:(?:static|final)\s+)*(\w+)\s+(\w+)\s*(?=[;=])',code)}
        for route in re.finditer(r'\bif\s*\(\s*\w+\.equals\("(/[^"\n]+)"\)[^\n{]*\)\s*\{',text):
            if code[route.start():route.start()+2]!='if':continue
            route_end=q.close_brace(code,route.end()-1);body=text[route.end():route_end-1];body_code=code[route.end():route_end-1]
            rules=[x for x in scan['scope_evidence'] if re.search(re.escape(route[1])+r'(?:\?|\s|\||`)',x['text']) and re.search(r'本人|自己|所有者|owner',x['text'],re.I)]
            if not rules:continue
            if re.search(r'\b(if|throw|assert)\b|authoriz|permission|require|owner\(|accessible',body_code,re.I):continue
            enclosing=next((m for m in q.methods(text) if m['start']<=route.start()<m['end']),None)
            if enclosing:
                preceding=code[enclosing['start']:route.start()]
                if re.search(r'authoriz|permission|verifyOwner|checkOwner|requireOwner|accessible',preceding,re.I):continue
            # An enclosing authorization block cannot be ignored.
            ancestors=[]
            for i,c in enumerate(code[:route.start()]):
                if c=='{':ancestors.append(i)
                elif c=='}' and ancestors:ancestors.pop()
            if any(re.search(r'\bif\s*\(',code[max(0,i-160):i]) for i in ancestors[-2:]):continue
            for call in re.finditer(r'\b(\w+)\.(cancel|delete|remove)\s*\(',body_code):
                target=classes.get(fields.get(call[1],''))
                if not target:continue
                target_path,target_text=target
                method=next((b for b in q.methods(target_text) if b['name']==call[2]),None)
                if not method:continue
                simple=method['code'].strip('{} \n\r\t')
                if not re.fullmatch(r'(?:return\s+)?\w+\.remove\(\s*\w+\s*\)(?:\s*!=\s*null)?\s*;',simple):continue
                refs=[rules[0]['evidence_id']]
                for f,start,end in [(path,text.count('\n',0,route.start())+1,text.count('\n',0,route_end)+1),
                                    (target_path,method['line'],target_text.count('\n',0,method['end'])+1)]:
                    item={'id':f'E{len(evidence)+1}','file':f,'start':start,'end':end,'text':e.source(root,f,start,end),
                        'origin':'direct_unauthorized_removal_rule','rule_version':q.VERSION}
                    evidence.append(item);byid[item['id']]=item;refs.append(item['id'])
                make('security','资源取消或删除路径未执行要求的归属校验',
                    f'{path} 的 {route[1]} 路由直接调用 {call[1]}.{call[2]}，目标方法仅按编号移除记录；该分支和识别到的外层条件均未校验资源归属，违反所引接口政策。',
                    refs,'authorization|'+path+'|'+route[1],{'kind':'document','check_id':'SEC-01','evidence_ids':[rules[0]['evidence_id']],'quote':rules[0]['text']})
    return result


def filter_mechanisms(findings, audit, evidence):
    """Citations are checked at the review gate. Wording and API names do not delete a finding."""
    return list(findings)


def merge(findings, patterns, evidence):
    """Replace duplicate descriptions of a proved root, leaving other roots intact."""
    lookup={x['id']:x for x in evidence};result=list(findings)
    mechanisms={'modifiability':r'规则|数值|类型|分支','testability':r'时间|日期|Clock|时钟',
        'availability':r'重试|retry','security':r'取消|删除|归属|cancel|delete',
        'usability':r'终态|成功|失败|SUCCEEDED|FAILED'}
    for pattern in patterns:
        regions=[lookup[x] for x in pattern['evidence_ids'] if x in lookup and not lookup[x]['file'].endswith('.md')]
        def same_root(f):
            if f['attribute']!=pattern['attribute']:return False
            if not re.search(mechanisms.get(f['attribute'],r'重复|循环|遍历'),f.get('title','')+' '+f.get('reason',''),re.I):return False
            return any(c.get('file')==r['file'] and r['start']<=c.get('line',0)<=r['end']
                for c in f.get('citations',[]) for r in regions)
        result=[f for f in result if not same_root(f)]+[pattern]
    return result
