"""Project-grounded quality task ledger and bounded, read-only evidence tools."""
import re
from pathlib import Path
import engine as e
import scenarios as q

TOOLS=['search_code','read_file','query_ast','method_context']
ANALYSES={'performance':['cost_analysis'],'modifiability':['change_propagation'],'testability':['controllability'],'availability':['failure_bound'],'security':['mechanism_check'],'usability':['path_comparison']}
BUDGETS={'planner_tasks_per_attribute':3,'requirement_tasks':12,'total_tasks':24,'facts':40,'shared_symbols':6,'evidence_slices':12,'context_chars':28000,'method_lines':160,'focus_evidence_share':0.7,'small_project_chars':80000,'focus_files_per_scenario':8,'follow_up_files':4}

def index_requirements(root,files,evidence):
 result=[]
 for path in files:
  if not path.endswith('.md'):continue
  for n,line in enumerate((root/path).read_text(encoding='utf-8').splitlines(),1):
   if len(line.strip())<8:continue
   item={'id':f'E{len(evidence)+1}','file':path,'start':n,'end':n,'text':e.source(root,path,n,n),'origin':'project_requirement_candidate'}
   evidence.append(item);result.append({'evidence_id':item['id'],'text':line[:800],'file':path})
 return result[:100]

MARK=re.compile(r'必须|应当|需要|不得|不允许|禁止|允许|输入错误|返回|退出\s*\d|退出码|输出|最多|至多|不超过')
STOP={'java','class','public','static','string','build','sample','main','args','true','false','null','void','this','return','import','package','final','new','for','while','int','boolean','src','api','readme','utf','jdk','cli','http','com','org'}

def body(text):
 lines=[]
 for row in str(text).splitlines():
  number,sep,content=row.partition(': ')
  lines.append(content if sep and number.strip().isdigit() else row)
 return '\n'.join(lines)

def modality(quote):
 if re.search(r'必须|应当|需要|不得|不允许|禁止|输入错误',quote):return 'mandatory'
 if re.search(r'允许|可以',quote) and not re.search(r'必须|应当|需要',quote):return 'permissive'
 if re.search(r'最多|至多|不超过',quote):return 'upper_bound'
 if re.search(r'返回|输出|退出',quote):return 'contract'
 return 'observe'

def attribute_for(quote):
 """Only a clause that itself states a quality scenario is preassigned. Business rules stay unassigned."""
 if re.search(r'权限|授权|认证|角色',quote):return 'security'
 if re.search(r'比较次数|响应时间|延迟|复杂度',quote):return 'performance'
 if re.search(r'最多|至多|不超过',quote) and re.search(r'调用|重试|失败|故障|补偿',quote):return 'availability'
 if re.search(r'重试|补偿|不可用|超时',quote):return 'availability'
 if re.search(r'输入错误|反馈|退出|返回|输出|回执|状态',quote):return 'usability'
 return None

def collect_obligations(evidence):
 """Keyword clauses are candidates, not a complete reading of the requirements."""
 result=[];seen=set();duplicates=0;unmarked=0
 for item in evidence:
  if not str(item.get('file','')).endswith('.md'):continue
  for part in re.split(r'[。；;\n]',body(item.get('text',''))):
   bits=[b.strip() for b in re.split(r'[，,]',part) if MARK.search(b.strip()) and len(b.strip())>=8]
   chosen=bits if len(bits)>=2 else ([part.strip()] if len(part.strip())>=8 and MARK.search(part) else [])
   if not chosen:
    if len(part.strip())>=8:unmarked+=1
    continue
   for clause in chosen:
    if re.search(r'(?:不需要|无需|无外部).{0,35}(?:网络|数据库|账号|依赖)|(?:仅|只)依赖.{0,20}(?:标准库|命令行)',clause) and not re.search(r'必须|应当|不得|禁止',clause):
     continue # Scope descriptions remain in project documents, not compliance obligations.
    key=re.sub(r'\s+','',clause)
    if key in seen:
     duplicates+=1;continue
    seen.add(key)
    result.append({'id':item['id']+'#'+str(len(result)+1),'evidence_id':item['id'],'quote':clause[:300],
     'modality':modality(clause),'attribute':attribute_for(clause),'status':'pending_analysis'})
 return result,{'extractor':'keyword_candidate','note':'按必须、应当、返回、输出等关键词提取的候选，不是完整需求识别',
  'extracted':len(result),'duplicate_quotes':duplicates,'unmarked_clauses':unmarked}

def obligations(evidence):
 return collect_obligations(evidence)[0]

CUES=(('security',r'权限|授权|认证|角色'),('performance',r'比较次数|响应时间|延迟|复杂度'),('availability',r'重试|补偿|不可用|超时|故障'),
 ('testability',r'日期|时钟|Clock|时区'),('modifiability',r'模式|规则|阈值'),('usability',r'输入错误|反馈|退出|返回|输出|回执|状态'))
NAMES={'modifiability':'可修改性','testability':'可测试性','availability':'可用性','performance':'性能','security':'安全性','usability':'易用性'}
ASK={'modifiability':'这些模式、规则或阈值出现在哪些文件？新增一项时要改哪些位置？不能把单一方法当成唯一修改点。',
 'testability':'业务日期、时钟或时区从哪段代码读取？调用方能否传入固定值？',
 'availability':'失败、补偿或重试实际调用几次，结束后返回什么状态？',
 'performance':'原文里的比较次数、响应时间或复杂度对应哪些操作？没有这类指标时只记录成本，不判不合格。',
 'security':'原文中的权限或角色规则在哪些分支执行？','usability':'原文中的输入、返回或状态，对应的实际结果是什么？'}

def attribute_cues(evidence):
 """Quality-attribute sentences, including ones that never use 必须 or 返回."""
 found={attr:[] for attr,_ in CUES};seen=set()
 for item in evidence:
  if not str(item.get('file','')).endswith('.md'):continue
  for part in re.split(r'[。；;\n]',body(item.get('text',''))):
   clause=part.strip()
   if len(clause)<8:continue
   key=re.sub(r'\s+','',clause)
   if key in seen:continue
   seen.add(key)
   for attr,pat in CUES:
    if re.search(pat,clause):found[attr].append({'evidence_id':item['id'],'quote':clause[:300],'attribute':attr})
 return {attr:rows[:4] for attr,rows in found.items() if rows}

BASE={
 'modifiability':('新增或调整一条同类业务规则时，要修改哪些独立位置？先确认规则分支是否存在；查完仍没有相关机制，再说明未发现。'),
 'testability':('关键输入、业务日期或外部依赖能否由调用方固定并重复观察？先确认时间读取和不可替换依赖；规划阶段不能判不适用。'),
 'availability':('外部调用或失败路径能否在有界次数内结束并给出可观察结果？先确认外部依赖或失败分支；没有则说明未发现。'),
 'performance':('沿实际路径做轻量成本筛查，覆盖循环、为单个结果处理全部候选、批量访问和资源竞争。没有性能指标时记录成本，结论可以是优化机会、质量风险或证据不足，不能跳过。'),
 'security':('身份、角色或资源访问边界在哪些分支执行？先确认文档和代码里有没有这种边界；没有则说明未发现，规划阶段不能跳过。'),
 'usability':('非法输入、合法空结果和执行失败能否区分？有明确返回或状态约定时逐条对照；没有约定也要检查现有输入输出。')}
HINTS={'modifiability':r'模式|规则|阈值','testability':r'日期|时钟|Clock|时区','availability':r'重试|补偿|故障|不可用|超时',
 'performance':r'比较次数|响应时间|延迟|复杂度|排序','security':r'权限|授权|认证|角色','usability':r'输入错误|反馈|退出|返回|输出|回执|状态'}
MECH=(('time_read','testability',re.compile(r'LocalDate\.now|LocalTime\.now|currentTimeMillis|nanoTime|Clock\.|new\s+Date\s*\(')),
 ('random','testability',re.compile(r'\bRandom\b|ThreadLocalRandom|Math\.random\s*\(')),
 ('shared_state','testability',re.compile(r'\bstatic\s+(?!final\b|void\b|class\b)')),
 ('loop','performance',re.compile(r'\b(?:for|while)\s*\(')),('sort','performance',re.compile(r'\.sort\s*\(|swap\s*\(')),
 ('lock','performance',re.compile(r'\bsynchronized\b|ReentrantLock|\.lock\s*\(')),
 ('copy','performance',re.compile(r'\.clone\s*\(|new\s+ArrayList\s*\(|Collections\.copy')),
 ('external','availability',re.compile(r'\b(?:HttpURLConnection|Socket|URLConnection|ProcessBuilder|RestTemplate)\b')),
 ('resource','availability',re.compile(r'\b(?:InputStream|OutputStream|BufferedReader)\b|\.close\s*\(')),
 ('failure_branch','availability',re.compile(r'\bcatch\s*\(')),
 ('rule_branch','modifiability',re.compile(r'\bswitch\s*\(|\bcase\s+')),
 ('feedback','usability',re.compile(r'System\.(?:out|err)|println\s*\(')),
 ('input_parse','usability',re.compile(r'parseInt|parseDouble|\bScanner\b|System\.exit')),
 ('sensitive','security',re.compile(r'Runtime\.getRuntime|executeQuery|PreparedStatement|(?i:password)|(?i:\bselect\s+)')))
KIND_QUESTION={'environment':'环境变量和系统属性如何影响业务？测试能否固定或替换？','time_read':'业务时间从哪里读取？调用方能否传入固定时钟或日期？','random':'随机结果从哪里产生？测试能否固定随机序列？',
 'shared_state':'静态或共享状态是否会在两次调用之间残留？测试能否重置？','loop':'循环会随输入增长执行多少次？是否为了单个结果处理全部候选？',
 'sort':'排序或交换覆盖了哪些元素？只需要一个结果时是否仍完整排序？','lock':'锁或同步出现在哪些路径？并发时是否延长等待？',
 'copy':'是否在循环或热路径上复制集合、字符串或对象？','external':'外部调用失败时能否在有界次数内结束并留下可观察结果？',
 'resource':'文件、流或连接在哪些路径打开，失败时是否释放？','failure_branch':'捕获异常后进入什么终态，是否还有未处理的失败路径？',
 'rule_branch':'同一业务规则分布在哪些分支？新增一种情况要改哪些位置？','shared_symbol':'同一业务标识出现在哪些文件？修改时是否需要同步？',
 'feedback':'输入错误、空结果和执行失败的输出与退出码能否区分？','input_parse':'参数如何解析？非法输入会走到哪条提示和退出路径？',
 'sensitive':'外部命令、查询或敏感字段在进入使用前是否校验？'}

def document_clauses(evidence):
 found=[];seen=set()
 for item in evidence:
  if not str(item.get('file','')).endswith('.md'):continue
  for part in re.split(r'[。；;\n]',body(item.get('text',''))):
   clause=part.strip()
   if len(clause)<8:continue
   key=re.sub(r'\s+','',clause)
   if key in seen:continue
   seen.add(key);found.append({'evidence_id':item['id'],'quote':clause[:300]})
 return found

def scan_facts(files,evidence,structure=None,root=None):
 """One fact per mechanism kind and file, taken from the whole Java file when it is on disk."""
 texts={}
 if root is not None:
  for path in files or []:
   if str(path).endswith('.java') and (root/path).is_file():
    texts[path]=(root/path).read_text(encoding='utf-8',errors='replace')
 for item in evidence:
  path=item.get('file')
  if str(path).endswith('.java') and path not in texts:texts[path]=body(item.get('text',''))
 found=[];seen=set()
 def add(kind,attr,file,quote,line):
  key=(kind,file,line)
  if key in seen:return
  seen.add(key)
  found.append({'id':'FACT%d'%(len(found)+1),'kind':kind,'attribute':attr,'file':file,'line':line,'quote':str(quote)[:180]})
 # Lexical fallback ignores comments and string contents, retaining source positions.
 for path,text in texts.items():
  code=q.masked(text)
  for kind,attr,pat in MECH:
   for n,line in enumerate(code.splitlines(),1):
    if not pat.search(line):continue
    if kind=='shared_state' and not re.search(r'\bstatic\s+(?!final\b)(?:[\w<>?,.]+\s+)+\w+\s*(?:=|;)',line):continue
    add(kind,attr,path,text.splitlines()[n-1].strip(),n)
  for n,line in enumerate(code.splitlines(),1):
   if re.search(r'(?:Instant|ZonedDateTime|OffsetDateTime|LocalDateTime)\s*\.\s*now\s*\(',line):add('time_read','testability',path,text.splitlines()[n-1],n)
   if re.search(r'\b(?:HttpClient|WebClient|CompletableFuture|ExecutorService|Connection|DataSource)\b|\.(?:sendAsync|join|getConnection)\s*\(',line):add('external','availability',path,text.splitlines()[n-1],n)
   if re.search(r'\.(?:getenv|getProperty)\s*\(',line):add('environment','testability',path,text.splitlines()[n-1],n)
 # AST node kinds prevent method declarations from masquerading as mutable fields.
 for fact in ((structure or {}).get('java_ast') or {}).get('facts') or []:
  kind=fact.get('kind');expr=fact.get('expression') or '';path=fact.get('file');line=fact.get('line')
  if kind in ('WHILE_LOOP','FOR_LOOP','ENHANCED_FOR_LOOP','DO_WHILE_LOOP'):add('loop','performance',path,expr,line)
  if kind=='VARIABLE' and not fact.get('method') and re.search(r'\bstatic\b',expr) and not re.search(r'\bfinal\b',expr):add('shared_state','testability',path,expr,line)
  if kind not in ('METHOD_INVOCATION','NEW_CLASS'):continue
  code=q.masked(expr)
  if re.search(r'(?:LocalDate|LocalTime|LocalDateTime|Instant|ZonedDateTime|OffsetDateTime)\s*\.\s*now|currentTimeMillis|nanoTime|Clock\.|new\s+Date\s*\(',code):add('time_read','testability',path,expr,line)
  if re.search(r'\bRandom\b|ThreadLocalRandom|Math\.random',code):add('random','testability',path,expr,line)
  if re.search(r'\.(?:sendAsync|send|join|getConnection)\s*\(|HttpClient|WebClient',code):add('external','availability',path,expr,line)
 counts={}
 for path,text in texts.items():
  for name in tokens(text):counts.setdefault(name,set()).add(path)
 for name,paths in counts.items():
  if len(paths)<2:continue
  add('shared_symbol','modifiability',sorted(paths)[0],name,None)
  if sum(1 for f in found if f['kind']=='shared_symbol')>=BUDGETS['shared_symbols']:break
 # Round-robin attributes before applying the cap, so early files cannot consume everything.
 ordered=[];groups={attr:[f for f in found if f['attribute']==attr] for attr in e.ATTRS}
 while any(groups.values()):
  for attr in e.ATTRS:
   if groups[attr]:ordered.append(groups[attr].pop(0))
 found=ordered
 return found[:BUDGETS['facts']],found[BUDGETS['facts']:]

def mechanisms(evidence,structure=None,files=None,root=None):
 return scan_facts(files or [],evidence,structure,root)[0]

def baseline_task(attr,mechs):
 source='scenario'
 return {'attribute':attr,'check_id':e.IDS[attr],'question':BASE[attr],'scenario':NAMES[attr],'expected_behavior':BASE[attr],
  'basis_evidence_ids':[],'goal_quote':'','focus_files':[],'required_files':[],'method_ids':list(TOOLS),
  'counterexample':'相关机制存在，但实际路径与质量场景不一致','completion_condition':'先确认机制是否存在；没有则说明未发现；存在则做路径对照',
  'status':'unverified','evidence_ids':[],'unknowns':['尚未由A确认适用性'],'kind':'scenario','task_source':source,
  'mechanisms':mechs,'context_quotes':[]}

def tokens(text):
 found=[]
 for groups in re.findall(r'`([^`]{1,60})`|"([^"\n]{1,60})"|\'([^\'\n]{1,60})\'|<([^>\n]{1,60})>|\b([A-Za-z][A-Za-z0-9_]{2,31})\b',text):
  for part in groups:
   if not part:continue
   for piece in re.split(r'[^A-Za-z0-9_]+',part):
    if len(piece)>=3 and piece.lower() not in STOP and not piece.isdigit():found.append(piece)
 return list(dict.fromkeys(found))[:24]

def files_for_tokens(names,evidence):
 hits={}
 for item in evidence:
  if not str(item.get('file','')).endswith('.java'):continue
  text=body(item.get('text',''))
  for name in names:
   if name in text or name.lower() in text.lower():hits.setdefault(name,set()).add(item['file'])
 return hits

def covers(task,item):
 """The task text must restate the clause. An evidence id or a short shared fragment is not coverage."""
 if item['evidence_id'] not in (task.get('basis_evidence_ids') or []):return False
 blob=' '.join(str(task.get(k,'')) for k in ('question','expected_behavior','scenario','basis_quote'))
 quote=item['quote'].strip()
 if quote and quote in blob:return True
 return len(quote)>=16 and quote[:16] in blob

def obligation_list(task):
 obs=task.get('obligations')
 if isinstance(obs,list) and obs:return obs
 if task.get('obligation_id'):
  return [{'id':task['obligation_id'],'quote':task.get('obligation_quote',''),'modality':task.get('modality'),
   'evidence_id':(task.get('basis_evidence_ids') or [''])[0],'attribute':task.get('attribute')}]
 return []

def attach(task,item):
 obs=task.setdefault('obligations',[])
 if any(o.get('id')==item['id'] for o in obs):return
 obs.append({'id':item['id'],'evidence_id':item['evidence_id'],'quote':item['quote'],'modality':item['modality'],
  'attribute':item['attribute'],'status':'unverified'})
 task['kind']='requirement'
 task.setdefault('obligation_id',item['id'])
 task.setdefault('obligation_quote',item['quote'])
 task.setdefault('modality',item['modality'])

def obligation_task(item):
 task={'attribute':item['attribute'],'check_id':e.IDS[item['attribute']],
  'question':'核对需求「'+item['quote'][:180]+'」：输入条件、实际代码路径、实际结果分别是什么',
  'scenario':item['quote'][:240],'expected_behavior':'列出输入条件、源码实际结果，并与该句对照。不能只用可区分、已集中或有界概括。',
  'basis_evidence_ids':[item['evidence_id']],'goal_quote':'','focus_files':[],'required_files':[],'method_ids':list(TOOLS),
  'counterexample':'存在满足句中条件但实际结果与原文不一致的路径','completion_condition':'每条需求都有独立路径对照，或明确未知',
  'status':'unverified','evidence_ids':[],'unknowns':['尚未完成路径对照'],'kind':'requirement','task_source':'requirement','obligations':[]}
 attach(task,item);return task

def widen(tasks,evidence):
 for task in tasks:
  basis=[x for x in evidence if x['id'] in (task.get('basis_evidence_ids') or [])]
  quotes=[o.get('quote','') for o in obligation_list(task)]
  quote=' '.join(q for q in quotes if q) or ' '.join(body(x.get('text','')) for x in basis)
  hits=files_for_tokens(tokens(quote),evidence)
  if task.get('obligation_id'):files=sorted({f for group in hits.values() for f in group})
  else:files=sorted({f for group in hits.values() if len(group)>=2 for f in group})
  task['symbols']=tokens(quote)
  task['required_files']=files
  if files:task['focus_files']=sorted(set(task.get('focus_files') or [])|set(files))
  blob=task.get('question','')+' '+task.get('expected_behavior','')
  if re.search(r'只需|只改|无需修改',blob):
   task['expected_behavior']='先搜索需求标识在全部项目文件中的使用点，再判断修改是否集中。标识出现在多个文件时，不能把单一方法写成唯一位置。'
   task['presupposed_scope']=True
 return tasks

def absent_mechanism(task,evidence):
 """A generic date, page, or authorization task is not applicable when the project has none."""
 if task.get('obligation_id') or task.get('kind')=='requirement':return False
 blob=task.get('question','')+' '+task.get('scenario','')+' '+task.get('expected_behavior','')
 corpus=' '.join(body(x.get('text','')) for x in evidence)
 pairs=((r'日期|时钟|Clock',r'日期|时钟|Clock|LocalDate|now\s*\('),(r'网页|页面|轮询|浏览器',r'textContent|setInterval|轮询|\.html'),(r'权限|角色|认证|授权',r'权限|角色|认证|授权|登录'))
 return any(re.search(task_pat,blob) and not re.search(corpus_pat,corpus) for task_pat,corpus_pat in pairs)

def mechanism_supported(text,evidence):
 corpus=' '.join(body(x.get('text','')) for x in evidence)
 if re.search(r'日期|时钟|Clock',text) and not re.search(r'日期|时钟|Clock|LocalDate|now\s*\(',corpus):return False
 return True

def coerce_task(raw):
 """Accept the field names a planner actually returns, then validate them."""
 if not isinstance(raw,dict):return raw
 raw=dict(raw)
 if not isinstance(raw.get('question'),str) or not raw.get('question','').strip():
  raw['question']=raw.get('description') or raw.get('title') or ''
 if not isinstance(raw.get('scenario'),str) or not str(raw.get('scenario') or '').strip():
  raw['scenario']=str(raw.get('question') or '')[:240]
 if not isinstance(raw.get('expected_behavior'),str) or not str(raw.get('expected_behavior') or '').strip():
  raw['expected_behavior']=raw.get('completion_condition') or raw.get('question') or ''
 if not isinstance(raw.get('completion_condition'),str) or not str(raw.get('completion_condition') or '').strip():
  raw['completion_condition']=raw.get('expected_behavior') or '对照项目原文与源码'
 if raw.get('attribute') not in e.ATTRS:
  raw['attribute']=next((a for a in e.ATTRS if a in str(raw.get('id') or '')),raw.get('attribute'))
 refs=raw.get('basis_evidence_ids')
 if not isinstance(refs,list) or not refs:
  rel=raw.get('related_requirement')
  if isinstance(rel,str) and rel.strip():raw['basis_evidence_ids']=[rel.split('#')[0]]
  elif isinstance(rel,list):raw['basis_evidence_ids']=[str(x).split('#')[0] for x in rel if str(x).strip()]
 basis=raw.get('basis') if isinstance(raw.get('basis'),dict) else {}
 reqs=basis.get('requirement_ids') if isinstance(basis.get('requirement_ids'),list) else []
 if reqs and not raw.get('basis_evidence_ids'):
  raw['basis_evidence_ids']=[str(x).split('#')[0] for x in reqs if isinstance(x,str) and str(x).strip()]
 return raw

def strings(value,limit=6):
 if not isinstance(value,list):return []
 return [str(x).strip()[:400] for x in value if isinstance(x,str) and str(x).strip()][:limit]

def planner_basis(raw):
 basis=raw.get('basis') if isinstance(raw.get('basis'),dict) else {}
 kind=basis.get('type') if basis.get('type') in ('requirement','code_mechanism','scenario') else ''
 return {'type':kind,'requirement_ids':strings(basis.get('requirement_ids'),12),'fact_ids':strings(basis.get('fact_ids'),12)}

def normalize(raw,files,evidence,goal,allowed=None):
 raw=coerce_task(raw)
 if not isinstance(raw,dict):return None
 attr=raw.get('attribute') or next((a for a,c in e.IDS.items() if c==raw.get('check_id')),None)
 if attr not in e.ATTRS or (allowed is not None and attr not in allowed):return None
 known={x['id'] for x in evidence}
 basis=planner_basis(raw)
 refs=raw.get('basis_evidence_ids',[])
 refs=[x for x in refs if isinstance(x,str) and x in known] if isinstance(refs,list) else []
 quote=raw.get('goal_quote','');quote=quote if isinstance(quote,str) else ''
 grounded=bool(refs) or (len(quote)>=5 and quote in goal) or bool(basis['fact_ids']) or bool(basis['requirement_ids'])
 if not grounded:return None
 if not all(isinstance(raw.get(k),str) and raw[k].strip() for k in ('question','scenario','expected_behavior','completion_condition')):return None
 def text(k,default=''):return str(raw.get(k,default))[:1200]
 focus=raw.get('focus_files',[])
 scope=raw.get('scope') if isinstance(raw.get('scope'),dict) else {}
 rules=raw.get('decision_rules') if isinstance(raw.get('decision_rules'),dict) else {}
 seeds=[p for p in strings(scope.get('seed_files'),8) if p in files]
 return {'check_id':e.IDS[attr],'attribute':attr,'title':str(raw.get('title') or raw.get('question') or '')[:80],
 'question':text('question','核对该项目实际质量场景'),'questions':strings(raw.get('questions')) or [text('question')],
 'scenario':text('scenario'),'expected_behavior':text('expected_behavior'),
 'basis_evidence_ids':refs,'goal_quote':quote if quote in goal else '','basis':basis,
 'focus_files':list(dict.fromkeys(([p for p in focus if p in files] if isinstance(focus,list) else [])+seeds)),
 'method_ids':([x for x in raw.get('method_ids',[]) if x in TOOLS] or list(TOOLS)) if isinstance(raw.get('method_ids',[]),list) else list(TOOLS),
 'methods':[m for m in strings(raw.get('methods')) if m in TOOLS],
 'scope':{'seed_files':seeds,'seed_symbols':strings(scope.get('seed_symbols'),12),'expansion':str(scope.get('expansion') or '')[:400]},
 'decision_rules':{k:str(rules[k])[:400] for k in DECISIONS if isinstance(rules.get(k),str) and rules[k].strip()},
 'completion':strings(raw.get('completion')),
 'counterexample':text('counterexample'),'completion_condition':text('completion_condition'),
 'status':'unverified','evidence_ids':[],'unknowns':['尚未完成证据核查']}

DECISIONS={'violation':'有明确且可引用的要求，并且证据表明实现违反该要求','risk':'存在可说明的质量影响，但没有明确指标或强制要求','clear':'本任务已覆盖的范围内未发现风险，不能外推为整个属性合格','unknown':'关键路径、成本或依赖尚未查清','not_applicable':'有证据确认该具体场景不存在，不是整个属性不适用'}

def shape_task(task,facts,req_ids,repairs):
 questions=[q for q in (task.get('questions') or []) if isinstance(q,str) and q.strip()] or [task.get('question') or '先确认该场景在项目中是否存在']
 methods=[m for m in (task.get('methods') or task.get('method_ids') or []) if m in TOOLS] or list(TOOLS)
 basis=dict(task.get('basis') or {}) if isinstance(task.get('basis'),dict) else {}
 source={'requirement':'requirement','mechanism':'code_mechanism','code_mechanism':'code_mechanism','scenario':'scenario','planner':'scenario'}.get(basis.get('type') or task.get('task_source'),'scenario')
 declared=[x for x in (basis.get('fact_ids') or []) if isinstance(x,str)]
 known={f['id'] for f in facts}
 bad=[x for x in declared if x not in known]
 if bad:repairs.append({'task_id':task.get('task_id'),'dropped_fact_ids':bad})
 fact_ids=[x for x in declared if x in known]
 owned=[o['id'] for o in obligation_list(task)]
 reqs=[x for x in (basis.get('requirement_ids') or owned) if isinstance(x,str)]
 bad_req=[x for x in reqs if x not in req_ids and x not in owned]
 if bad_req:repairs.append({'task_id':task.get('task_id'),'dropped_requirement_ids':bad_req})
 reqs=[x for x in reqs if x in req_ids or x in owned]
 if declared and not fact_ids and not reqs and not task.get('basis_evidence_ids') and not task.get('goal_quote'):
  task['rejected']='无效事实编号'
 prior=task.get('scope') if isinstance(task.get('scope'),dict) else {}
 seeds=[p for p in (prior.get('seed_files') or [])+(task.get('required_files') or [])+(task.get('focus_files') or []) if isinstance(p,str)]
 symbols=prior.get('seed_symbols') if isinstance(prior.get('seed_symbols'),list) and prior.get('seed_symbols') else (task.get('symbols') or [])
 expansion=prior.get('expansion') if isinstance(prior.get('expansion'),str) and prior.get('expansion').strip() else 'seed_files只是调查起点，发现相关调用或标识后继续追踪其他文件'
 rules=task.get('decision_rules') if isinstance(task.get('decision_rules'),dict) else {}
 done=task.get('completion') if isinstance(task.get('completion'),list) and task.get('completion') else [task.get('completion_condition') or '列出依据、范围和未知项']
 task.update(title=str(task.get('title') or task.get('question') or '')[:80],questions=questions[:6],methods=methods,
  scope={'seed_files':list(dict.fromkeys(seeds))[:8],'seed_symbols':symbols[:12],'expansion':expansion},
  decision_rules={k:rules[k] if isinstance(rules.get(k),str) and rules[k].strip() else v for k,v in DECISIONS.items()},completion=done,
  basis={'type':source,'requirement_ids':reqs,'fact_ids':fact_ids})
 if task.get('attribute')=='usability':
  task['decision_rules']['violation']=task['decision_rules']['violation']+'。输入错误或契约违反若与合法空结果或成功结果使用相同输出文本和退出路径，就是违反要求。'
  task['decision_rules']['clear']='不同输入类别的输出文本、通道和退出码可以区分，且实际结果与对应原文一致。存在分支不能单独作为符合要求的依据。'
 analyses=list(ANALYSES.get(task.get('attribute'),[]))
 if reqs or obligation_list(task):
  if 'path_comparison' not in analyses:analyses.append('path_comparison')
 task['evidence_tools']=list(methods);task['analyses']=analyses
 if source=='code_mechanism':task['task_source']='mechanism'
 task['coverage_state']='tasked' if reqs or fact_ids or task.get('task_source') in ('requirement','mechanism') else 'pending_applicability'
 if re.search(r'只需|只改|无需修改',task.get('question','')+' '+task.get('expected_behavior','')):
  task['expected_behavior']='先搜索标识在全部项目文件中的使用点，再判断修改是否集中。标识出现在多个文件时，不能把单一方法写成唯一位置。'
  task['presupposed_scope']=True;repairs.append({'task_id':task.get('task_id'),'rewrote':'presupposed_scope'})

def cover_facts(tasks,facts,omitted,repairs):
 linked={}
 for task in tasks:
  for fid in (task.get('basis') or {}).get('fact_ids') or []:linked.setdefault(fid,[]).append(task['task_id'])
 rows=[];pending={}
 for fact in facts:
  owners=linked.get(fact['id'],[])
  row={'fact_id':fact['id'],'kind':fact['kind'],'attribute':fact['attribute'],'file':fact.get('file'),'line':fact.get('line'),'task_ids':owners,'reason':''}
  rows.append(row)
  if not owners:pending.setdefault(fact['kind'],[]).append((fact,row))
 for kind,group in pending.items():
  if len(tasks)>=BUDGETS['total_tasks']:
   for fact,row in group:row['reason']='未安排：任务数量已截断'
   repairs.append({'uncovered_kind':kind,'reason':'任务数量已截断'});continue
  sample=group[0][0];attr=sample['attribute'];question=KIND_QUESTION.get(kind,'确认该代码机制的位置、影响和未知项')
  task={'attribute':attr,'check_id':e.IDS[attr],'question':question,'scenario':NAMES.get(attr,attr)+'/'+kind,
   'expected_behavior':question,'basis_evidence_ids':[],'goal_quote':'','focus_files':[sample['file']] if sample.get('file') else [],
   'required_files':[],'method_ids':list(TOOLS),'counterexample':'该机制存在，但实际路径与质量场景不一致',
   'completion_condition':'列出该机制的位置、影响和未知项','status':'unverified','evidence_ids':[],'unknowns':['尚未由A确认适用性'],
   'kind':'mechanism','task_source':'mechanism','basis':{'type':'code_mechanism','requirement_ids':[],'fact_ids':[f['id'] for f,_ in group]},
   'questions':[question],'methods':list(TOOLS),'scope':{'seed_files':list(dict.fromkeys(f['file'] for f,_ in group if f.get('file')))[:8],'seed_symbols':[],'expansion':'seed_files只是调查起点，发现相关调用或标识后继续追踪其他文件'},
   'decision_rules':dict(DECISIONS),'completion':['列出该机制的位置、影响和未知项'],'mechanisms':[f for f,_ in group]}
  task['task_id']=f'T{len(tasks)+1}';tasks.append(task)
  for fact,row in group:row['task_ids']=[task['task_id']]
 for fact in omitted:
  rows.append({'fact_id':fact.get('id'),'kind':fact.get('kind'),'attribute':fact.get('attribute'),'file':fact.get('file'),'line':fact.get('line'),'task_ids':[],'reason':'事实提取已截断，未安排'})
 return rows

def adopt_tasks(raw_list,files,evidence,goal,facts,req_ids,existing,limit=2):
 """Keep a traceable task from A even when it arrives with the final answer or outside the current attribute group."""
 adopted=[];repairs=[]
 items=raw_list if isinstance(raw_list,list) else []
 for raw in items[:limit]:
  if not isinstance(raw,dict):continue
  added=normalize(raw,files,evidence,goal)
  if not added:continue
  added['task_id']=f'T{len(existing)+len(adopted)+1}';added['task_source']='detector'
  shape_task(added,facts,req_ids,repairs)
  basis=added.get('basis') or {}
  if not basis.get('fact_ids') and not basis.get('requirement_ids') and not added.get('basis_evidence_ids'):
   repairs.append({'task_id':added['task_id'],'rejected':'缺少有效事实或要求'});continue
  signature=(added['attribute'],tuple(basis.get('fact_ids') or []),added.get('question'))
  if any((t.get('attribute'),tuple((t.get('basis') or {}).get('fact_ids') or []),t.get('question'))==signature for t in existing):continue
  if len(existing)+len(adopted)>=20:break
  added['unknowns']=['尚未完成证据核查']
  added['required_files']=list(dict.fromkeys((added.get('required_files') or [])+(added.get('scope') or {}).get('seed_files') or []))
  adopted.append(added)
 return adopted,repairs

def method_span(methods,path,line=None,name=''):
 """Use the AST method that contains the fact line, or the only method with that name. Do not guess among duplicates."""
 group=sorted([m for m in methods if m.get('file')==path and isinstance(m.get('line'),int)],key=lambda m:m['line'])
 host=None
 if isinstance(line,int):
  for method in group:
   if method['line']<=line:host=method
   else:break
  if not host:return {'unknown':{'path':path,'line':line,'reason':'事实行不在任何AST方法范围内'}}
 elif name:
  hits=[m for m in methods if m.get('method')==name and isinstance(m.get('line'),int) and (not path or m.get('file')==path)]
  if len(hits)!=1:return {'unknown':{'path':path,'method':name,'reason':'同名方法无法区分' if len(hits)>1 else '没有唯一方法'}}
  host=hits[0];group=sorted([m for m in methods if m.get('file')==host.get('file') and isinstance(m.get('line'),int)],key=lambda m:m['line'])
 else:return None
 start=host['line']
 real=host.get('end') if isinstance(host.get('end'),int) and host.get('end')>=start else None
 if real is None:
  later=[m['line'] for m in group if m['line']>start]
  real=(min(later)-1) if later else start+BUDGETS['method_lines']-1
 full=max(start,real);end=full;clipped=full>start+BUDGETS['method_lines']-1
 if clipped:end=start+BUDGETS['method_lines']-1
 return {'path':host.get('file'),'method':host.get('method') or '','start':start,'end':end,'full_end':full,'clipped':clipped,'estimated':host.get('end') is None}

def resolve_call(methods,expression,caller_file,caller_method):
 """A resolved call has a confirmed receiver. A unique name without a receiver type stays a candidate."""
 body=str(expression or '').split('(')[0].strip();parts=[p for p in re.split(r'[.\s]+',body) if p]
 if not parts:return None
 callee=parts[-1];qualifier=parts[-2] if len(parts)>=2 else ''
 def pack(hit,status):
  return {'status':status,'file':hit.get('file'),'method':hit.get('method'),'line':hit.get('line'),'end':hit.get('end')}
 def unique(hits,status):
  if len(hits)==1:return pack(hits[0],status)
  if len(hits)>1:return {'status':'unknown','unknown':{'method':callee,'reason':'同名方法无法区分'}}
  return None
 if qualifier and qualifier[:1].isupper():
  hits=[m for m in methods if m.get('method')==callee and Path(str(m.get('file'))).stem==qualifier]
  found=unique(hits,'resolved')
  return found or {'status':'unknown','unknown':{'method':callee,'qualifier':qualifier,'reason':'限定名没有对应方法'}}
 if not qualifier:
  same=[m for m in methods if m.get('file')==caller_file and m.get('method')==callee and m.get('method')!=caller_method]
  found=unique(same,'resolved')
  if found:return found
 hits=[m for m in methods if m.get('method')==callee]
 if len(hits)==1:return dict(pack(hits[0],'candidate'),unknown={'method':callee,'reason':'无法确认接收者类型'})
 if len(hits)>1:return {'status':'unknown','unknown':{'method':callee,'reason':'同名方法无法区分'}}
 return None

def change_inventory(task,root,files):
 """Locate domain symbols across all Java files; locations are observations, not defects."""
 names=list(dict.fromkeys((task.get('symbols') or [])+((task.get('scope') or {}).get('seed_symbols') or [])))
 names=[n for n in names if isinstance(n,str) and re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',n)]
 corpus='\n'.join((root/path).read_text(encoding='utf-8') for path in files if str(path).endswith('.java'))
 # Method names are not domain categories. Search literals or enum-style constants.
 names=[n for n in names if re.search(r'"'+re.escape(n)+r'"',corpus) or (n.isupper() and len(n)>1)]
 hits=[]
 for path in files:
  if not str(path).endswith('.java'):continue
  for line,text in enumerate((root/path).read_text(encoding='utf-8').splitlines(),1):
   found=[n for n in names if re.search(r'(?<![A-Za-z0-9_])'+re.escape(n)+r'(?![A-Za-z0-9_])',text)]
   if found:hits.append({'file':path,'line':line,'symbols':found,'text':text[:500]})
 return {'symbols':names,'locations':hits[:80],'truncated':len(hits)>80,
  'question':'新增同类类别时，逐位置说明是否必须修改、是否由统一定义派生、漏改会如何；跨文件本身不等于风险'}

def prepare_evidence(tasks,root,files,evidence,ast,project_facts=None,limit=None,focus_attributes=None):
 """Give each task one slice first, then spend the remaining budget. Only resolved calls are read."""
 if limit is None:limit=BUDGETS['evidence_slices']
 ast_facts=(ast or {}).get('facts') or []
 methods=[f for f in ast_facts if f.get('kind')=='METHOD']
 calls=[f for f in ast_facts if f.get('kind')=='METHOD_INVOCATION']
 wanted=[];unknowns={}
 def queue(task,span):
  if not span:return
  if span.get('unknown'):
   unknowns.setdefault(task.get('task_id'),[]).append(span['unknown']);return
  key=(span['path'],span.get('method') or '',span['start'])
  if any(item[0]==key for item in wanted):
   for item in wanted:
    if item[0]==key:item[2].add(task.get('task_id'))
   return
  req={'name':'method_context' if span.get('method') else 'read_file','path':span['path'],'start':span['start'],'end':span['end']}
  if span.get('method'):req['method']=span['method']
  if span.get('clipped'):unknowns.setdefault(task.get('task_id'),[]).append({'path':span['path'],'method':span.get('method'),'line':span['start'],'end':span.get('full_end'),'reason':'方法超过%d行，第%d行之后未读取'%(BUDGETS['method_lines'],span['end'])})
  wanted.append((key,req,{task.get('task_id')}))
 def follow_calls(task,span):
  if not span or span.get('unknown'):return
  for call in calls:
   if call.get('file')!=span['path'] or call.get('method')!=span.get('method'):continue
   target=resolve_call(methods,call.get('expression'),span['path'],span.get('method'))
   if not target:continue
   if target.get('status')!='resolved':
    queue(task,{'unknown':target.get('unknown') or {'method':target.get('method'),'reason':'无法确认接收者类型'}});continue
   queue(task,method_span(methods,target.get('file'),line=target.get('line') if isinstance(target.get('line'),int) else None,name=target.get('method')))
 for task in tasks:
  if task.get('attribute')=='modifiability':
   inventory=change_inventory(task,root,files);task['change_inventory']=inventory
   if inventory['truncated']:unknowns.setdefault(task.get('task_id'),[]).append({'reason':'变化位置清单截断'})
   for hit in inventory['locations']:
    candidates=[m for m in methods if m.get('file')==hit['file'] and isinstance(m.get('line'),int) and isinstance(m.get('end'),int) and m['line']<=hit['line']<=m['end']]
    if candidates:
     host=min(candidates,key=lambda m:m['end']-m['line']);span=method_span(methods,hit['file'],line=host['line'])
    else:span={'path':hit['file'],'method':'','start':max(1,hit['line']-2),'end':hit['line']+2}
    queue(task,span)
  fact_ids=set((task.get('basis') or {}).get('fact_ids') or [])
  symbols=set(task.get('symbols') or [])|set((task.get('scope') or {}).get('seed_symbols') or [])
  touched=set()
  for fact in project_facts or []:
   if fact.get('id') not in fact_ids or not fact.get('file'):continue
   span=method_span(methods,fact['file'],line=fact.get('line') if isinstance(fact.get('line'),int) else None)
   if span is None and isinstance(fact.get('line'),int):
    span={'path':fact['file'],'method':'','start':max(1,fact['line']-2),'end':fact['line']+40}
    unknowns.setdefault(task.get('task_id'),[]).append({'path':fact['file'],'line':fact['line'],'reason':'事实行附近无方法边界'})
   queue(task,span);follow_calls(task,span);touched.add(fact.get('file'))
  for name in symbols:
   hits=[m for m in methods if m.get('method')==name]
   if len(hits)==1:
    span=method_span(methods,hits[0].get('file'),name=name);queue(task,span);follow_calls(task,span);touched.add(hits[0].get('file'))
   elif len(hits)>1:unknowns.setdefault(task.get('task_id'),[]).append({'method':name,'reason':'同名方法无法区分'})
  for path in list(dict.fromkeys((task.get('required_files') or [])+(task.get('focus_files') or [])+((task.get('scope') or {}).get('seed_files') or []))):
   if path in touched or not str(path).endswith('.java'):continue
   if any(req['path']==path and task.get('task_id') in owners for _,req,owners in wanted):continue
   unknowns.setdefault(task.get('task_id'),[]).append({'path':path,'reason':'没有事实行或唯一方法名，未读取文件前部'})
 spans=[]
 for key,req,owners in wanted:
  spans.append({'path':req['path'],'start':req['start'],'end':req['end'],'method':req.get('method',''),'owners':set(owners),'req':req})
 merged=[]
 for path in dict.fromkeys(span['path'] for span in spans):
  group=sorted([span for span in spans if span['path']==path],key=lambda span:span['start'])
  cur=dict(group[0],owners=set(group[0]['owners']))
  for span in group[1:]:
   if span['start']<=cur['end']+1:
    cur['end']=max(cur['end'],span['end']);cur['owners']|=span['owners']
    if span.get('method') and span.get('method')!=cur.get('method'):cur['method']=''
   else:
    merged.append(cur);cur=dict(span,owners=set(span['owners']))
  merged.append(cur)
 seen=set();minimum=[]
 for task in tasks:
  span=next((item for item in merged if task.get('task_id') in item['owners']),None)
  if span is not None and id(span) not in seen:
   minimum.append(span);seen.add(id(span))
 focus_ids={task.get('task_id') for task in tasks if focus_attributes and task.get('attribute') in focus_attributes}
 extras=sorted([span for span in merged if id(span) not in seen],key=lambda span:(not (span['owners']&focus_ids),span['path'],span['start']))
 room=max(0,limit-len(minimum))
 kept=minimum+extras[:room]
 omitted_spans=extras[room:]
 executed=[];owners_done=[];failed=[]
 for span in kept:
  req=dict(span['req'],start=span['start'],end=span['end'])
  if span.get('method'):req['method']=span['method']
  else:req.pop('method',None);req['name']='read_file'
  try:
   item=execute(req,root,files,evidence,ast)
   done={'path':req['path'],'method':req.get('method',''),'line':req['start'],'end':req['end'],'evidence_id':item.get('id') if isinstance(item,dict) else ''}
   executed.append(done);owners_done.append((span['owners'],done))
  except Exception as exc:
   failed.append((span['owners'],{'path':req['path'],'method':req.get('method',''),'line':req.get('start'),'end':req.get('end'),'error':str(exc)[:120]}))
 omitted_all=[(span['owners'],{'path':span['path'],'method':span.get('method',''),'line':span['start'],'end':span['end'],'reason':'证据预算已用完，未读取'}) for span in omitted_spans]+failed
 for task in tasks:
  read=[item for owners,item in owners_done if task.get('task_id') in owners]
  mine=[item for owners,item in omitted_all if task.get('task_id') in owners]
  task['evidence_prep']={'read':read,'omitted':mine,'unknown':unknowns.get(task.get('task_id'),[]),'truncated':bool(mine) or bool(unknowns.get(task.get('task_id')))}
 return {'read':executed,'omitted':[item for _,item in omitted_all],'truncated':bool(omitted_all)}

def defer_tasks(raw_list,files,evidence,goal,facts,req_ids,existing,deferred):
 """Record a direction A noticed. This review does not detect it."""
 adopted,repairs=adopt_tasks(raw_list,files,evidence,goal,facts,req_ids,existing)
 recorded=[]
 for task in adopted:
  task['task_id']='D%d'%(len(deferred)+len(recorded)+1)
  task['status']='deferred';task['not_run']='本次未执行';task['unknowns']=['本次未执行，不会自动续审']
  recorded.append(task)
 return recorded,repairs

def hold_gaps(tasks):
 """An unread location or an incomplete review stays insufficient evidence."""
 for task in tasks:
  prep=task.get('evidence_prep') if isinstance(task.get('evidence_prep'),dict) else {}
  review=task.get('review') if isinstance(task.get('review'),dict) else {}
  missing=review.get('missing_paths') if isinstance(review.get('missing_paths'),list) else []
  if not prep.get('omitted') and not prep.get('unknown') and not prep.get('context_omitted') and review.get('verdict')!='incomplete' and not missing:continue
  task['judgment']='unknown'
  task['unknowns']=list(dict.fromkeys([u for u in (task.get('unknowns') or []) if u not in ('未说明未知项','尚未完成证据核查')]+['证据不足']))
  if task.get('status') in ('met','not_applicable'):task['status']='unverified'

def attribute_coverage(tasks):
 result=[]
 for attr in e.ATTRS:
  group=[t for t in tasks if t.get('attribute')==attr]
  if any(t.get('status')=='not_applicable' for t in group) and any(t.get('status')!='not_applicable' for t in group):state='partial'
  elif group and all(t.get('status')=='not_applicable' for t in group):state='partial'
  elif any(t.get('coverage_state')=='tasked' for t in group):state='tasked'
  else:state='pending_applicability'
  result.append({'attribute':attr,'state':state,'task_ids':[t.get('task_id') for t in group]})
 return result

def _numbered_file(root,path):
 target=Path(root)/path
 try:text=e.redact(target.read_text(encoding='utf-8'))
 except OSError as exc:
  return None,{'file':path,'chars':0,'reason':'无法读取：'+type(exc).__name__}
 lines=text.splitlines()
 numbered='\n'.join(f'{n}: {line}' for n,line in enumerate(lines,1))
 return {'id':'FULL:'+path,'file':path,'start':1,'end':max(1,len(lines)),'text':numbered,'origin':'complete_file','chars':len(numbered)},None

def reading_catalog(root,files,ast=None):
 """Paths, type names, method names, and referenced types. No method bodies."""
 methods={}
 for fact in (ast or {}).get('facts') or []:
  if fact.get('kind')=='METHOD' and fact.get('file') and fact.get('method'):
   methods.setdefault(fact['file'],[])
   if fact['method'] not in methods[fact['file']] and len(methods[fact['file']])<40:
    methods[fact['file']].append(fact['method'])
 texts={};types={}
 for path in sorted(files):
  target=Path(root)/path
  try:text=target.read_text(encoding='utf-8')
  except OSError as exc:
   texts[path]=exc;continue
  texts[path]=text
  if str(path).endswith('.java'):
   types[path]=list(dict.fromkeys(re.findall(r'\b(?:class|interface|enum)\s+([A-Za-z_][A-Za-z0-9_]*)',text)))[:8]
 owners={}
 for path,names in types.items():
  for name in names:owners.setdefault(name,path)
 items=[]
 for path in sorted(files):
  text=texts.get(path)
  if isinstance(text,Exception) or text is None and path not in texts:
   items.append({'file':path,'readable':False,'reason':'无法读取：'+type(text).__name__ if isinstance(text,Exception) else '无法读取'});continue
  if path not in texts:continue
  lines=text.splitlines()
  item={'file':path,'readable':True,'lines':len(lines),'chars':len(text)}
  if str(path).endswith('.java'):
   found=list(methods.get(path) or [])
   if not found:
    for line in lines:
     hit=re.search(r'\b([A-Za-z_][A-Za-z0-9_]*)\s*\([^;]*\)\s*\{',line)
     if hit and hit.group(1) not in found and hit.group(1) not in ('if','for','while','switch','catch','try'):found.append(hit.group(1))
     if len(found)>=40:break
   uses=[]
   for name in re.findall(r'\b[A-Z][A-Za-z0-9_]*\b',text):
    owner=owners.get(name)
    if owner and owner!=path and name not in uses:uses.append(name)
    if len(uses)>=12:break
   item['types']=types.get(path) or []
   item['names']=found
   item['uses']=uses
  elif str(path).endswith('.md'):
   item['headings']=[line.strip()[:120] for line in lines if line.startswith('#')][:20]
  items.append(item)
 return items

def project_pack(root,files,limit=None):
 """Whole files only. A file that does not fit is listed as omitted, never cut silently."""
 limit=BUDGETS['small_project_chars'] if limit is None else limit
 items=[];used=0;omitted=[]
 for path in sorted(files):
  item,fail=_numbered_file(root,path)
  if fail:omitted.append(fail);continue
  if used+item['chars']>limit:
   omitted.append({'file':path,'chars':item['chars'],'reason':'超出小项目完整输入预算，未纳入'});continue
  used+=item['chars']
  items.append(item)
 note='完整纳入本次审查' if not omitted else '超出小项目预算的文件未纳入，不能视为已审查'
 return {'budget_chars':limit,'used_chars':used,'within_budget':not omitted,'files':items,'omitted':omitted,'note':note}

def detection_view(root,files,tasks,limit=None):
 """A reads documents plus the whole source files P named. Unnamed source stays unread."""
 limit=BUDGETS['small_project_chars'] if limit is None else limit
 named=[]
 for task in tasks:
  for path in task.get('focus_files') or []:
   if isinstance(path,str) and path in files and path not in named:named.append(path)
 docs=[path for path in sorted(files) if str(path).endswith('.md')]
 items=[];used=0;omitted=[];loaded=set()
 for path in docs+named:
  if path in loaded:continue
  item,fail=_numbered_file(root,path)
  if fail:omitted.append(fail);continue
  if used+item['chars']>limit:
   omitted.append({'file':path,'chars':item['chars'],'reason':'超出本组阅读预算，未纳入'});continue
  used+=item['chars'];loaded.add(path);items.append(item)
 for path in files:
  if path not in loaded and not any(x.get('file')==path for x in omitted):
   omitted.append({'file':path,'chars':0,'reason':'P未列入本组阅读范围，未审查'})
 return items,omitted

def load_requested(root,files,requested,loaded,used_chars,limit=None):
 """Whole Java files A asks to open after the initial read. At most four, still inside the group budget."""
 limit=BUDGETS['small_project_chars'] if limit is None else limit
 cap=BUDGETS['follow_up_files']
 have={item.get('file') for item in loaded if isinstance(item,dict)}
 accepted=[];rejected=[];used=used_chars or 0;seen=[]
 for raw in requested if isinstance(requested,list) else []:
  if not isinstance(raw,str):continue
  path=raw.replace('\\','/').strip()
  if not path or path in seen:continue
  seen.append(path)
  if len(accepted)>=cap:
   rejected.append({'file':path,'reason':'一次最多调阅4个文件'});continue
  if path not in files or not str(path).endswith('.java'):
   rejected.append({'file':path,'reason':'不在项目Java清单中'});continue
  if path in have:
   rejected.append({'file':path,'reason':'已经在本次证据中'});continue
  item,fail=_numbered_file(root,path)
  if fail:rejected.append(fail);continue
  if used+item['chars']>limit:
   rejected.append({'file':path,'chars':item['chars'],'reason':'超出本组阅读预算，未纳入'});continue
  used+=item['chars'];accepted.append(item);have.add(path)
 return accepted,rejected

def inspection_target(item, quote):
 """Normalize the object and the comparison planned for it."""
 fields=('object','condition','reference','method','completion')
 supplied=item.get('inspection_target')
 supplied=supplied if isinstance(supplied,dict) else {}
 target={key:supplied[key].strip()[:500] for key in fields
         if isinstance(supplied.get(key),str) and supplied[key].strip()}
 basis=supplied.get('basis')
 target['basis']=basis if basis in ('contract','derived','analysis') else 'unspecified'
 target['requirement_quote']=quote
 target['ready']=all(key in target for key in fields) and (
     target['basis']=='analysis' or (target['basis'] in ('contract','derived') and bool(quote)))
 return target


BEHAVIOR_STEPS = {
 'performance': {
  'work': '从入口定位随输入或请求变化的工作，引用循环、调用或资源使用点',
  'outcome': '核对业务需要的结果、可避免的工作或资源边界，按场景提供消费、重复求值、分支或指标证据',
 },
 'availability': {
  'failure': '定位依赖失败的触发点与调用者收到的失败信号',
  'caller': '追踪调用方失败分支、调用次数或恢复动作，以及最终状态和结束条件',
 },
 'usability': {
  'feedback': '并列追踪应可区分的输入或状态，用文档和实际返回分支对应输出',
 },
}


def scenario_tasks(raw,evidence):
 """Turn P's scenarios into tasks. A quoted contract must exist; a conclusion is not a scenario."""
 docs=[x for x in evidence if str(x.get('file','')).endswith('.md')]
 accepted=[];rejected=[]
 for item in raw.get('scenarios') if isinstance(raw.get('scenarios'),list) else []:
  if not isinstance(item,dict) or item.get('attribute') not in e.ATTRS:
   rejected.append({'reason':'场景缺少有效属性'});continue
  text=str(item.get('scenario') or item.get('question') or '').strip()
  if len(text)<8:
   rejected.append({'attribute':item.get('attribute'),'reason':'场景过短'});continue
  if re.search(r'没有问题|没有风险|因此不存在|无需修改|已经集中|所以没有',text):
   rejected.append({'attribute':item.get('attribute'),'scenario':text[:80],'reason':'场景含预先结论，不作为检测结论'})
  if re.search(r'满足.{0,8}要求|机制完整|均可区分|覆盖全部',text):
   text='核查下述预期是否成立，逐路径寻找反例：'+text
  supplied=item.get('inspection_target')
  quote=item.get('requirement_quote') or (supplied.get('requirement_quote') if isinstance(supplied,dict) else '')
  quote=quote if isinstance(quote,str) else ''
  basis_ids=[]
  if quote:
   hit=next((d for d in docs if quote in d.get('text','')),None)
   if hit:basis_ids=[hit['id']]
   else:rejected.append({'attribute':item.get('attribute'),'scenario':text[:80],'reason':'要求引文不在项目文档中'});quote=''
  ids=[x for x in item.get('requirement_ids') or [] if isinstance(x,str)] if isinstance(item.get('requirement_ids'),list) else []
  explicit=item.get('basis')=='requirement' and bool(ids or quote)
  named=[x.get('file') for x in item.get('focus') or [] if isinstance(x,dict) and isinstance(x.get('file'),str)]
  methods=[{'file':x.get('file'),'method':x.get('method') if isinstance(x.get('method'),str) else ''} for x in item.get('focus') or [] if isinstance(x,dict) and isinstance(x.get('file'),str)]
  accepted.append({'inspection_target':inspection_target(item,quote),'attribute':item['attribute'],'check_id':e.IDS[item['attribute']],'question':text[:500],'scenario':text[:240],
   'expected_behavior':'沿该场景推演实际路径、已有机制、满足项、风险或违例、反例和不确定性。不预先判断没有问题。',
   'completion_condition':'给出场景、实际路径、已有机制、结论、证据和未知','basis_evidence_ids':basis_ids,'goal_quote':'',
   'basis':{'type':'requirement' if explicit else 'scenario','requirement_ids':ids,'fact_ids':[]},
   'focus_files':list(dict.fromkeys(named)),'focus_methods':methods,'required_files':[],'method_ids':list(TOOLS),'status':'unverified','evidence_ids':[],
   'unknowns':['尚未由A确认适用性'],'kind':'requirement' if explicit else 'analysis','task_source':'scenario' if not explicit else 'requirement',
   'origin':'planner','basis_kind':'requirement' if explicit else 'analysis'})
 return accepted,rejected

CONTRACT_ROUTE=(
 ('usability',re.compile(r'退出码|退出\s*[0-9]|输出文本|回执|应区分')),
 ('performance',re.compile(r'访问量|边访问|随[^。]{0,16}(?:线性|记录数|规模)|次数随|比较次数')),
 ('security',re.compile(r'无效|必须拒绝|下界')),
 ('availability',re.compile(r'失败[^。]{0,16}(?:放弃|重试|补偿)|依赖失败|仍必须留下|仍要留下')),
)
_TOKEN_STOP=set('必须 可以 应当 应该 不得 不要 一个 一种 本次 当前 已经 如果 以及 或者 输入 输出 命令 文档 文件 是否 没有 返回 退出 状态 记录 结果 处理 请求 进行 需要 实际 通过 失败 成功 全部 其他 这个 逻辑 计算 解析 校验 同步 修改 规则 批次 合法 参数 格式 错误 识别 响应 标准 写入 无法 一条 一次 期间 生成 出现 读取'.split())

def _content_tokens(text):
 chars=re.findall(r'[\u4e00-\u9fff]',text or '')
 return [''.join(chars[i:i+2]) for i in range(len(chars)-1) if ''.join(chars[i:i+2]) not in _TOKEN_STOP]

def bind_contract_files(tasks,catalog,contracts,repairs):
 """Put a contract's file on the attribute the sentence describes, even if P named it elsewhere."""
 if not catalog:return
 unique={};ambiguous=set()
 by_file={item.get('file'):item for item in catalog if isinstance(item,dict)}
 for item in catalog:
  path=item.get('file')
  if not str(path).endswith('.java'):continue
  for name in list(item.get('names') or [])+list(item.get('types') or []):
   if not isinstance(name,str) or len(name)<4:continue
   if name in ambiguous:continue
   if name in unique and unique[name]!=path:
    ambiguous.add(name);unique.pop(name,None);continue
   unique.setdefault(name,path)
 quotes=[]
 for contract in contracts or []:
  if isinstance(contract,dict) and isinstance(contract.get('quote'),str):quotes.append(contract['quote'])
 for task in tasks:
  quote=(task.get('inspection_target') or {}).get('requirement_quote')
  if isinstance(quote,str) and len(quote)>=5:quotes.append(quote)
 def named_files(quote):
  found=[]
  for name,path in unique.items():
   if path in found:continue
   if re.search(r'(?<![A-Za-z0-9_])'+re.escape(name)+r'(?![A-Za-z0-9_])',quote):found.append(path)
  return found
 def entry_for(paths):
  types=set()
  for path in paths:types.update((by_file.get(path) or {}).get('types') or [])
  mains=[item.get('file') for item in catalog if 'main' in (item.get('names') or [])]
  if len(mains)!=1 or not types:return []
  uses=set((by_file.get(mains[0]) or {}).get('uses') or [])
  return mains if types & uses else []
 def add_files(task,paths):
  current=list(task.get('focus_files') or [])
  added=[]
  for path in paths:
   if path in by_file and path not in current and len(current)<BUDGETS['focus_files_per_scenario']:
    current.append(path);added.append(path)
  task['focus_files']=current
  if added and task.get('program_added'):task['program_added']=False
  return added
 for quote in dict.fromkeys(quotes):
  attr=next((name for name,pat in CONTRACT_ROUTE if pat.search(quote)),None)
  if not attr:continue
  paths=named_files(quote)
  overlap=set(_content_tokens(quote))
  if overlap:
   for task in tasks:
    if task.get('attribute')==attr:continue
    blob=(task.get('question') or '')+' '+(task.get('scenario') or '')
    if not (overlap & set(_content_tokens(blob))):continue
    specs=task.get('focus_methods') or []
    named=[spec.get('file') for spec in specs if isinstance(spec,dict) and spec.get('file')]
    for path in named or list(task.get('focus_files') or []):
     if path not in paths:paths.append(path)
  paths=list(dict.fromkeys(paths+entry_for(paths)))
  if not paths:continue
  host=next((t for t in tasks if t.get('attribute')==attr and not t.get('program_added')),None)
  if host is None:host=next((t for t in tasks if t.get('attribute')==attr),None)
  if host is None:
   built,_=scenario_tasks({'scenarios':[{'attribute':attr,'scenario':'核查文档契约是否成立：'+quote[:80],'basis':'requirement','requirement_quote':quote,'focus':[]}]},[])
   if not built:continue
   host=built[0];host['task_source']='contract_file';tasks.append(host)
  if host.get('program_added'):
   host['question']=('核查文档契约是否成立：'+quote)[:500]
   host['scenario']=host['question'][:240]
   host['inspection_target']=inspection_target({'inspection_target':{'basis':'contract'}},quote)
  added=add_files(host,paths)
  if added:repairs.append({'contract_files':{'attribute':attr,'quote':quote[:80],'files':added}})
 for task in tasks:
  if task.get('focus_files'):add_files(task,entry_for(task['focus_files']))

def plan(raw,files,evidence,goal,structure=None,root=None,scenario_mode=False):
 tasks=[]
 scenario_rejected=[]
 candidates=raw.get('tasks',[])
 if not isinstance(candidates,list) or not candidates:
  candidates=[]
  for check in raw.get('checks',[]) if isinstance(raw.get('checks'),list) else []:
   if not isinstance(check,dict):continue
   nested=check.get('tasks',[])
   for candidate in nested if isinstance(nested,list) else []:
    if isinstance(candidate,dict):candidates.append(dict(candidate,attribute=candidate.get('attribute') or check.get('attribute'),check_id=candidate.get('check_id') or check.get('check_id') or check.get('id')))
 dropped=[]
 if scenario_mode:
  built,scenario_rejected=scenario_tasks(raw,evidence)
  known=set(files);cap=BUDGETS['focus_files_per_scenario']
  for task in built:
   named=[p for p in task.get('focus_files') or [] if isinstance(p,str)]
   valid=[p for p in dict.fromkeys(named) if p in known]
   missing=[p for p in dict.fromkeys(named) if p not in known]
   if missing:scenario_rejected.append({'attribute':task.get('attribute'),'reason':'点名的文件不在目录中','files':missing[:8]})
   if len(valid)>cap:scenario_rejected.append({'attribute':task.get('attribute'),'reason':'单个场景超过%d个源文件，其余未交给A'%cap,'files':valid[cap:cap+8]})
   task['focus_files']=valid[:cap]
  tasks.extend(built);candidates=built
 if not scenario_mode:
  for candidate in candidates:
   task=normalize(coerce_task(candidate),files,evidence,goal)
   basis=candidate.get('basis') if isinstance(candidate,dict) and isinstance(candidate.get('basis'),dict) else {}
   if not task:continue
   if sum(t['attribute']==task['attribute'] for t in tasks)>=BUDGETS['planner_tasks_per_attribute']:
    dropped.append({'attribute':task['attribute'],'question':task.get('question'),'reason':'单属性规划任务已达上限，未覆盖'});continue
   tasks.append(dict(task,kind=task.get('kind') or 'supplement',task_source=task.get('task_source') or 'planner',basis=basis or task.get('basis') or {}))
 items,meta=collect_obligations(evidence)
 by_item={item['id']:item for item in items}
 known_evidence={x['id'] for x in evidence}
 for task in tasks:
  basis=task.get('basis') if isinstance(task.get('basis'),dict) else {}
  reqs=[x for x in (basis.get('requirement_ids') or []) if isinstance(x,str) and x in by_item]
  grounded=bool(task.get('basis_evidence_ids')) or bool(task.get('goal_quote')) or any(rid.split('#')[0] in known_evidence for rid in reqs)
  if not grounded:continue
  for rid in reqs:
   item=by_item[rid]
   if not item.get('attribute'):
    item['attribute']=task['attribute'];item['mapped_by']='planner'
 assigned=[];truncated=[];unassigned=[]
 for item in items:
  if not item.get('attribute'):
   unassigned.append(dict(item,status='pending_analysis',coverage='uncovered'));continue
  owners=[t for t in tasks if (item['id'] in ((t.get('basis') or {}).get('requirement_ids') or []) and t.get('attribute')==item.get('attribute')) or covers(t,item)]
  if owners:
   for owner in owners:attach(owner,item);owner['task_source']=owner.get('task_source') or 'requirement'
   assigned.append(item['id']);continue
  if scenario_mode:
   unassigned.append(dict(item,status='pending_analysis',coverage='uncovered'));continue
  host=next((t for t in tasks if t.get('task_source')=='requirement' and t.get('attribute')==item['attribute'] and item['evidence_id'] in (t.get('basis_evidence_ids') or [])),None)
  if host:
   attach(host,item);assigned.append(item['id']);continue
  if sum(1 for t in tasks if t.get('task_source')=='requirement')>=BUDGETS['requirement_tasks']:
   truncated.append({'id':item['id'],'quote':item['quote'],'reason':'要求任务已达上限，未覆盖'});continue
  tasks.append(obligation_task(item));assigned.append(item['id'])
 facts,omitted=scan_facts(files,evidence,structure,root);clauses=document_clauses(evidence)
 for attr in e.ATTRS:
  if not any(t['attribute']==attr and t.get('applicability')!='absent' for t in tasks):
   added=baseline_task(attr,[m for m in facts if m['attribute']==attr])
   added['program_added']=True
   if scenario_mode:added['question']='P未点名该属性的源文件。没有对应源文件时记证据不足，不能根据入口或其他属性的文件判为满足。'
   tasks.append(added)
 for task in tasks:
  attr=task.get('attribute')
  if attr not in HINTS or task.get('applicability')=='absent':continue
  hints=[c for c in clauses if re.search(HINTS[attr],c['quote'])][:3]
  seen=set();merged=[]
  for cue in list(task.get('context_quotes') or [])+hints:
   key=cue.get('quote') if isinstance(cue,dict) else str(cue)
   if key in seen:continue
   seen.add(key);merged.append(cue if isinstance(cue,dict) else {'quote':key})
  task['context_quotes']=merged[:4]
  task.setdefault('task_source','scenario')
  task.setdefault('mechanisms',[m for m in facts if m['attribute']==attr] if task.get('kind')=='scenario' else [])
 for i,t in enumerate(tasks,1):t['task_id']=f'T{i}'
 widen(tasks,evidence)
 repairs=[];req_ids={item['id'] for item in items}|{item['id'] for item in unassigned}
 for task in tasks:
  shape_task(task,facts,req_ids,repairs)
  if task['attribute']=='modifiability':
   task['questions']=list(dict.fromkeys(task.get('questions',[])+['新增同类业务类别时，解析白名单、计算分支、映射、帮助或序列化是否要独立同步修改？各处是否由统一定义派生？']))
   task['completion']=list(dict.fromkeys(task.get('completion',[])+['提交逐位置变化传播分析；不能仅因数值集中就宣布没有传播风险']))
 survivors=[]
 for task in tasks:
  basis=task.get('basis') or {}
  if task.get('rejected'):
   repairs.append({'task_id':task.get('task_id'),'rejected':task['rejected']});continue
  traceable=bool(task.get('basis_evidence_ids') or basis.get('fact_ids') or basis.get('requirement_ids') or task.get('goal_quote') or task.get('task_source')!='planner')
  if traceable:survivors.append(task)
  else:repairs.append({'task_id':task.get('task_id'),'rejected':'没有有效依据'})
 tasks[:]=survivors
 if scenario_mode:
  for task in tasks:
   if task.get('program_added'):
    task['focus_files']=[]
    if isinstance(task.get('scope'),dict):task['scope']['seed_files']=[]
 for i,task in enumerate(tasks,1):task['task_id']=f'T{i}'
 fact_rows=cover_facts(tasks,facts,omitted,repairs)
 linked={rid for task in tasks for rid in ((task.get('basis') or {}).get('requirement_ids') or [])}|{o['id'] for task in tasks for o in obligation_list(task)}
 for item in items:
  if item.get('attribute') and item['id'] not in linked and item['id'] not in {x['id'] for x in truncated}:
   repairs.append({'missing_requirement':item['id'],'kept':'uncovered'});unassigned.append(dict(item,status='pending_analysis',coverage='uncovered'))
 for item in dropped:repairs.append({'dropped_planner':item})
 for item in scenario_rejected:repairs.append({'rejected_scenario':item})
 priorities=raw.get('priorities',[])
 priorities=[a for a in priorities if a in e.ATTRS] if isinstance(priorities,list) else []
 focus=raw.get('focus_attributes',[])
 focus=[a for a in focus if a in e.ATTRS] if isinstance(focus,list) else []
 limits=dict(meta,assigned=len(assigned),truncated=len(truncated),truncated_items=truncated[:20],task_cap=BUDGETS['requirement_tasks'],unassigned=len(unassigned),dropped_planner=dropped)
 coverage=attribute_coverage(tasks)
 trace={'planner_tasks':[{'attribute':c.get('attribute'),'question':c.get('question') or c.get('description') or c.get('title'),'basis':c.get('basis'),'basis_evidence_ids':c.get('basis_evidence_ids')} for c in candidates if isinstance(c,dict)],
  'rejected':[r for r in repairs if r.get('rejected') or r.get('dropped_fact_ids') or r.get('dropped_requirement_ids') or r.get('dropped_planner')],
  'program_tasks':[],'evidence_received':[],'review_decisions':[],'filters':[]}
 result=dict(raw,focus_attributes=focus,checks=list(e.IDS.values()),priorities=list(dict.fromkeys(priorities+e.ATTRS)),obligations=items,obligation_limits=limits,unassigned_requirements=unassigned,project_facts=facts,omitted_facts=omitted,mechanisms=facts,attribute_coverage=coverage,fact_coverage=fact_rows,plan_repairs=repairs,tasks=tasks,stage_trace=trace,uncovered={'requirements':[{'id':x.get('id'),'quote':x.get('quote'),'coverage':'uncovered'} for x in unassigned],'truncated':truncated,'planner':dropped,'facts':[r for r in fact_rows if r.get('reason')]})
 result['stage_trace']['program_tasks']=[{'task_id':t['task_id'],'source':t.get('task_source'),'attribute':t.get('attribute'),'requirement_ids':[o.get('id') for o in obligation_list(t)],'fact_ids':(t.get('basis') or {}).get('fact_ids') or []} for t in tasks if t.get('task_source') in ('requirement','mechanism','scenario')]
 result['project_understanding']=raw.get('project') if isinstance(raw.get('project'),dict) else {}
 contracts=[];docs=[x for x in evidence if str(x.get('file','')).endswith('.md')]
 for item in raw.get('contracts') if isinstance(raw.get('contracts'),list) else []:
  if not isinstance(item,dict):continue
  quote=item.get('quote') if isinstance(item.get('quote'),str) else ''
  if len(quote)<5 or not any(quote in d.get('text','') for d in docs):
   repairs.append({'rejected_contract':quote[:80],'reason':'契约引文不在项目文档中'});continue
  contracts.append({'quote':quote[:300],'file':item.get('file'),'line':item.get('line'),'kind':item.get('kind') if item.get('kind') in ('mandatory','contract','permissive','upper_bound') else 'contract'})
 if scenario_mode:
  for task in tasks:
   if task.get('task_source')=='mechanism':
    task['focus_files']=[]
    if isinstance(task.get('scope'),dict):task['scope']['seed_files']=[]
  if root is not None:
   bind_contract_files(tasks,reading_catalog(root,files,(structure or {}).get('java_ast')),contracts,repairs)
   used={t.get('task_id') for t in tasks}
   number=1+max([int(t['task_id'][1:]) for t in tasks if isinstance(t.get('task_id'),str) and t['task_id'][1:].isdigit()] or [0])
   for task in tasks:
    if task.get('task_id') in used and task.get('task_id'):continue
    while f'T{number}' in used:number+=1
    task['task_id']=f'T{number}';used.add(task['task_id']);number+=1
 result['contracts']=contracts
 result['scenario_mode']=bool(scenario_mode)
 return result

def execute(request,root,files,evidence,ast):
 if not isinstance(request,dict):raise ValueError('工具请求格式无效')
 name=request.get('name');path=request.get('path')
 if name not in TOOLS:raise ValueError('未注册的只读工具')
 if name in ('read_file','method_context'):
  if path not in files:raise ValueError('工具路径不在项目清单')
  method=request.get('method')
  inferred=next((f['line'] for f in ast.get('facts',[]) if f['file']==path and f['kind']=='METHOD' and f['method']==method),1) if method else 1
  start=max(1,int(request.get('start',inferred)));end=min(start+BUDGETS['method_lines']-1,int(request.get('end',start+79)))
  item={'id':f'E{len(evidence)+1}','file':path,'start':start,'end':end,'text':e.source(root,path,start,end),'origin':name}
  evidence.append(item);return item
 if name=='query_ast':
  kind=request.get('kind');method=request.get('method')
  facts=[f for f in ast.get('facts',[]) if (not path or f['file']==path) and (not kind or f['kind']==kind) and (not method or f['method']==method)]
  return {'tool':name,'facts':facts[:40],'truncated':len(facts)>40,'limitations':ast.get('limitations')}
 needle=request.get('query','')
 if not isinstance(needle,str) or not 1<=len(needle)<=120:raise ValueError('搜索词长度无效')
 hits=[]
 for f in files:
  if not f.endswith('.java'):continue
  for n,line in enumerate((root/f).read_text(encoding='utf-8').splitlines(),1):
   if needle.lower() in line.lower():hits.append({'file':f,'line':n,'text':e.redact(line)[:300]})
 return {'tool':name,'hits':hits[:30],'truncated':len(hits)>30}

def update(tasks,answers,evidence):
 known={x['id'] for x in evidence}
 for task in tasks:
  if task.get('applicability')=='absent':
   task['status']='not_applicable';continue
  answer=next((a for a in answers if isinstance(a,dict) and a.get('task_id')==task['task_id']),None) if isinstance(answers,list) else None
  if not answer:
   task.update(status='unverified',judgment='unknown',unknowns=list(dict.fromkeys((task.get('unknowns') or [])+['证据不足'])));continue
  answer=answer or {}
  refs=answer.get('evidence_ids',[]);refs=[x for x in refs if isinstance(x,str) and x in known] if isinstance(refs,list) else []
  status=answer.get('status','unverified')
  if status not in ('met','not_met','unverified','not_applicable'):status='unverified'
  unknown=answer.get('unknowns',['未说明未知项'])
  if not isinstance(unknown,list):unknown=['未知项格式错误']
  citations=answer.get('citations',[])
  exact=False
  lookup={x['id']:x for x in evidence}
  for cite in citations if isinstance(citations,list) else []:
   if not isinstance(cite,dict):continue
   source=lookup.get(cite.get('evidence_id'));quote=cite.get('quote')
   if not source or not isinstance(quote,str) or len(quote)<5:continue
   for row in source['text'].splitlines():
    number,sep,content=row.partition(': ')
    if sep and number.isdigit() and int(number)==cite.get('line') and quote in content:exact=True
  if not refs or unknown or not answer.get('counterevidence') or not exact or task.get('scope_discovery'):status='unverified'
  if obligation_list(task) and status=='met' and not task.get('path_confirmed'):status='unverified'
  if status=='not_met' or status=='not_applicable':status='unverified' # Applicability and defects wait for the final review.
  judgment=answer.get('judgment')
  if judgment not in ('violation','risk','clear','unknown','not_applicable'):judgment=None
  if judgment=='unknown':unknown=list(dict.fromkeys(unknown+['证据不足']))
  if (task.get('evidence_prep') or {}).get('context_omitted') and (judgment in ('clear','not_applicable') or status=='met'):
   judgment='unknown';status='unverified';unknown=list(dict.fromkeys(unknown+['证据不足']))
  for field in ('trigger','behavior','mechanism','impact'):
   if isinstance(answer.get(field),str):task[field]=answer[field][:1200]
  task.update(citations=citations,status=status,judgment=judgment,evidence_ids=refs,unknowns=unknown,reason=str(answer.get('reason','未完成任务'))[:1200],counterevidence=answer.get('counterevidence',[]))

def confirm_finding_links(decision,finding,tasks):
 """Only a review decision that names a real task, requirement and the same attribute can mark that task."""
 if not isinstance(decision,dict) or not tasks:return [],'',False
 if isinstance(decision.get('attribute'),str) and decision.get('attribute')!=finding.get('attribute'):return [],'',False
 byid={t.get('task_id'):t for t in tasks}
 basis=decision.get('requirement_basis') if isinstance(decision.get('requirement_basis'),dict) else {}
 req=decision.get('requirement_id') if isinstance(decision.get('requirement_id'),str) else ''
 if not req and isinstance(basis.get('requirement_id'),str):req=basis['requirement_id']
 claimed=[x for x in decision.get('task_ids') if isinstance(x,str)] if isinstance(decision.get('task_ids'),list) else []
 confirmed=[]
 for tid in claimed:
  task=byid.get(tid)
  if not task or task.get('attribute')!=finding.get('attribute'):continue
  if req and not any(o.get('id')==req for o in obligation_list(task)):continue
  confirmed.append(tid)
 if req and not claimed:
  for task in tasks:
   if task.get('attribute')==finding.get('attribute') and any(o.get('id')==req for o in obligation_list(task)):confirmed.append(task['task_id'])
 confirmed=list(dict.fromkeys(confirmed))
 return confirmed,req,bool(confirmed)

def linked_findings(findings,tasks,evidence):
 for f in findings:
  if f.get('link_confirmed') is False:
   f['task_ids']=[];continue
  claimed=[x for x in f.get('task_ids',[]) if isinstance(x,str)] if isinstance(f.get('task_ids'),list) else []
  requirement=f.get('obligation_id') or (f.get('requirement_basis') or {}).get('requirement_id') or ''
  if claimed:
   links=[t for t in tasks if t.get('attribute')==f.get('attribute') and t.get('task_id') in claimed]
  elif requirement:
   links=[t for t in tasks if t.get('attribute')==f.get('attribute') and any(o.get('id')==requirement for o in obligation_list(t))]
  else:links=[]
  if not links and f.get('review_status')=='supported_static_risk':
   task={'task_id':f'T{len(tasks)+1}','attribute':f['attribute'],'check_id':e.IDS[f['attribute']],
    'question':f.get('title','补充发现'),'expected_behavior':f.get('expected_behavior',''),
    'basis_evidence_ids':f.get('requirement_basis',{}).get('evidence_ids',[]),
    'evidence_ids':f.get('evidence_ids',[]),'status':'not_met','unknowns':[],
    'reason':f.get('reason',''),'origin':'independently_reviewed_discovery','review':{'verdict':'supported','reason':'发现已独立复核'}}
   tasks.append(task);links=[task]
  f['task_ids']=[t['task_id'] for t in links]
  for t in links:
   ids=list(dict.fromkeys(t.get('finding_ids',[])+[f['id']]))
   if f.get('classification')=='quality_risk' and f.get('review_status')=='static_candidate':t.update(judgment='risk',finding_ids=ids)
   else:t.update(status='not_met',finding_ids=ids)


def context_pack(evidence,tasks,structure,limit=None,focus_attributes=None):
 """Each task gets a baseline slice. Focus attributes then receive the larger share of the remaining budget."""
 if limit is None:limit=BUDGETS['context_chars']
 focus_attrs=set(focus_attributes or [])
 refs={x for t in tasks for x in t.get('basis_evidence_ids',[])}
 required={p for t in tasks for p in t.get('required_files',[])}
 focus={p for t in tasks for p in t.get('focus_files',[])}
 focus_files={p for t in tasks if t.get('attribute') in focus_attrs for p in (t.get('required_files') or [])+(t.get('focus_files') or [])+((t.get('scope') or {}).get('seed_files') or [])}
 selected=[];size=0;omitted=[];seen=set()
 def add(item):
  nonlocal size
  if item.get('id') in seen:return True
  text=item.get('text','')
  if size+len(text)>limit:
   if item.get('id') in refs or item.get('file') in required or item.get('file') in focus_files:omitted.append(item.get('file'))
   return False
  selected.append(item);seen.add(item.get('id'));size+=len(text);return True
 buckets=[]
 for task in tasks:
  ids=set(task.get('basis_evidence_ids') or [])
  files=set(task.get('required_files') or [])|set(task.get('focus_files') or [])|{x.get('path') for x in (task.get('evidence_prep') or {}).get('read') or []}
  buckets.append([x for x in evidence if x.get('id') in ids or x.get('file') in files])
 while any(buckets) and size<limit:
  moved=False
  for bucket in buckets:
   if bucket and add(bucket.pop(0)):moved=True
   if size>=limit:break
  if not moved:break
 focus_cap=int(limit*BUDGETS['focus_evidence_share']) if focus_attrs else limit
 rest=sorted(evidence,key=lambda x:(x.get('file') not in focus_files,x.get('id') not in refs,x.get('file') not in required))
 for item in rest:
  if item.get('id') in seen:continue
  if focus_attrs and item.get('file') in focus_files and size>=focus_cap:continue
  add(item)
 for item in rest:
  add(item)
 ast=structure.get('java_ast',{})
 keep=required|focus
 facts=[x for x in ast.get('facts',[]) if not keep or x['file'] in keep or x['file'] in required]
 operations=[x for x in ast.get('cost_obligations',[]) if not keep or x['file'] in keep or x['file'] in required]
 compact=dict(structure,java_ast={'available':ast.get('available'), 'facts':[dict(f,expression=f.get('expression','')[:240]) for f in facts[:60]],
  'cost_obligations':[dict(f,operation=f.get('operation','')[:240]) for f in operations[:24]],'truncated':ast.get('truncated') or len(facts)>60 or len(operations)>24 or any(len(f.get('expression',''))>240 for f in facts[:60]),
  'limitations':ast.get('limitations')})
 return selected,compact,{'provided_files':sorted({x['file'] for x in selected}),'provided_ids':[x['id'] for x in selected],'omitted_files':sorted(set(omitted)),
  'truncated':len(selected)<len(evidence),'note':'程序已按任务读取方法和跨文件位置；没有进入本轮上下文的必要片段禁止正向结论'}

def note_context(tasks,selected,project_facts=None):
 """A method counts as delivered only when its whole necessary interval is inside the context sent to A."""
 sent={x.get('id') for x in selected}
 missing=[]
 def interval(path,start,end):
  if not isinstance(start,int):return False
  end=end if isinstance(end,int) else start
  ranges=sorted((x.get('start',1),x.get('end',x.get('start',1))) for x in selected if x.get('file')==path and isinstance(x.get('start',1),int))
  cursor=start
  for left,right in ranges:
   if right<cursor:continue
   if left>cursor:return False
   cursor=max(cursor,right+1)
   if cursor>end:return True
  return cursor>end
 for task in tasks:
  missing=[]
  for eid in task.get('basis_evidence_ids') or []:
   if eid not in sent:missing.append({'evidence_id':eid,'reason':'要求依据未进入本轮上下文'})
  for item in (task.get('evidence_prep') or {}).get('read') or []:
   start=item.get('line') or item.get('start')
   end=item.get('end') or start
   if item.get('path') and not interval(item.get('path'),start,end):
    missing.append({'path':item.get('path'),'line':start,'end':end,'reason':'必要证据区间未完整进入本轮上下文'})
  for fact in project_facts or []:
   if fact.get('id') in ((task.get('basis') or {}).get('fact_ids') or []) and isinstance(fact.get('line'),int) and not interval(fact.get('file'),fact['line'],fact['line']):
    missing.append({'path':fact.get('file'),'line':fact['line'],'fact_id':fact.get('id'),'reason':'事实行未进入本轮上下文'})
  prep=task.setdefault('evidence_prep',{})
  prep['context_omitted']=missing
  if missing:prep['truncated']=True
 return missing

def coverage_report(plan,tasks):
 limits=plan.get('obligation_limits') or {}
 arrangement={'unassigned_requirements':len(plan.get('unassigned_requirements') or []),'truncated_requirements':len(limits.get('truncated_items') or []),'uncovered_facts':sum(1 for row in plan.get('fact_coverage') or [] if row.get('reason')),'deferred_tasks':len(plan.get('deferred_tasks') or []),'rejected_tasks':sum(1 for row in plan.get('plan_repairs') or [] if row.get('rejected'))}
 delivery={'read_failures':sum(1 for task in tasks for item in ((task.get('evidence_prep') or {}).get('omitted') or []) if item.get('error')),'omitted_slices':sum(len((task.get('evidence_prep') or {}).get('omitted') or []) for task in tasks),'prep_unknown':sum(1 for task in tasks if (task.get('evidence_prep') or {}).get('unknown')),'context_omissions':sum(1 for task in tasks if (task.get('evidence_prep') or {}).get('context_omitted'))}
 detection={'unverified_tasks':sum(1 for task in tasks if task.get('status')=='unverified'),'unknown_judgments':sum(1 for task in tasks if task.get('judgment')=='unknown')}
 reviewed={'missing_audits':sum(1 for task in tasks if not (task.get('review') or {}).get('verdict')),'incomplete':sum(1 for task in tasks if (task.get('review') or {}).get('verdict')=='incomplete'),'missing_paths':sum(1 for task in tasks if (task.get('review') or {}).get('missing_paths')),'review_gaps':len(plan.get('deferred_gaps') or [])}
 layers={'arrangement':{'complete':not any(arrangement.values()),'gaps':arrangement},'delivery':{'complete':not any(delivery.values()),'gaps':delivery},'detection':{'complete':not any(detection.values()),'gaps':detection},'review':{'complete':not any(reviewed.values()),'gaps':reviewed}}
 gaps=dict(arrangement,context_omissions=delivery['context_omissions'],read_failures=delivery['read_failures'],unverified_tasks=detection['unverified_tasks'],review_gaps=reviewed['review_gaps']+reviewed['incomplete'])
 return {'process':'finished','complete':all(layer['complete'] for layer in layers.values()),'layers':layers,'gaps':gaps,'not_run':{'tasks':[{'task_id':task.get('task_id'),'note':'本次未执行，不会自动续审'} for task in plan.get('deferred_tasks') or []],'review_gaps':[{'task_id':item.get('task_id'),'note':'本次未执行，不会自动续审'} for item in plan.get('deferred_gaps') or []]}}

def collect_paths(answer):
 paths=[]
 if not isinstance(answer,dict):return paths
 if isinstance(answer.get('path_checks'),list):paths.extend(answer['path_checks'])
 for item in answer.get('task_results') if isinstance(answer.get('task_results'),list) else []:
  if not isinstance(item,dict):continue
  for path in item.get('path_checks') if isinstance(item.get('path_checks'),list) else []:
   if isinstance(path,dict):paths.append(dict(path,task_id=path.get('task_id') or item.get('task_id')))
 return paths

def exact_cites(citations,evidence):
 lookup={x['id']:x for x in evidence};valid=[]
 for cite in citations if isinstance(citations,list) else []:
  if not isinstance(cite,dict):continue
  source=lookup.get(cite.get('evidence_id'));quote=cite.get('quote');line=cite.get('line')
  if not source or not isinstance(quote,str) or len(quote.strip())<5 or not isinstance(line,int):continue
  for row in source['text'].splitlines():
   number,sep,content=row.partition(': ')
   if sep and number.isdigit() and int(number)==line and quote in content:
    valid.append({'evidence_id':source['id'],'file':source['file'],'line':line,'quote':quote})
 return valid

def anchored(actual,quotes):
 blob='\n'.join(quotes)
 if not isinstance(actual,str) or not actual.strip():return False
 if actual.strip() in blob:return True
 names=re.findall(r'[A-Za-z_][A-Za-z0-9_]{2,}',actual)
 if names:return any(name in blob for name in names)
 return any(actual[i:i+4] in blob for i in range(0,max(0,len(actual)-3)))

def quote_binds(path_quote,obligation_quote):
 if not isinstance(path_quote,str) or not isinstance(obligation_quote,str):return False
 path_quote=path_quote.strip();obligation_quote=obligation_quote.strip()
 if len(path_quote)<5 or len(obligation_quote)<5:return False
 return path_quote in obligation_quote or obligation_quote in path_quote

def paths_for(task,item):
 good=[p for p in task.get('path_checks',[]) if p.get('valid')]
 hit=[p for p in good if p.get('obligation_id')==item.get('id')]
 if hit:return hit
 if len(obligation_list(task))==1:return [p for p in good if not p.get('obligation_id')]
 return []

def feedback_tokens(text):
 words=set(re.findall(r'[A-Z][A-Z0-9_]{2,}', text or ''))
 words.update(m for m in re.findall(r'"([^"]{2,40})"', text or '') if re.search(r'[A-Za-z0-9]', m))
 return {w for w in words if w.upper() not in ('UTF','API','CLI','HTTP','JSON')}

def legitimate_outcome(quote):
 return bool(re.search(r'返回|退出码为\s*0|退出\s*0|合法', quote or '')) and not re.search(r'输入错误|不符合契约|标准错误|退出\s*2', quote or '')

def error_requirement(quote):
 return bool(re.search(r'输入错误|不符合契约|契约违反|标准错误|退出\s*2', quote or ''))

def distinct_error(actual):
 return bool(re.search(r'标准错误|System\.err|退出\s*2|exit\s*\(\s*2\s*\)|未走正常|不是正常|不走正常', actual or ''))

def shares_success(actual, siblings):
 if distinct_error(actual):return False
 if re.search(r'正常输出|成功路径|退出码为\s*0|退出\s*0|System\.out', actual or ''):return True
 tokens=feedback_tokens(actual)
 return any(tokens & feedback_tokens(quote) for quote in siblings)

def separate_feedback(tasks):
 """An input error that shows the same output and exit as a legitimate result is not a match."""
 sibling_quotes=[o.get('quote','') for task in tasks if task.get('attribute')=='usability' for o in obligation_list(task) if legitimate_outcome(o.get('quote',''))]
 for task in tasks:
  if task.get('attribute')!='usability':continue
  for path in task.get('path_checks') or []:
   if path.get('matches') is not True or not path.get('valid'):continue
   item=next((o for o in obligation_list(task) if o.get('id')==path.get('obligation_id')),None)
   quote=(item or {}).get('quote') or path.get('requirement_quote') or ''
   kind=(item or {}).get('modality') or ''
   if kind not in ('mandatory','contract') or not (error_requirement(quote) or error_requirement(path.get('expected_result',''))):continue
   others=[q for q in sibling_quotes if q!=quote]
   if not shares_success(path.get('actual_result',''), others):continue
   path['matches']=False
   path['separated']='输入错误或契约违反与合法结果的可观察输出相同'

def bind_paths(tasks,paths,evidence):
 byid={t['task_id']:t for t in tasks if t.get('task_id')}
 for task in tasks:task.setdefault('path_checks',[])
 for raw in paths if isinstance(paths,list) else []:
  if not isinstance(raw,dict):continue
  task=byid.get(raw.get('task_id'))
  if not task:continue
  cites=exact_cites(raw.get('citations'),evidence)
  code=[c for c in cites if not str(c['file']).endswith('.md')]
  quote=raw.get('requirement_quote') if isinstance(raw.get('requirement_quote'),str) else ''
  obs=obligation_list(task)
  bound=None
  if obs:
   named=next((o for o in obs if raw.get('obligation_id') and o.get('id')==raw.get('obligation_id')),None)
   hits=[o for o in obs if quote_binds(quote,o.get('quote',''))]
   bound=named or (max(hits,key=lambda o:len(o.get('quote',''))) if hits else None)
   quote_ok=bound is not None and quote_binds(quote,bound.get('quote',''))
  else:quote_ok=len(quote)>=5
  fields=[raw.get(k) for k in ('input_condition','actual_result','expected_result')]
  complete=quote_ok and code and all(isinstance(x,str) and len(x.strip())>=2 for x in fields)
  valid=bool(complete and anchored(str(raw.get('actual_result','')),[c['quote'] for c in code]))
  entry={'input_condition':str(raw.get('input_condition',''))[:400],'actual_result':str(raw.get('actual_result',''))[:400],
   'expected_result':str(raw.get('expected_result',''))[:400],'matches':raw.get('matches') if isinstance(raw.get('matches'),bool) else None,
   'requirement_quote':quote[:300],'obligation_id':bound['id'] if bound else '','citations':code,'valid':valid}
  key=(entry['obligation_id'],entry['input_condition'],entry['actual_result'],entry['requirement_quote'])
  existing=next((i for i,p in enumerate(task['path_checks']) if (p.get('obligation_id'),p.get('input_condition'),p.get('actual_result'),p.get('requirement_quote'))==key),None)
  if existing is None:task['path_checks'].append(entry)
  else:task['path_checks'][existing]=entry
 separate_feedback(tasks)
 for task in tasks:
  obs=obligation_list(task)
  if obs:
   task['path_confirmed']=all(any(p.get('matches') is True for p in paths_for(task,o)) and not any(p.get('matches') is False for p in paths_for(task,o)) for o in obs)
  else:
   good=[p for p in task.get('path_checks',[]) if p.get('valid')]
   task['path_confirmed']=bool(good and any(p['matches'] is True for p in good) and not any(p['matches'] is False for p in good))
  if obs and not all(paths_for(task,o) for o in obs):
   task['unknowns']=list(dict.fromkeys((task.get('unknowns') or [])+['缺少带引文的路径对照']))

def promote(tasks,evidence):
 """A cited mandatory or contract mismatch is only a review candidate. It is not a confirmed finding."""
 findings=[]
 for task in tasks:
  for path in task.get('path_checks',[]):
   if not path.get('valid') or path.get('matches') is not False:continue
   item=next((o for o in obligation_list(task) if o.get('id')==path.get('obligation_id')),None)
   if item is None and len(obligation_list(task))==1:item=obligation_list(task)[0]
   kind=(item or {}).get('modality') or task.get('modality')
   if kind not in ('mandatory','contract'):continue
   quote=(item or {}).get('quote') or path.get('requirement_quote') or ''
   claim=path.get('actual_result','')+path.get('expected_result','')
   if re.search(r'复杂度|O\(|排序|性能',claim) and not re.search(r'比较次数|响应时间|延迟|复杂度',quote):continue
   cites=path.get('citations',[])
   findings.append({'attribute':task['attribute'],'scenario_id':e.IDS[task['attribute']],'task_ids':[task['task_id']],
    'obligation_id':(item or {}).get('id',''),'title':path.get('input_condition','该条件')+'的实际结果与需求不一致','severity':'medium','origin':'path_mismatch','modality':kind,
    'reason':'需求「'+quote+'」。条件「'+path.get('input_condition','')+'」时期望「'+path.get('expected_result','')+'」，源码实际为「'+path.get('actual_result','')+'」。',
    'evidence_ids':list(dict.fromkeys([task['basis_evidence_ids'][0]]+[c['evidence_id'] for c in cites])) if task.get('basis_evidence_ids') else [c['evidence_id'] for c in cites],
    'citations':cites,'review_status':'pending_review','classification':'defect',
    'requirement_basis':{'kind':'document','check_id':e.IDS[task['attribute']],'evidence_ids':task.get('basis_evidence_ids',[]),'quote':quote},
    'failure_scenario':path.get('input_condition',''),'expected_behavior':path.get('expected_result',''),'observed_behavior':path.get('actual_result',''),
    'status':'candidate'})
 return findings

STALE_UNKNOWNS={'尚未完成路径对照','尚未完成证据核查','缺少带引文的路径对照'}

def critical_gap(task):
 """Unknown evidence, a missing slice, or an open review blocks a positive conclusion."""
 prep=task.get('evidence_prep') if isinstance(task.get('evidence_prep'),dict) else {}
 review=task.get('review') if isinstance(task.get('review'),dict) else {}
 missing=review.get('missing_paths') if isinstance(review.get('missing_paths'),list) else []
 if prep.get('omitted') or prep.get('unknown') or prep.get('context_omitted'):return True
 if review.get('verdict') in ('incomplete','contradicted') or missing:return True
 if task.get('judgment')=='unknown':return True
 return any('证据不足' in str(item) for item in (task.get('unknowns') or []))

def settle(tasks):
 """A task with a critical gap cannot become met or not applicable."""
 hold_gaps(tasks)
 for task in tasks:
  if critical_gap(task):
   if task.get('status')!='not_met':task['status']='unverified'
   if task.get('judgment') in ('clear','not_applicable',None):task['judgment']='unknown'
   task['obligation_results']=[{'id':item['id'],'quote':item.get('quote',''),'modality':item.get('modality'),'status':'unverified'} for item in obligation_list(task)]
   task['unknowns']=list(dict.fromkeys([item for item in (task.get('unknowns') or []) if item not in STALE_UNKNOWNS]+['证据不足']))
   continue
  if task.get('applicability')=='absent':
   task['status']='not_applicable';task['obligation_results']=[];continue
  review=task.get('review') if isinstance(task.get('review'),dict) else {}
  verdict=review.get('verdict');missing=review.get('missing_paths') if isinstance(review.get('missing_paths'),list) else []
  unknowns=[u for u in (task.get('unknowns') or []) if u not in STALE_UNKNOWNS and not str(u).startswith('缺少带引文的路径对照')]
  obs=obligation_list(task)
  review_ok=verdict=='supported' and not missing and bool(review.get('evidence_ids'))
  if task.get('judgment')=='not_applicable' and review_ok and not unknowns:
   task.update(status='not_applicable',coverage_state='partial',unknowns=list(dict.fromkeys(unknowns)),obligation_results=[]);continue
  if task.get('judgment')=='unknown':unknowns=list(dict.fromkeys(unknowns+['证据不足']))
  if not obs:
   if verdict in ('contradicted','incomplete') or missing or not review or verdict!='supported' or not review.get('evidence_ids'):
    if task.get('status')=='met':task['status']='unverified'
   task['unknowns']=list(dict.fromkeys(unknowns));task['obligation_results']=[];continue
  review_ok=verdict=='supported' and not missing and bool(review.get('evidence_ids'))
  results=[];all_met=True
  for item in obs:
   paths=paths_for(task,item)
   mismatch=any(p.get('matches') is False for p in paths)
   confirmed=bool(paths) and any(p.get('matches') is True for p in paths) and not mismatch
   if not paths:
    status='unverified';all_met=False;unknowns.append('缺少带引文的路径对照：'+item['id'])
   elif mismatch or not confirmed or not review_ok:
    status='unverified';all_met=False
   else:status='met'
   results.append({'id':item['id'],'quote':item.get('quote',''),'modality':item.get('modality'),'status':status})
  task['obligation_results']=results
  task['status']='met' if all_met else 'unverified'
  task['unknowns']=list(dict.fromkeys(unknowns))


def compact_review_evidence(evidence,tasks,findings):
 """Remove overlapping repeated source rows; retain all distinct numbered rows for review."""
 # Keep original IDs because citations and task bases refer to them. A repeated
 # interval becomes a small reference, while each first interval retains its rows.
 seen=set();result=[]
 for item in evidence:
  unique=[]
  for row in item.get('text','').splitlines():
   num,sep,content=row.partition(': ')
   key=(item['file'],num,content)
   if sep and num.isdigit() and key not in seen:unique.append(row);seen.add(key)
  result.append(dict(item,text='\n'.join(unique),duplicate_interval=not bool(unique)))
 # An empty alias cannot support exact quotes. Preserve cited items verbatim.
 required={x for t in tasks for x in t.get('basis_evidence_ids',[])}
 for f in findings:required.update(f.get('evidence_ids',[]))
 for t in tasks:
  required.update(t.get('evidence_ids',[]))
  for path in t.get('path_checks',[]):required.update(c.get('evidence_id') for c in path.get('citations',[]))
 return [original if original['id'] in required else compact for original,compact in zip(evidence,result)]


def family_matrix(attributes,answer,evidence):
 """Missing or unsupported families remain unknown; no textual claim proves coverage."""
 rows=[];provided=answer.get('family_results',[]) if isinstance(answer,dict) else []
 for attr in attributes:
  for family in q.FAMILIES[attr]:
   raw=next((r for r in provided if isinstance(r,dict) and r.get('attribute')==attr and r.get('family_id')==family),{}) if isinstance(provided,list) else {}
   citations=exact_cites(raw.get('citations'),evidence)
   status=raw.get('status','unknown')
   if status not in ('checked','not_applicable','unknown') or not citations or not raw.get('reason'):status='unknown'
   rows.append({'attribute':attr,'family_id':family,'status':status,'reason':raw.get('reason','未提交该方向检查结果'),'citations':citations})
 return rows


def settle_program(tasks,evidence):
 """No independent semantic review: validate A records without inventing approval."""
 hold_gaps(tasks)
 for task in tasks:
  cites=exact_cites(task.get('citations'),evidence)
  # update() stores normalized citations for this single-pass state transition.
  valid=bool(cites and task.get('evidence_ids') and task.get('reason'))
  task['review']={'verdict':'recorded' if valid else 'incomplete','reason':'程序字段和引文校验；未经独立语义复核','evidence_ids':task.get('evidence_ids',[]),'missing_paths':[]}
  unknown=[u for u in task.get('unknowns',[]) if u not in STALE_UNKNOWNS]
  if critical_gap(task) or unknown or not valid:
   task.update(status='unverified');continue
  judgment=task.get('judgment')
  if judgment=='not_applicable':task['status']='not_applicable'
  elif judgment=='clear' and (not obligation_list(task) or task.get('path_confirmed')):task['status']='met'
  else:task['status']='unverified' # Candidate findings subsequently establish violation/risk.


def apply_scope(plan,request):
 """Unselected attributes are not checked; a failed selection is never a pass."""
 mode=request.get('scope_mode','auto')
 if mode not in ('auto','selected','all'):raise ValueError('无效审查范围')
 forced=request.get('requested_attributes',[])
 if not isinstance(forced,list) or any(a not in e.ATTRS for a in forced):raise ValueError('无效质量属性')
 if mode=='selected' and not forced:raise ValueError('请至少指定一个质量属性')
 raw=plan.get('selected_attributes',[])
 selected=[a for a in raw if a in e.ATTRS] if isinstance(raw,list) else []
 decisions=plan.get('attribute_decisions',[])
 decisions=[x for x in decisions if isinstance(x,dict) and x.get('attribute') in e.ATTRS] if isinstance(decisions,list) else []
 if mode=='all':selected=list(e.ATTRS)
 elif mode=='selected':selected=list(dict.fromkeys(forced))
 else:selected=list(dict.fromkeys(selected+forced))
 rows=[]
 for attr in e.ATTRS:
  entry=next((x for x in decisions if x['attribute']==attr),{})
  state='selected' if attr in selected else ('pending' if entry.get('status')=='pending' or not entry else 'not_selected')
  reason=('用户要求全面检查' if mode=='all' else '用户明确指定' if attr in forced else str(entry.get('reason') or ('P选择本轮检查' if attr in selected else 'P未提供可靠选择，尚未检查')))
  rows.append({'attribute':attr,'status':state,'reason':reason[:500]})
 plan['selected_attributes']=selected;plan['attribute_decisions']=rows
 plan['tasks']=[t for t in plan['tasks'] if t['attribute'] in selected]
 # Keep requirements outside this round separately; never count them as satisfied.
 excluded=[x for x in plan.get('unassigned_requirements',[]) if x.get('attribute') not in selected]
 plan['out_of_scope_requirements']=excluded
 plan['unassigned_requirements']=[x for x in plan.get('unassigned_requirements',[]) if x.get('attribute') in selected]
 plan['fact_coverage']=[x for x in plan.get('fact_coverage',[]) if x.get('attribute') in selected]
 plan['obligation_limits']['unassigned']=len(plan['unassigned_requirements'])
 return plan


def validate_comparisons(tasks,answers,evidence):
 """Validate coverage and internal agreement, not source-path semantics."""
 errors=[]
 for task in tasks:
  points=task.get('checkpoints') or []
  if not points:continue
  raw=next((a for a in answers if isinstance(a,dict) and a.get('task_id')==task['task_id']),{}) if isinstance(answers,list) else {}
  rows=raw.get('comparisons',[]) if isinstance(raw.get('comparisons'),list) else []
  checked=[];missing=[]
  for point in points:
   row=next((x for x in rows if isinstance(x,dict) and x.get('checkpoint_id')==point['checkpoint_id']),None)
   if not row or not isinstance(row.get('actual'),str) or not exact_cites(row.get('citations'),evidence) or row.get('matches') not in (True,False,None):
    missing.append(point['checkpoint_id']);continue
   checked.append(dict(row,expected=point['expected'],condition=point['condition'],basis=point['basis']))
  task['comparisons']=checked
  contradictions=raw.get('judgment') in ('clear','not_applicable') and any(r.get('matches') is False for r in checked)
  unresolved=any(r.get('matches') is None for r in checked)
  if missing or contradictions or unresolved:
   message='场景对照未完成或结论矛盾：'+task['task_id']
   errors.append(message);task.update(status='unverified',judgment='unknown')
   task['unknowns']=list(dict.fromkeys(task.get('unknowns',[])+[message,'证据不足']))
 return errors
