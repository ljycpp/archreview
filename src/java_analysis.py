"""JDK parser only: uploaded classes are never compiled or executed."""
import os,subprocess
from pathlib import Path
from urllib.parse import urlparse,unquote
from urllib.request import url2pathname

def java_command():
 home=os.getenv('JAVA_HOME','').strip().strip('"')
 names=('java.exe','java') if os.name=='nt' else ('java',)
 if home:
  for name in names:
   candidate=Path(home)/'bin'/name
   if candidate.is_file():return str(candidate)
 return names[0]

def analyze(root,files):
 java=java_command()
 source=Path(__file__).with_name('JavaFacts.java')
 paths=[str((root/p).resolve()) for p in files if p.endswith('.java')]
 if not paths:return {'available':False,'reason':'无Java源码'}
 try:
  result=subprocess.run([str(java),'-Xmx256m',str(source),*paths],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=30,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
  facts=[]
  for row in result.stdout.splitlines():
   parts=row.split('\t',6)
   if len(parts)>=6:
    end=int(parts[2]) if len(parts)==7 else int(parts[1])
    offset=1 if len(parts)==7 else 0
    facts.append(dict(file=next((p for p in files if (root/p).resolve()==Path(url2pathname(urlparse(parts[0]).path)).resolve()),'[unmapped-source]'),line=int(parts[1]),end=end,method=parts[2+offset],loop_depth=int(parts[3+offset]),kind=parts[4+offset],expression=parts[5+offset][:1500]))
  obligations=[dict(file=f['file'],method=f['method'],line=f['line'],loop_depth=f['loop_depth'],operation=f['expression'],kind=f['kind'],required_reasoning=['执行次数','操作输入大小','单次成本','累计成本','未知调用或别名'],certainty='requires_analysis') for f in facts if f['kind'] in ('NEW_CLASS','METHOD_INVOCATION','PLUS','PLUS_ASSIGNMENT') and f['loop_depth']>0]
  return {'cost_obligations':obligations[:1500],'available':result.returncode==0 and not result.stderr.strip() and all(f['file']!='[unmapped-source]' for f in facts),'facts':facts[:1500],'truncated':len(facts)>1500,'diagnostics':result.stderr[:3000],'limitations':'解析AST与词法调用；未解析跨方法数据流、动态分派或证明成本上界'}
 except (OSError,subprocess.TimeoutExpired) as exc:return {'available':False,'reason':type(exc).__name__}
