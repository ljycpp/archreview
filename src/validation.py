"""Deterministic evidence gates and bounded structural summaries (not a Java AST)."""
import hashlib
import json
import re
import engine as e

def context_bundle(root, files, evidence, limit=60000):
    """Full numbered small files avoid misleading slices; truncation is explicit."""
    result=[]; size=0; complete=[]
    for path in sorted(files):
        if not path.endswith(('.java','.py','.js','.ts','.html','.vue')):continue
        lines=e.redact((root/path).read_text(encoding='utf-8')).splitlines()
        for start in range(1,len(lines)+1,120):
            text=e.source(root,path,start,min(start+119,len(lines)))
            if size+len(text)>limit:
                return {'evidence':result,'complete_files':complete,'truncated':True}
            item={'id':f'E{len(evidence)+1}','file':path,'start':start,'end':min(start+119,len(lines)),
                  'text':text,'origin':'source_context','rule_version':'2'}
            evidence.append(item);result.append(item);size+=len(text)
        complete.append(path)
    return {'evidence':result,'complete_files':complete,'truncated':False}

def structure(root,files):
    classes={};edges=[]; constructors=[]
    # Names from declarations and type references, limited to the uploaded project.
    for path in files:
        if not path.endswith('.java'):continue
        text=e.redact((root/path).read_text(encoding='utf-8'))
        code=re.sub(r'"(?:\\.|[^"\\])*"|/\*.*?\*/|//[^\n]*',' ',text,flags=re.S)
        decl=re.search(r'\b(?:class|interface|record)\s+(\w+)',code)
        if decl:classes[decl.group(1)]=(path,code)
    for name,(path,code) in classes.items():
        for target in classes:
            if target!=name and re.search(r'\b'+re.escape(target)+r'\b',code):
                edges.append({'from':name,'to':target,'file':path,'kind':'lexical_type_reference'})
        for match in re.finditer(r'\b'+re.escape(name)+r'\s*\(([^)]*)\)\s*\{',code):
            constructors.append({'class':name,'file':path,'parameters':match.group(1).strip()})
    errors=e.validate_graph({'nodes':[{'id':n} for n in classes],'edges':edges}) if classes else []
    return {'nodes':[{'id':n,'file':p} for n,(p,_) in classes.items()], 'edges':edges,
            'constructors':constructors,'cycle_signal':any('循环' in x for x in errors),
            'limitations':'词法类型引用图，不解析重载、继承语义或调用链；循环仅供复核，不自动判缺陷'}

def repeated_traversal(root,files,evidence):
    """Narrow, auditable rule: Java loop -> project field method -> collection count traversal.

    Does not infer runtime latency. Only resolves explicit field types in uploaded Java.
    """
    java={}
    for path in files:
        if path.endswith('.java'):
            text=(root/path).read_text(encoding='utf-8')
            declaration=re.search(r'\bclass\s+(\w+)',text)
            if declaration:java[declaration.group(1)]=(path,text)
    findings=[]
    for path,text in java.values():
        fields=dict((name,typ) for typ,name in re.findall(r'\b(?:private|protected|public)\s+(?:final\s+)?(\w+)\s+(\w+)\s*;',text))
        lines=text.splitlines()
        for index,line in enumerate(lines):
            if not re.search(r'^\s*for\s*\(',line):continue
            # Strictly single-statement loops; braced loops need a real parser.
            if '{' in line:continue
            statement='\n'.join(lines[index:index+4]).split(';',1)[0]
            for receiver,method in re.findall(r'\b(\w+)\.(\w+)\(',statement):
                target=java.get(fields.get(receiver,''))
                if not target:continue
                target_path,target_text=target
                match=re.search(r'\b(?:public|private|protected)\s+(?:synchronized\s+)?(?:final\s+)?\w+\s+'+re.escape(method)+r'\s*\([^)]*\)\s*\{([^{}]*)\}',target_text)
                if not match or not re.search(r'\.values\(\)\.stream\(\).*?\.count\(\)',match.group(1),re.S):continue
                refs=[]
                for f,start,end in [(path,index+1,index+4),(target_path,target_text[:match.start()].count('\n')+1,target_text[:match.end()].count('\n')+1)]:
                    item={'id':f'E{len(evidence)+1}','file':f,'start':start,'end':end,
                          'text':e.source(root,f,start,end),'origin':'explicit_type_traversal_rule','rule_version':'2'}
                    evidence.append(item);refs.append(item['id'])
                findings.append({'id':f'TPERF{len(findings)+1}','attribute':'performance','title':'循环逐项调用项目内集合遍历计数',
                  'reason':f'{path} 的循环调用显式类型 {fields[receiver]}.{method}，被调方法对集合执行遍历计数。仅证明重复遍历结构，实际延迟与可接受规模未验证。',
                  'severity':'medium','status':'risk','origin':'structural_rule','review_status':'pattern_verified_not_runtime',
                  'evidence_ids':refs,'fingerprint':hashlib.sha256((path+'|'+target_path+'|'+method).encode()).hexdigest()})
    return findings

def gate_reviews(drafts, decisions, evidence, tasks=None):
    """Only retain reviewed claims with exact quoted numbered source lines."""
    lookup={v['id']:v for v in evidence}; originals={v['id']:v for v in drafts}
    kept=[]; audit=[];seen=set()
    for decision in decisions if isinstance(decisions,list) else []:
        if not isinstance(decision,dict):continue
        fid=decision.get('finding_id')
        if fid not in originals or fid in seen:continue
        seen.add(fid); reason=decision.get('explanation','')
        if decision.get('verdict')!='supported' or decision.get('classification') not in ('defect','quality_risk'):
            audit.append({'finding_id':fid,'status':'rejected_or_uncertain','reason':reason});continue
        if not all(isinstance(decision.get(k),str) and len(decision[k].strip())>=5 for k in ['failure_scenario','expected_behavior','observed_behavior']):
            audit.append({'finding_id':fid,'status':'rejected','reason':'缺少具体失败场景或预期与实际行为对照'});continue
        citations=decision.get('citations',[]); valid=[]
        for cite in citations if isinstance(citations,list) else []:
            if not isinstance(cite,dict):continue
            item=lookup.get(cite.get('evidence_id'));quote=cite.get('quote');line=cite.get('line')
            if not item or not isinstance(quote,str) or len(quote.strip())<5 or not isinstance(line,int):continue
            for row in item['text'].splitlines():
                number,sep,content=row.partition(': ')
                if sep and number.isdigit() and int(number)==line and quote in content:
                    valid.append({'evidence_id':item['id'],'file':item['file'],'line':line,'quote':quote})
        if not valid:
            audit.append({'finding_id':fid,'status':'rejected','reason':'缺少可精确匹配的逐行代码引文'});continue
        f=dict(originals[fid])
        for field in ['title','reason']:
            if isinstance(decision.get(field),str) and decision[field].strip():f[field]=decision[field]
        f['citations']=valid;f['evidence_ids']=list(dict.fromkeys(c['evidence_id'] for c in valid))
        f['review_status']='supported_static_risk'
        f['classification']=decision.get('classification')
        f['scenario_id']=decision.get('scenario_id') or f.get('scenario_id') or e.IDS[f['attribute']]
        basis=decision.get('requirement_basis')
        f['requirement_basis']=basis if isinstance(basis,dict) else {'kind':'scenario','check_id':f['scenario_id']}
        f['failure_scenario']=decision['failure_scenario']
        f['expected_behavior']=decision['expected_behavior']
        f['observed_behavior']=decision['observed_behavior']
        if tasks is not None:
            import taskflow as tf
            confirmed,req,linked=tf.confirm_finding_links(decision,f,tasks)
            f['task_ids']=confirmed
            f['link_confirmed']=linked
            if req:
                basis=dict(f['requirement_basis']) if isinstance(f.get('requirement_basis'),dict) else {}
                basis['requirement_id']=req if linked else ''
                f['requirement_basis']=basis
                f['obligation_id']=req if linked else ''
        raw=f['attribute']+'|'+ '|'.join(sorted(c['file']+'|'+c['quote'].strip() for c in valid))
        f['fingerprint']=hashlib.sha256(raw.encode()).hexdigest()
        if not any(x['fingerprint']==f['fingerprint'] for x in kept):kept.append(f)
        audit.append({'finding_id':fid,'status':'supported','reason':reason})
    for fid in originals.keys()-seen:audit.append({'finding_id':fid,'status':'unreviewed','reason':'复核模型未返回此项'})
    return kept,audit

def behavior_checks(raw, evidence):
    from taskflow import exact_cites
    checks = []
    for item in raw[:12] if isinstance(raw, list) else []:
        if not isinstance(item, dict):
            continue
        step = item.get('step')
        observed = item.get('observed')
        refs = exact_cites(item.get('citations'), evidence)
        if isinstance(step, str) and isinstance(observed, str) and observed.strip() and any(
            cite['file'].endswith('.java') for cite in refs
        ):
            checks.append({'step': step, 'observed': observed[:500], 'citations': refs})
    return checks


def record_behavior_checks(tasks, results, evidence):
    records = {r.get('task_id'): r for r in results if isinstance(r, dict) and
               isinstance(r.get('task_id'), str)} if isinstance(results, list) else {}
    for task in tasks:
        required = task.get('behavior_steps')
        if not required:
            continue
        checked = behavior_checks(records.get(task['task_id'], {}).get('behavior_checks'), evidence)
        task['behavior_checks'] = [item for item in checked if item['step'] in required]
        missing = sorted(required.keys() - {item['step'] for item in checked})
        task['missing_behavior_steps'] = missing
        if missing and task.get('judgment') == 'clear':
            task.update(status='unverified', judgment='unknown')
            task['unknowns'] = list(dict.fromkeys(task.get('unknowns', []) + ['缺少实际路径：'+', '.join(missing)]))


def runtime_contract_citations(citations, sources, lines, observations=False):
    """Resolve an explicitly referenced CLI case's approved basis back to document lines."""
    linked = []
    for cite in citations:
        run = sources[cite['evidence_id']]
        if run.get('origin') != 'contract_execution':
            continue
        try:
            result=json.loads(run['text'].partition(': ')[2])
            if result.get('status') != ('observed' if observations else 'mismatch'):
                continue
            test = result.get('test', {})
        except (ValueError, AttributeError):
            continue
        review = test.get('expectation_review') or {}
        if not observations and review.get('verdict') not in ('accept','revise'):
            continue
        quotes = [entry['quote'] for entry in test.get('basis', []) if isinstance(entry,dict)
                  and isinstance(entry.get('quote'),str) and len(entry['quote']) >= 5]
        for (source_id, _), doc in lines.items():
            if not sources[source_id]['file'].endswith('.md'):
                continue
            for quote in quotes:
                if quote in doc['quote']:
                    ref = dict(doc, quote=quote)
                    if ref not in linked:
                        linked.append(ref)
        prefix=test.get('expected',{}).get('stdout_prefix','')
        state,*fields=prefix.split() if isinstance(prefix,str) and prefix.strip() else ['']
        names=[field.partition('=')[0] for field in fields if '=' in field]
        if quotes and state and names:
            pattern=r'(?<![\w-])'+re.escape(state)+r'\s+'+r'\s+'.join(re.escape(name)+r'=\S+' for name in names)
            templates=[doc for (source_id,_),doc in lines.items()
                       if sources[source_id]['file'].endswith('.md') and re.search(pattern,doc['quote'])]
            if len(templates)==1 and templates[0] not in linked:
                linked.append(templates[0])
    return linked


def input_boundary_mismatch(result):
    test=result['test']
    claims=test.get('preconditions',[])
    if (result['status']!='mismatch' or test.get('intent')!='input_validation' or
        test.get('expectation_review',{}).get('verdict') not in ('accept','revise') or not claims):
        return {}
    if result['actual'].get('exit_code')!=0 or not result['actual'].get('stdout','').strip():
        return {}
    if not any(claim.get('op') in ('lt','gt') for claim in claims):
        return {}
    return {'args':test['args'],'constraints':claims,'expected':test['expected'],
            'actual':result['actual'],'differences':result['mismatches']}


def input_boundary_tasks(evidence):
    from taskflow import baseline_task
    tasks={}
    for item in evidence:
        facts=item.get('input_boundary')
        if not facts:
            continue
        key=tuple((c['arg'],c.get('field_index'),c['measure'],c['op'],c['bound'],c['quote'])
                  for c in facts['constraints'])
        if key not in tasks:
            task=baseline_task('security',[])
            task.update(task_id='INPUT-'+item['id'],question='定位此范围外输入的缺失校验和实际业务去向',
                        scenario='已经复现的数值输入边界差异',expected_behavior='按文档拒绝超出边界的输入',
                        completion_condition='逐条引用边界校验代码和实测结果；认证范围独立回答',
                        task_source='runtime',input_run_ids=[])
            tasks[key]=task
        tasks[key]['input_run_ids'].append(item['id'])
    return list(tasks.values())


def measured_scale_series(evidence):
    series={}
    for item in evidence:
        if item.get('origin')!='contract_execution':
            continue
        run=json.loads(item['text'].partition(': ')[2])
        test=run['test']
        field=test.get('metric_field')
        size=test.get('input_scale')
        count=run.get('output_counts',{}).get(field) if isinstance(field,str) else None
        if run['status']=='observed' and run['actual']['exit_code']==0 and type(size) is int and count is not None:
            series.setdefault(field,[]).append({'run_id':item['id'],'size':size,'count':count,
                                                'basis':test.get('basis',[])})
    return {field:sorted(rows,key=lambda row:row['size']) for field,rows in series.items() if len(rows)>=2}


def feedback_cases(evidence):
    cases={}
    for item in evidence:
        if item.get('origin')!='contract_execution':
            continue
        if item.get('input_boundary'):
            continue
        run=json.loads(item['text'].partition(': ')[2])
        test=run['test']
        if run['status']=='mismatch' and test.get('expectation_review',{}).get('verdict') in ('accept','revise'):
            cases[item['id']]={'args':test['args'],'purpose':test.get('purpose',''),'expected':test['expected'],
                               'actual':run['actual'],'differences':run['mismatches'],'basis':test.get('basis',[])}
    return cases


def runtime_observation_gaps(evidence, tasks, results, findings):
    """Keep observed failures and unreduced replay work visible when A omits them."""
    explained={(f['attribute'],r['evidence_id']) for f in findings for r in f['citations']}
    gaps={}
    for item in evidence:
        if item.get('origin')!='contract_execution':
            continue
        if item.get('recovery_clauses') and ('availability',item['id']) not in explained:
            gaps.setdefault('availability',[]).append(item['id']+' 已观测到恢复路径失败')
        run=json.loads(item['text'].partition(': ')[2])
        first=run.get('first_step')
        if first and run.get('status')=='observed' and run['actual']['exit_code']==0 and ('performance',item['id']) not in explained:
            before=first['actual']['stdout'].split()
            after=run['actual']['stdout'].split()
            shared=first['output_counts'].keys() & run['output_counts'].keys()
            if before and after and before[0]!=after[0] and any(
                first['output_counts'][key]>0 and first['output_counts'][key]==run['output_counts'][key] for key in shared
            ):
                gaps.setdefault('performance',[]).append(item['id']+' 重放状态已改变，部分工作计数仍与首次运行相同')
    attributes={task['task_id']:task['attribute'] for task in tasks}
    for result in results:
        if result.get('judgment')=='clear' and (notes:=gaps.get(attributes.get(result['task_id']))):
            result.update(judgment='unknown',status='unverified',
                          unknowns=result.get('unknowns',[])+notes)
    return gaps


CALL_LIMIT=re.compile(r'(?:最多|至多|不超过|at most)\s*(?:调用|重试|尝试)?\s*(\d+|[一二两三四五])\s*(?:次|calls|attempts)',re.I)


def observation_cases(evidence, attributes):
    """Assign stable IDs and keep observed fields independent of the model verdict."""
    cases={}
    runs={}
    for item in evidence:
        if item.get('origin')=='contract_execution':
            runs[item['id']]=json.loads(item['text'].partition(': ')[2])
    controls=[]
    for ref,run in runs.items():
        test=run['test']
        if (run.get('first_step',{}).get('actual',{}).get('exit_code')==0 and
            run.get('status')=='observed' and (replay:=test.get('replay'))):
            controls.append((ref,test['args'],replay['arg']))
    for item in evidence:
        if item.get('origin')!='contract_execution':
            continue
        run=runs[item['id']]
        if run['status']=='inconclusive':
            continue
        ref=item['id']
        test=run['test']
        actual={key:run['actual'].get(key) for key in ('exit_code','stdout','stderr')}
        counts=item.get('output_counts',{})
        common={'run_id':ref,'args':test['args'],'actual':actual,'counts':counts,
                'basis':[x['quote'] for x in test.get('basis',[])]}
        if 'availability' in attributes:
            if item.get('recovery_clauses'):
                control=next((ref for ref,args,slot in controls if len(args)==len(test['args']) and
                              all((left!=right)==(i==slot)
                                  for i,(left,right) in enumerate(zip(args,test['args'])))),None)
                if test.get('control_args'):
                    control=next((ref for ref,other in runs.items() if other['test']['args']==test['control_args'] and
                                  other['actual']['exit_code']==0 and other['status']!='inconclusive' and
                                  len(other['actual']['stdout'].splitlines())>=2),control)
                cases[ref+'-recovery']=dict(common,attribute='availability',kind='required_recovery',
                                             basis=item['recovery_clauses'],control_run=control)
            for quote in common['basis']:
                # A compound citation can contain limits for a different fault condition.
                # Require a standalone bound for automatic arithmetic in that case.
                clauses=[part for part in re.split(r'[；。;]',quote) if part.strip()]
                cap=CALL_LIMIT.search(quote) if len(clauses)==1 else None
                if cap and len(counts)==1:
                    bound=int(cap[1]) if cap[1].isdecimal() else ' 一二三四五'.index(cap[1].replace('两','二'))
                    field,value=next(iter(counts.items()))
                    cases[ref+'-bound']=dict(common,attribute='availability',kind='upper_bound',
                                              basis=[quote],field=field,bound=bound,observed=value,met=value<=bound)
                if (re.search(r'允许|\bmay\b|\boptional\b',quote,re.I) and
                    re.search(r'补偿|重试|retry|recover',quote,re.I) and len(counts)==1 and
                    next(iter(counts.values()))==1 and run['status'] in ('observed','mismatch')):
                    permission=next((part for part in clauses if re.search(r'允许|\bmay\b|\boptional\b',part,re.I) and
                                     re.search(r'补偿|重试|retry|recover',part,re.I)),None)
                    if permission:
                        cases[ref+'-option']=dict(common,attribute='availability',kind='optional_recovery',basis=[permission])
        first=run.get('first_step')
        if 'performance' in attributes and first and run['actual']['exit_code']==0:
            before=first['actual']['stdout'].split()
            after=actual['stdout'].split()
            same={key:counts[key] for key,value in first['output_counts'].items()
                  if value>0 and counts.get(key)==value}
            if before and after and before[0]!=after[0] and same:
                cases[ref+'-replay']=dict(common,attribute='performance',kind='replay_work',first_status=before[0],
                                          replay_status=after[0],unchanged_counts=same)
    unique={}
    seen=set()
    for case_id,case in cases.items():
        key=case['kind'],tuple(case['args']),tuple(case['basis'])
        if key not in seen:
            seen.add(key)
            unique[case_id]=case
    return unique


def program_observation(case,trace,tasks,evidence):
    """Decide cases with independently established runtime and source evidence."""
    from path_trace import replay_unused_result
    if not trace or trace.get('state')!='verified':
        return {}
    task=next((x for x in tasks if x['attribute']==case['attribute']),None)
    if not task or not trace.get('events'):
        return {}
    source_ids={item['file']:item['id'] for item in evidence if item['id'].startswith('FULL:')}
    kind=case['kind']
    performance=None
    if kind=='required_recovery' and case.get('control_run') and case['actual']['exit_code'] not in (None,0):
        failure=next((event for event in trace['events'] if event['kind']=='throw'),None)
        terminal=trace['events'][-1]
        if not failure or terminal['kind']!='return' or failure==terminal:
            return {}
        selected=[('failure',failure),('caller',terminal)]
        reason='相同业务输入的对照可以完成。辅助状态异常后实际抛错并提前退出，未达到文档规定的恢复目标。'
        impact='可恢复的辅助故障阻断了本次业务输出'
    elif kind=='replay_work' and (pair:=replay_unused_result(trace)):
        call,original_return,replay_return,local=pair
        selected=[('work',call),('outcome',replay_return)]
        counts='、'.join(f'{field}={value}' for field,value in case['unchanged_counts'].items())
        reason=f'同一业务输入重放时仍执行该调用。首次返回使用 {local}，重放返回表达式未引用它，且记录的计数不降。'
        impact='重放路径可能仍执行可以跳过的计算，调整顺序前应核对调用副作用'
        performance={'input_scale':'首次与重放使用同一组主要业务输入',
                     'execution_count':f'两次实际记录均为 {counts}',
                     'unit_cost':'该路径执行的局部计算调用，未测单次耗时',
                     'total_cost':'重放路径仍执行该调用，测得的工作计数没有下降',
                     'avoidable_work':f'重放中仍调用并赋值给 {local}，重放返回未引用该局部值',
                     'impact_basis':f'首次返回在 {original_return["file"]}:{original_return["line"]} 使用该值'}
    else:
        return {}
    if any(event['file'] not in source_ids for _,event in selected):
        return {}
    checks=[{'step':role,'observed':event['source'],'refs':[[source_ids[event['file']],event['line']]]}
            for role,event in selected]
    return dict(task_id=task['task_id'],disposition='supported',reason=reason,impact=impact,
                checks=checks,path_events=[event['id'] for _,event in selected],performance_evidence=performance)


def resolve_observations(answer,tasks,evidence,cases,traces=None):
    from path_trace import path_identifiers,proves_order
    traces=traces or {}
    by_task={t['task_id']:t for t in tasks}
    documents=[item for item in evidence if item['file'].endswith('.md')]
    decisions=answer.get('observation_decisions',[])
    decisions=decisions if isinstance(decisions,list) else []
    input_scenes=answer.get('scenes',[])
    scenes=[{k:v for k,v in scene.items() if k!='_required_recovery_clause'}
            for scene in input_scenes if isinstance(scene,dict)] if isinstance(input_scenes,list) else []
    reviews=[]
    for case_id,case in cases.items():
        matches=[d for d in decisions if isinstance(d,dict) and d.get('case_id')==case_id]
        decision=matches[0] if len(matches)==1 else {}
        traced=traces.get(case['run_id'])
        verified=program_observation(case,traced,tasks,evidence)
        if verified:
            decision=verified
        task_id=decision.get('task_id')
        task=by_task.get(task_id) if isinstance(task_id,str) else None
        disposition=decision.get('disposition')
        reason=decision.get('reason')
        reason=reason if isinstance(reason,str) else ''
        if case['kind']=='upper_bound' and case['met']:
            reviews.append(dict(case_id=case_id,state='bound_met',facts=case,reason='程序已比较实测值和上限'))
            continue
        state='awaiting_explanation'
        trace=traced
        if case['kind']=='upper_bound':
            trace=None
        if disposition=='insufficient':
            state='insufficient'
        trace_ids=path_identifiers(decision.get('path_events'),decision.get('checks'),case['run_id'])
        if trace and disposition=='supported' and not proves_order(
            trace,trace_ids,decision.get('checks'),evidence,case['attribute']
        ):
            reviews.append(dict(case_id=case_id,state='path_unverified',facts=case,
                                reason=trace.get('reason') or '缺少同一次运行中按顺序出现的关键分支和源码引用'))
            continue
        if task and task['attribute']==case['attribute'] and disposition=='supported' and reason.strip():
            proof=decision.get('checks')
            proof=proof if isinstance(proof,list) else []
            checks=[]
            contract_refs=[]
            for item in documents:
                for line in item['text'].splitlines():
                    number,sep,content=line.partition(': ')
                    if sep and number.isdigit() and any(quote in content for quote in case['basis']):
                        contract_refs.append([item['id'],int(number)])
            for check in proof:
                if isinstance(check,dict) and isinstance(check.get('refs'),list):
                    source_refs=[ref for ref in check['refs'] if isinstance(ref,list) and ref and
                                 isinstance(ref[0],str) and not ref[0].startswith('RUN')]
                    checks.append(dict(check,refs=source_refs+contract_refs+[[case['run_id'],1]]))
            kind=case['kind']
            titles={'required_recovery':'故障后未达到恢复目标','optional_recovery':'未使用可选恢复动作',
                    'upper_bound':'实际工作超过次数上限','replay_work':'重放仍执行可避免工作'}
            scenes.insert(0,{'task_id':task_id,'title':titles[kind],'trigger':'运行场景 '+case_id,
                'judgment':'violation' if kind in ('required_recovery','upper_bound') else 'risk',
                'behavior':json.dumps(case['actual'],ensure_ascii=False),'reason':reason,
                'impact':decision.get('impact') or '影响该场景的质量目标','checks':checks,
                'performance_evidence':decision.get('performance_evidence') if kind=='replay_work' else None,
                '_required_recovery_clause':case['basis'] if trace and kind=='required_recovery' else []})
            state='source_review'
        reviews.append(dict(case_id=case_id,state=state,facts=case,reason=reason,
                            verified_by='program' if verified else 'model'))
    results,findings=scene_records({'scenes':scenes},tasks,evidence)
    confirmed={(f['attribute'],ref) for f in findings for ref in f['evidence_ids']}
    for row in reviews:
        facts=row['facts']
        if row['state']=='source_review':
            row['state']='supported' if (facts['attribute'],facts['run_id']) in confirmed else 'source_unverified'
    unresolved={}
    for row in reviews:
        if row['state'] not in ('bound_met','supported'):
            unresolved.setdefault(row['facts']['attribute'],[]).append(row['case_id'])
    for result in results:
        if result['judgment']=='clear' and (refs:=unresolved.get(result['attribute'])):
            result.update(status='unverified',judgment='unknown',
                          unknowns=result['unknowns']+['运行观测待解释：'+', '.join(refs)])
    return results,findings,reviews


def verify_change_scenarios(answer,tasks,evidence):
    from taskflow import exact_cites
    ids={t['task_id'] for t in tasks if t['attribute']=='modifiability'}
    records=answer.get('task_results',[])
    if not isinstance(records,list):
        return answer
    findings=answer.get('findings',[])
    findings=list(findings) if isinstance(findings,list) else []
    updated=[]
    signatures=set()
    for row in records:
        if not isinstance(row,dict) or not isinstance(row.get('task_id'),str) or row['task_id'] not in ids:
            updated.append(row)
            continue
        check=row.get('change_check')
        check=check if isinstance(check,dict) else {}
        sites=check.get('sites',[])
        independent={}
        for site in sites if isinstance(sites,list) else []:
            if not isinstance(site,dict) or site.get('relation')!='independent':
                continue
            if not isinstance(site.get('missed_effect'),str) or not site['missed_effect'].strip():
                continue
            for cite in exact_cites(site.get('citations'),evidence):
                if cite['file'].endswith('.java'):
                    independent[(cite['file'],cite['line'])]=cite
        if check.get('same_rule') is True and len(independent)>=2:
            cites=list(independent.values())
            refs=list(dict.fromkeys(c['evidence_id'] for c in cites))
            locations='、'.join(f'{c["file"]}:{c["line"]}' for c in cites)
            row=dict(row,status='not_met',judgment='risk',citations=cites,evidence_ids=refs,
                     reason='同一变更需要分别维护多个位置：'+locations)
            if frozenset(independent) not in signatures and not any(
                isinstance(f,dict) and f.get('attribute')=='modifiability' and row['task_id'] in (f.get('task_ids') or [])
                for f in findings):
                findings.append(dict(attribute='modifiability',task_ids=[row['task_id']],title='同一业务规则需要同步修改',
                                     trigger=row.get('trigger') or '变更此场景的业务规则',behavior=row['reason'],
                                     impact='遗漏任一独立维护位置可能导致校验、计算或反馈规则不一致',
                                     reason=row['reason'],judgment='risk',citations=cites,evidence_ids=refs))
                signatures.add(frozenset(independent))
        elif row.get('judgment')=='clear' and (type(check.get('same_rule')) is not bool or not sites):
            row=dict(row,status='unverified',judgment='unknown',unknowns=['缺少可核对的变更传播清单'])
        updated.append(row)
    return dict(answer,task_results=updated,findings=findings)


def resolve_feedback(answer,tasks,evidence,cases):
    decisions=answer.get('feedback_decisions',[])
    decisions=decisions if isinstance(decisions,list) else []
    by_task={task['task_id']:task for task in tasks}
    scenes=[]
    review=[]
    for run_id,facts in cases.items():
        matches=[d for d in decisions if isinstance(d,dict) and d.get('run_id')==run_id]
        decision=matches[0] if len(matches)==1 else {}
        task=by_task.get(decision.get('task_id')) if isinstance(decision.get('task_id'),str) else None
        refs=decision.get('refs',[])
        refs=refs if isinstance(refs,list) else []
        known={item['id']:item for item in evidence}
        doc_refs=[ref for ref in refs if isinstance(ref,list) and len(ref)==2 and isinstance(ref[0],str)
                  and type(ref[1]) is int and known.get(ref[0],{}).get('file','').endswith('.md') and
                  any(line.startswith(f'{ref[1]}: ') for line in known[ref[0]]['text'].splitlines())]
        disposition=decision.get('disposition')
        state='unexplained'
        if disposition=='bad_expectation' and doc_refs and str(decision.get('reason','')).strip():
            state='expectation_disputed'
        elif disposition=='implementation' and task:
            state='branch_review'
            measured=json.dumps(facts['actual'],ensure_ascii=False)
            scenes.append({'task_id':task['task_id'],'title':facts['purpose'],'trigger':facts['purpose'],
                           'judgment':'violation','behavior':measured,'reason':'该输入的实测反馈与所引契约有差异',
                           'impact':'该输入的反馈不符合对应场景预期',
                           'checks':[{'step':'feedback','observed':measured,'refs':refs+[[run_id,1]]}]})
        elif disposition=='insufficient':
            state='insufficient'
        review.append({'run_id':run_id,'state':state,'facts':facts,'task_id':task['task_id'] if task else None,
                       'reason':decision.get('reason',''),'refs':refs})
    static=answer.get('scenes',[])
    static=[scene for scene in static if isinstance(scene,dict) and not any(
        isinstance(ref,list) and ref and isinstance(ref[0],str) and ref[0] in cases
        for check in (scene.get('checks') or []) if isinstance(check,dict)
        for ref in (check.get('refs') or []))] if isinstance(static,list) else []
    results,findings=scene_records({'scenes':scenes+static},tasks,evidence,usability_scenarios=True)
    confirmed={eid for f in findings for eid in f['evidence_ids'] if eid in cases}
    for entry in review:
        if entry['state']=='branch_review':
            entry['state']='implementation_candidate' if entry['run_id'] in confirmed else 'source_unverified'
    unresolved=[entry['run_id'] for entry in review if entry['run_id'] not in confirmed]
    if unresolved:
        for result in results:
            if result['judgment']=='clear':
                result.update(judgment='unknown',status='unverified',reason='存在尚未解释或确认的运行差异',
                              unknowns=result['unknowns']+['待核对运行差异：'+', '.join(unresolved)])
    return results,findings,review


def scene_records(answer, tasks, evidence, usability_scenarios=False, *, require_steps=False):
    """Project one evidence-backed scene into the existing task and report records."""
    by_task = {task['task_id']: task for task in tasks}
    sources = {item['id']: item for item in evidence}
    lines = {}
    for item in evidence:
        for row in item['text'].splitlines():
            number, sep, content = row.partition(': ')
            if sep and number.isdigit() and len(content.strip()) >= 5:
                lines[(item['id'], int(number))] = {
                    'evidence_id': item['id'], 'line': int(number), 'quote': content.strip()}

    results = {}
    findings = []
    feedback_keys = set()
    for scene in answer.get('scenes', []) if isinstance(answer.get('scenes'), list) else []:
        if not isinstance(scene, dict) or not isinstance(scene.get('task_id'), str):
            continue
        task = by_task.get(scene['task_id'])
        if not task:
            continue
        attr = task['attribute']
        steps = task.get('behavior_steps', {})
        checks = []
        for item in scene.get('checks', []) if isinstance(scene.get('checks'), list) else []:
            if not isinstance(item, dict):
                continue
            step=item.get('step')
            if attr=='performance' and step=='redundancy':
                step='outcome'
            if step not in list(steps)+['path']:
                continue
            refs = item.get('refs', [])
            citations = [lines[(ref[0], ref[1])] for ref in refs if isinstance(ref, list) and len(ref) == 2
                         and isinstance(ref[0], str) and type(ref[1]) is int and (ref[0], ref[1]) in lines] if isinstance(refs,list) else []
            checks.append({'step':step,'observed':item.get('observed',''),'citations':citations})
        direct=[]
        for ref in scene.get('refs') if isinstance(scene.get('refs'),list) else []:
            if isinstance(ref,list) and len(ref)==2 and isinstance(ref[0],str) and type(ref[1]) is int and (ref[0],ref[1]) in lines:
                direct.append(lines[(ref[0],ref[1])])
        if direct and not checks:
            observed=scene.get('behavior') if isinstance(scene.get('behavior'),str) else ''
            for step in (list(steps) if not require_steps else []) or ['path']:
                checks.append({'step':step,'observed':observed,'citations':list(direct)})
        citations = [cite for check in checks for cite in check['citations']]
        runtime = {cite['evidence_id']: json.loads(sources[cite['evidence_id']]['text'].partition(': ')[2])
                   for cite in citations if sources[cite['evidence_id']].get('origin')=='contract_execution'}
        feedback_key=None
        if usability_scenarios and attr=='usability' and scene.get('judgment')=='violation':
            mismatches={ref for ref,run in runtime.items() if run.get('status')=='mismatch'}
            # If A returned a list of per-condition checks, keep the one certified mismatch.
            if len(mismatches)==1:
                anchor=next(iter(mismatches))
                case=runtime[anchor]['test']
                checks=[check for check in checks if any(cite['evidence_id']==anchor for cite in check['citations'])]
                if checks:
                    scene=dict(scene, title=case.get('purpose') or scene.get('title'),
                               trigger=case.get('purpose') or scene.get('trigger'),behavior=checks[0]['observed'],
                               expected_behavior=json.dumps(case['expected'],ensure_ascii=False),
                               observed_behavior=json.dumps(runtime[anchor]['actual'],ensure_ascii=False),
                               feedback_scenario_id=case['id'])
                    feedback_key=anchor
                    citations=[cite for check in checks for cite in check['citations']]
            elif not mismatches and any(run.get('status')=='observed' for run in runtime.values()):
                scene=dict(scene,judgment='unknown',reason='观测用例没有可判定的反馈断言')
        if attr=='usability' and scene.get('judgment')=='violation':
            feedback=[cite for check in checks if check['step']=='feedback' for cite in check['citations']]
            if not any(sources[cite['evidence_id']]['file'].endswith('.md') for cite in feedback):
                citations.extend(runtime_contract_citations(feedback,sources,lines))
        if attr=='availability' and scene.get('judgment')=='violation':
            citations.extend(runtime_contract_citations(citations,sources,lines,observations=True))
            recovery_cites=[c for c in citations if sources[c['evidence_id']].get('recovery_clauses')]
            citations.extend(runtime_contract_citations(recovery_cites,sources,lines))
        refs = list(dict.fromkeys(cite['evidence_id'] for cite in citations))
        proven_steps = {check['step'] for check in checks if any(
            sources[cite['evidence_id']]['file'].endswith('.java') for cite in check['citations'])}
        missing = sorted(set(steps) - proven_steps)
        gaps = []
        if missing:
            gaps.append('缺少源码路径：'+', '.join(missing))
        if not any(sources[ref]['file'].endswith('.java') for ref in refs):
            gaps.append('缺少有效Java位置')
        judgment = scene.get('judgment')
        if usability_scenarios and attr=='usability' and judgment=='violation':
            feedback_java=[cite['quote'] for check in checks if check['step']=='feedback'
                           for cite in check['citations'] if sources[cite['evidence_id']]['file'].endswith('.java')]
            output=(runtime[feedback_key]['actual'].get('stdout','').split() or [''])[0] if feedback_key else ''
            matches_branch=any(re.search(r'\b(?:return|throw|print(?:ln)?|exit)\b',line) for line in feedback_java)
            if feedback_key and (numbering:=runtime[feedback_key]['test']['expected'].get('stdout_number_sequence')):
                matches_branch=matches_branch or any(
                    re.search(r'\.(?:add|append)\s*\(',line) and '"'+numbering['prefix']+'"' in line
                    for line in feedback_java)
            if output:
                literals=[line for line in feedback_java if re.search(r'\b(?:return|print(?:ln)?)\b.*"',line)]
                if literals:
                    matches_branch=any(re.search(r'"'+re.escape(output)+r'(?=["\s])',line) for line in literals)
            if not matches_branch:
                gaps.append('缺少决定当前反馈的具体Java语句')
            if feedback_key:
                expected=runtime[feedback_key]['test']['expected'].get('stdout_prefix','').split()
                if expected:
                    document_lines=[lines[(cite['evidence_id'],cite['line'])]['quote'] for cite in citations
                                    if sources[cite['evidence_id']]['file'].endswith('.md')]
                    if not any(re.search(r'(?<![\w-])'+re.escape(expected[0])+r'(?![\w-])',line)
                               for line in document_lines):
                        gaps.append('所引契约未给出预期的反馈状态')
        if attr == 'usability' and judgment == 'violation' and not any(
            sources[ref]['file'].endswith('.md') for ref in refs):
            gaps.append('缺少本场景契约的文档位置')
        if attr=='usability' and judgment=='violation' and sum(
            result.get('status')=='mismatch' for result in runtime.values()) > 1:
            gaps.append('一个反馈发现混入多个未分别解释的运行差异')
        if attr == 'availability':
            if judgment=='clear' and any(sources[ref].get('recovery_clauses') for ref in refs):
                gaps.append('实际终态与恢复断言不匹配')
            if judgment=='violation':
                from taskflow import modality
                document_quotes=[cite['quote'] for cite in citations
                                 if sources[cite['evidence_id']]['file'].endswith('.md')]
                resolved_clause=scene.get('_required_recovery_clause')
                if not isinstance(resolved_clause,list):
                    resolved_clause=[]
                exact=[clause for clause in resolved_clause if isinstance(clause,str) and clause and
                       any(clause in quote for quote in document_quotes)]
                rules={'contract'} if exact else {modality(quote) for quote in document_quotes}
                if rules and rules <= {'permissive','upper_bound','observe'} and 'permissive' in rules:
                    judgment='risk'
                    scene=dict(scene, title='故障后未执行可选补偿',
                        behavior='依赖失败后，调用路径直接返回，未触发可选恢复动作',
                        impact='可能降低可恢复故障场景的成功率',
                        reason='已引用的补偿条款为许可，调用次数上限也不等于最低次数')
                elif not rules:
                    gaps.append('缺少可以核对的强制性恢复契约')
                elif rules <= {'upper_bound','observe'} and 'upper_bound' in rules:
                    # A bound alone never implies a required recovery action.
                    caps=[]
                    for ref,run in runtime.items():
                        for basis in run['test'].get('basis',[]):
                            quote=basis['quote']
                            match=CALL_LIMIT.search(quote)
                            counts=sources[ref].get('output_counts',{})
                            if match and len(counts)==1:
                                token=match[1]
                                bound=int(token) if token.isdecimal() else ' 一二三四五'.index(token.replace('两','二'))
                                caps.append(next(iter(counts.values()))<=bound)
                    if not caps or all(caps):
                        gaps.append('次数上限未被证明超出，也未引用强制恢复目标')
            claims = scene.get('count_claims', [])
            for claim in claims if isinstance(claims,list) else []:
                if not isinstance(claim,dict) or not isinstance(claim.get('id'),str):
                    continue
                run = sources.get(claim['id'], {})
                field = claim.get('field')
                actual = run.get('output_counts', {}).get(field) if isinstance(field,str) else None
                if claim['id'] not in refs or actual is None or type(claim.get('value')) is not int or actual != claim['value']:
                    gaps.append('调用次数与引用的实测记录不一致或未绑定')
        if attr == 'performance' and not gaps and judgment == 'clear' and (
            scene.get('work_scope'),scene.get('result_scope')) == ('full_sort','first_only'):
            judgment = 'risk'
            scene = dict(scene, title='全量排序仅消费首项', impact='产生超出单项选择所需的排序工作',
                         reason='工作范围为完整排序，已关联的消费路径只读取首项')
        if gaps or judgment not in ('risk','violation','clear','unknown','not_applicable'):
            judgment = 'unknown'
        status = {'risk':'not_met','violation':'not_met','clear':'met','not_applicable':'not_applicable'}.get(judgment,'unverified')
        if judgment == 'unknown' and not gaps:
            gaps.append(scene.get('reason') if isinstance(scene.get('reason'),str) else '场景证据不足')
        record = dict(scene, task_id=task['task_id'], attribute=attr, status=status, judgment=judgment,
                      citations=citations, evidence_ids=refs, behavior_checks=checks, unknowns=gaps)
        candidates = results.setdefault(task['task_id'], [])
        candidates.append(record)
        if judgment in ('risk','violation'):
            if feedback_key and feedback_key in feedback_keys:
                continue
            if feedback_key:
                feedback_keys.add(feedback_key)
            findings.append(dict(record, task_ids=[task['task_id']]))
    priority = {'violation':4,'risk':3,'unknown':2,'clear':1,'not_applicable':0}
    return [max(records,key=lambda record:priority[record['judgment']]) for records in results.values()], findings


def verify_decision_targets(answer,tasks,evidence):
    """Check assertions about current capabilities and business output scope."""
    from taskflow import exact_cites
    attributes={task['task_id']:task['attribute'] for task in tasks}
    records=answer.get('task_results')
    findings=answer.get('findings')
    records=records if isinstance(records,list) else []
    findings=list(findings) if isinstance(findings,list) else []
    docs=[item['text'] for item in evidence if item['file'].endswith('.md')]
    ordered_output=any(re.search(
        r'(?:逐行输出|逐项输出|每项报告|one line per|output each).{0,160}(?:顺序|降序|升序|排序|ordered)',
        line,re.I) for doc in docs for line in doc.splitlines())
    isolation=any(re.search(r'(?:坏行|单项|单条|任一项|某条|invalid (?:row|record)).{0,55}(?:继续|其他记录|remaining|continue)',
                            line,re.I) for doc in docs for line in doc.splitlines())
    input_runs={item['id']:item['input_boundary'] for item in evidence if item.get('input_boundary')}
    security_task=next((tid for tid,attr in attributes.items() if attr=='security'),None)
    input_tasks={run:task['task_id'] for task in tasks for run in task.get('input_run_ids',[])}
    dedicated=set(input_tasks.values())
    input_decisions=answer.get('input_decisions',[])
    covered=set()
    for decision in input_decisions if isinstance(input_decisions,list) and security_task else []:
        if not isinstance(decision,dict) or not isinstance(decision.get('run_id'),str):
            continue
        run_id=decision['run_id']
        if run_id not in input_runs or run_id in covered or decision.get('disposition')!='accepted_invalid':
            continue
        owner=input_tasks.get(run_id,security_task)
        if run_id in input_tasks and decision.get('task_id')!=owner:
            continue
        if any(input_tasks.get(done)==owner for done in covered):
            continue
        cites=[cite for cite in exact_cites(decision.get('citations'),evidence) if cite['file'].endswith('.java')]
        if not cites or not isinstance(decision.get('impact'),str) or not decision['impact'].strip():
            continue
        runtime=next(item for item in evidence if item['id']==run_id)
        cites.append({'evidence_id':run_id,'file':runtime['file'],'line':1,'quote':runtime['text'].partition(': ')[2]})
        facts=input_runs[run_id]
        findings.append({'attribute':'security','task_ids':[owner],'title':'越界输入进入业务处理',
                         'trigger':'已核验的范围外输入 '+json.dumps(facts['args'],ensure_ascii=False),
                         'behavior':json.dumps(facts['actual'],ensure_ascii=False),'impact':decision['impact'],
                         'reason':'实际反馈与该边界用例的逐项拒绝约定不一致','judgment':'violation',
                         'citations':cites,'evidence_ids':list(dict.fromkeys(c['evidence_id'] for c in cites))})
        covered.add(run_id)

    def scope_conflict(row):
        return (row.get('work_scope')=='full_sort' and row.get('result_scope')=='first_only'
                and (ordered_output or row.get('expected_unit')=='ordered_batch'))

    def unproved_full_sort(row):
        return (row.get('judgment') in ('risk','violation') and row.get('work_scope')=='full_sort' and
                ordered_output and not exact_cites(row.get('extra_work_refs'),evidence))

    findings=[row for row in findings if not (
        isinstance(row,dict) and row.get('attribute')=='performance' and
        (scope_conflict(row) or unproved_full_sort(row)))]
    updated=[]
    for row in records:
        if not isinstance(row,dict) or not isinstance(row.get('task_id'),str):
            updated.append(row)
            continue
        attr=attributes.get(row['task_id'])
        if row['task_id'] in dedicated:
            continue
        gap=None
        if attr=='performance' and scope_conflict(row):
            gap='该场景文档要求有序多项输出，缺少仅消费首项的证据'
        elif attr=='performance' and unproved_full_sort(row):
            gap='完整排序符合输出范围，未引用仍可减少的额外工作'
        if attr=='availability' and isolation and row.get('judgment')=='clear':
            check=row.get('decision_check')
            if (not isinstance(check,dict) or check.get('unit')!='record' or
                check.get('later_records_verified') is not True or
                not exact_cites(check.get('later_refs'),evidence)):
                gap='缺少坏记录之后仍处理合法记录的证据'
        if attr=='security' and row.get('judgment')=='clear' and input_runs and not dedicated:
            if covered:
                row=dict(row,judgment='violation',status='not_met',reason='存在已核验的越界输入运行差异')
            else:
                gap='存在越界输入观测，尚未核对边界到业务处理的路径'
        if attr=='testability':
            check=row.get('decision_check')
            check=check if isinstance(check,dict) else {}
            control=check.get('control')
            refs=[cite for cite in exact_cites(check.get('control_refs'),evidence)
                  if cite['file'].endswith('.java')]
            if row.get('judgment')=='clear' and not (control in ('available','not_applicable') and refs):
                gap='缺少现有可调用的依赖控制入口或不适用的源码依据'
            if control=='hardwired' and refs and row.get('judgment') in ('risk','violation'):
                if not any(isinstance(f,dict) and f.get('attribute')==attr and row['task_id'] in (f.get('task_ids') or []) for f in findings):
                    findings.append({'attribute':attr,'task_ids':[row['task_id']],'title':'场景依赖缺少可控入口',
                                     'trigger':row.get('trigger') or '需要固定影响结果的场景输入',
                                     'behavior':row.get('behavior') or '当前路径直接使用不可控依赖',
                                     'impact':row.get('impact') or '难以稳定复现依赖不同取值时的结果',
                                     'reason':row.get('reason',''),'judgment':row['judgment'],'citations':refs,
                                     'evidence_ids':list(dict.fromkeys(c['evidence_id'] for c in refs))})
        if gap:
            row=dict(row,status='unverified',judgment='unknown',unknowns=[gap])
        updated.append(row)
    for tid in sorted(dedicated):
        finding=next((f for f in findings if isinstance(f,dict) and f.get('task_ids')==[tid] and f.get('attribute')=='security'),None)
        if finding:
            updated.append(dict(finding,task_id=tid,status='not_met',unknowns=[]))
        else:
            updated.append({'task_id':tid,'status':'unverified','judgment':'unknown',
                            'reason':'数值边界任务漏答或缺少可核对的源码路径',
                            'unknowns':['已记录越界实测，等待该任务的独立源码归因']})
    return dict(answer,task_results=updated,findings=findings)


def check_candidates(drafts, evidence, tasks=None):
    """Keep a finding only when its citation, scenario and substance check out. This is not a semantic review."""
    import scenarios as q
    lookup={v['id']:v for v in evidence}; kept=[]; audit=[]; seen=set()
    known={t.get('task_id') for t in tasks or []}
    for raw in drafts if isinstance(drafts,list) else []:
        if not isinstance(raw,dict):continue
        fid=raw.get('id'); attribute=raw.get('attribute')
        if raw.get('origin')=='contract_test':
            audit.append({'finding_id':fid,'status':'pending','reason':'运行结果可复查，模型生成的期望仍待确认'})
            continue
        judgment=raw.get('judgment')
        if judgment in ('clear','unknown','not_applicable'):
            audit.append({'finding_id':fid,'status':'rejected','reason':'正向、未知或不适用结论不能进入问题列表'});continue
        classification=raw.get('classification')
        if judgment=='risk' and classification=='defect':
            raw=dict(raw,classification='quality_risk')
        if judgment=='violation' and re.search(r'未达.{0,10}上限|低于.{0,10}上限.{0,8}(?:违规|不符|错误)',str(raw.get('impact',''))+str(raw.get('reason',''))):
            audit.append({'finding_id':fid,'status':'rejected','reason':'未达到上限不构成违反上限；须另证恢复要求或最低次数'});continue
        checks=raw.get('constraint_checks',[])
        if isinstance(checks,list) and checks:
            evaluated=[]
            for check in checks:
                if not isinstance(check,dict):continue
                actual=check.get('observed');bound=check.get('bound');op=check.get('operator')
                if isinstance(actual,bool) or isinstance(bound,bool) or not isinstance(actual,(int,float)) or not isinstance(bound,(int,float)):continue
                if op=='at_most':evaluated.append(actual<=bound)
                elif op=='at_least':evaluated.append(actual>=bound)
                elif op=='exactly':evaluated.append(actual==bound)
            if evaluated and all(evaluated) and judgment=='violation':
                audit.append({'finding_id':fid,'status':'rejected','reason':'所提交数值对照满足约束，不能据此声明违例'});continue

        claims=raw.get('count_claims')
        if isinstance(claims,list) and claims:
            mismatched=False
            for claim in claims:
                if not isinstance(claim,dict):
                    mismatched=True;break
                run=lookup.get(claim.get('id'),{})
                field=claim.get('field')
                actual=run.get('output_counts',{}).get(field) if isinstance(field,str) else None
                if actual is None or type(claim.get('value')) is not int or actual!=claim['value']:
                    mismatched=True;break
            if mismatched:
                audit.append({'finding_id':fid,'status':'rejected','reason':'次数与引用的实测记录不一致'});continue
        if attribute=='performance':
            proof=raw.get('performance_evidence')
            required=('input_scale','execution_count','unit_cost','total_cost','avoidable_work','impact_basis')
            if not isinstance(proof,dict) or any(not isinstance(proof.get(k),str) or len(proof[k].strip())<3 for k in required):
                audit.append({'finding_id':fid,'status':'pending','reason':'性能影响证据不完整，不能把必要处理直接当风险'});continue
        scenario=raw.get('scenario_id') or e.IDS.get(attribute)
        spec=q.BY_ID.get(scenario)
        if attribute not in e.ATTRS or not spec or spec['attribute']!=attribute:
            audit.append({'finding_id':fid,'status':'rejected','reason':'问题未关联有效场景'});continue
        required=next((t['behavior_steps'] for t in tasks or [] if t.get('attribute')==attribute and t.get('behavior_steps')), {})
        checked=behavior_checks(raw.get('behavior_checks'),evidence)
        if attribute in ('performance','availability') and required.keys() - {item['step'] for item in checked}:
            audit.append({'finding_id':fid,'status':'pending','reason':'缺少该属性要求的实际路径取证'});continue
        citations=list(raw['citations']) if isinstance(raw.get('citations'),list) else []
        for item in checked:
            for cite in item['citations']:
                if cite not in citations:
                    citations.append(cite)
        valid=[]
        for cite in citations:
            if not isinstance(cite,dict):continue
            item=lookup.get(cite.get('evidence_id')); quote=cite.get('quote'); line=cite.get('line')
            if not item or not (str(item.get('file','')).endswith(('.java','.md')) or item.get('origin')=='contract_execution') or not isinstance(quote,str) or len(quote.strip())<5 or not isinstance(line,int):continue
            for row in item['text'].splitlines():
                number,sep,content=row.partition(': ')
                if sep and number.isdigit() and int(number)==line and quote in content:
                    normalized={'evidence_id':item['id'],'file':item['file'],'line':line,'quote':quote}
                    if normalized not in valid:valid.append(normalized)
        if not any(c['file'].endswith('.java') for c in valid):
            audit.append({'finding_id':fid,'status':'pending','reason':'缺少可精确匹配的逐行代码引文'});continue
        if attribute=='usability' and judgment=='violation' and not any(c['file'].endswith('.md') for c in valid):
            audit.append({'finding_id':fid,'status':'pending','reason':'缺少可核对的文档契约引文'});continue
        trigger=raw.get('trigger') or raw.get('failure_scenario') or ''
        behavior=raw.get('behavior') or raw.get('observed_behavior') or ''
        impact=raw.get('impact') if isinstance(raw.get('impact'),str) else ''
        reason=raw.get('reason') if isinstance(raw.get('reason'),str) else ''
        title=raw.get('title') if isinstance(raw.get('title'),str) else ''
        if len(title.strip())<2 or not (all(isinstance(x,str) and len(x.strip())>=4 for x in (trigger,behavior,impact))):
            audit.append({'finding_id':fid,'status':'rejected','reason':'缺少条件、实际行为或影响'});continue
        fingerprint=hashlib.sha256((attribute+'|'+'|'.join(sorted(c['file']+'|'+c['quote'].strip() for c in valid))).encode()).hexdigest()
        if fingerprint in seen:
            audit.append({'finding_id':fid,'status':'rejected','reason':'与已保留候选重复'});continue
        seen.add(fingerprint)
        claimed=[x for x in raw.get('task_ids') if isinstance(x,str) and x in known] if isinstance(raw.get('task_ids'),list) else []
        if tasks is not None:
            claimed=[x for x in claimed if any(t.get('task_id')==x and t.get('attribute')==attribute for t in tasks)]
        classification=raw.get('classification') if raw.get('classification') in ('defect','quality_risk') else ('defect' if raw.get('judgment')=='violation' else 'quality_risk')
        refs=list(dict.fromkeys(c['evidence_id'] for c in valid))
        measured=[{'evidence_id':ref,'fields':lookup[ref]['output_counts']} for ref in refs
                  if lookup[ref].get('origin')=='contract_execution' and lookup[ref].get('output_counts')]
        note='有静态证据和匹配的实测记录支持的候选风险，未经独立语义复核' if measured else '有静态证据支持的候选风险，未经独立语义复核'
        kept.append(dict(raw,citations=valid,behavior_checks=checked,evidence_ids=refs,measured_output_counts=measured,scenario_id=scenario,
            task_ids=claimed,link_confirmed=bool(claimed),classification=classification,fingerprint=fingerprint,
            review_status='static_candidate',candidate_note=note))
        audit.append({'finding_id':fid,'status':'static_candidate','reason':'引文、场景和记录字段通过程序校验'})
    return kept,audit

def mark_same_paths(findings, window=12):
    """Cluster candidates that cite nearby Java lines. Keep every finding and its attribute."""
    parent=list(range(len(findings)))
    def find(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    def union(a,b):
        ra,rb=find(a),find(b)
        if ra!=rb:parent[rb]=ra
    points=[]
    for finding in findings:
        spots=[]
        for cite in finding.get('citations') or []:
            if isinstance(cite,dict) and str(cite.get('file','')).endswith('.java') and isinstance(cite.get('line'),int):
                spots.append((cite['file'],cite['line']))
        points.append(spots)
    for i in range(len(findings)):
        for j in range(i+1,len(findings)):
            if any(fa==fb and abs(la-lb)<=window for fa,la in points[i] for fb,lb in points[j]):
                union(i,j)
    groups={}
    for i in range(len(findings)):
        groups.setdefault(find(i),[]).append(i)
    for indexes in groups.values():
        if len(indexes)<2:continue
        ids=[findings[i].get('id') for i in indexes]
        path_id='PATH-%d'%(min(indexes)+1)
        for i in indexes:
            findings[i]['same_path_id']=path_id
            findings[i]['same_path_findings']=[item for item in ids if item!=findings[i].get('id')]
    return findings

def verification_text(entry):
    details=[]
    method=entry.get('method')
    if isinstance(method,str) and method.strip():
        details.append('验证方式 '+method.strip())
    checks=entry.get('checks')
    if isinstance(checks,list) and checks and all(isinstance(check,str) and check.strip() for check in checks):
        details.append('核对 '+'、'.join(check.strip() for check in checks))
    cases=entry.get('cases')
    if isinstance(cases,list):
        examples=[]
        for case in cases:
            if not isinstance(case,dict) or 'input' not in case:
                break
            expected=case.get('expected',case.get('expected_result'))
            if isinstance(expected,str):
                expected=expected.strip()
            if expected in (None,'',[],{}):
                break
            examples.append('验证用例 '+json.dumps(case,ensure_ascii=False))
        else:
            details.extend(examples)
    return '。'.join(details)


def recommendations(items,findings):
    byid={f['id']:f for f in findings};accepted=[];rejected=[]
    for item in items if isinstance(items,list) else []:
        if not isinstance(item,dict):continue
        item=dict(item)
        applications = item.pop('applications', None)
        original={}
        for field in ('steps','tradeoffs','verification'):
            values=item.get(field)
            if not isinstance(values,list):continue
            normalized=[]
            for entry in values:
                if isinstance(entry,str):normalized.append(entry)
                elif isinstance(entry,dict):
                    content=[]
                    if any(isinstance(entry.get(k),str) and entry[k].strip() for k in ('action','step','text','description')):
                        content.extend(str(entry[k]) for k in ('file','line','action','step','text','description','expected_result')
                                       if isinstance(entry.get(k),(str,int)) and str(entry[k]).strip())
                    if field=='verification' and (structured:=verification_text(entry)):
                        content.append(structured)
                    if content:original.setdefault(field,[]).append(entry)
                    normalized.append('。'.join(content))
                else:normalized.append('')
            item[field]=normalized
        if original:item['structured_fields']=original
        refs=item.get('finding_ids')
        if not isinstance(refs,list) or not refs or not all(isinstance(ref,str) and ref in byid for ref in refs):
            rejected.append(dict(item,rejection_reason='finding_ids 必须对应本轮提供的发现'));continue
        attrs={byid[ref]['attribute'] for ref in refs}
        attribute=next(iter(attrs))
        if len(attrs)!=1 or attribute not in e.ATTRS or item.get('attribute',attribute)!=attribute:
            rejected.append(dict(item,rejection_reason='每条建议只能关联同一质量属性的发现'));continue
        item['attribute']=attribute
        if item.get('premise')=='conflict':
            reason=item.get('reason') if isinstance(item.get('reason'),str) else ''
            steps=item.get('steps') if isinstance(item.get('steps'),list) else ([reason] if reason.strip() else [])
            if steps and all(isinstance(s,str) and s.strip() for s in steps):
                item.update(premise='conflict',steps=steps,tactic_ids=[],tradeoffs=item.get('tradeoffs') if isinstance(item.get('tradeoffs'),list) and item.get('tradeoffs') else ['前提不成立，不生成修复方案'],verification=item.get('verification') if isinstance(item.get('verification'),list) and item.get('verification') else ['不按该建议修改'],task_ids=list(dict.fromkeys(t for ref in refs for t in byid[ref].get('task_ids',[]))))
                accepted.append(item);continue
            rejected.append(dict(item,rejection_reason='需要关联有效发现并说明前提为何不成立'));continue
        tactics=item.get('tactic_ids')
        required=('steps','tradeoffs','verification')
        missing=[k for k in required if not isinstance(item.get(k),list) or not item[k] or
                 not all(isinstance(s,str) and s.strip() for s in item[k])]
        if not isinstance(tactics,list) or not tactics or not all(isinstance(t,str) and t in e.TACTICS for t in tactics):
            reason='tactic_ids 必须包含有效战术'
        elif any(e.TACTICS[t]['attribute']!=attribute for t in tactics):
            reason='战术必须与该建议的质量属性一致'
        elif missing:
            reason='缺少可识别的内容：'+', '.join(missing)
        else:
            item['task_ids']=list(dict.fromkeys(t for ref in refs for t in byid[ref].get('task_ids',[])))
            item['primary_tactic_ids']=list(dict.fromkeys(tactics))
            item['supporting_tactic_ids']=[]
            notes = {}
            for entry in applications if isinstance(applications, list) else []:
                if not isinstance(entry, dict):
                    continue
                tactic_id, description = entry.get('tactic_id'), entry.get('description')
                if (isinstance(tactic_id, str) and tactic_id in tactics and
                        isinstance(description, str) and description.strip()):
                    notes.setdefault(tactic_id, e.redact(description.strip())[:240])
            if notes:
                item['applications'] = [{'tactic_id': key, 'description': description}
                                        for key, description in notes.items()]
            accepted.append(item)
            continue
        rejected.append(dict(item,rejection_reason=reason))
    return accepted,rejected

def merge_structural(findings,structural,evidence):
    """Deduplicate only same attribute and exact loop region, not all file findings."""
    byid={x['id']:x for x in evidence}
    result=list(findings)
    for fact in structural:
        loop=byid[fact['evidence_ids'][0]]
        def duplicate(f):
            return f['attribute']==fact['attribute'] and any(
                c.get('file')==loop['file'] and loop['start']<=c.get('line',0)<=loop['end']
                for c in f.get('citations',[]))
        result=[f for f in result if not duplicate(f)];result.append(fact)
    return result

def proposal_errors(graph,findings):
    errors=e.validate_graph(graph); ids={f['id'] for f in findings}
    covered=set()
    for d in graph.get('decisions',[]):
        if not isinstance(d,dict):errors.append('设计决策不是对象');continue
        if not d.get('finding_ids') or any(i not in ids for i in d['finding_ids']):errors.append('设计决策缺少有效发现引用')
        else:covered.update(d['finding_ids'])
        if not d.get('tactic_ids') or any(i not in e.TACTICS for i in d['tactic_ids']):errors.append('设计决策缺少有效战术引用')
    for field in ['decisions','migration','tradeoffs','verification']:
        if not isinstance(graph.get(field),list) or not graph[field]:errors.append('缺少 '+field)
    for missing in sorted(ids-covered):errors.append('设计未覆盖已核实发现 '+missing)
    return errors
