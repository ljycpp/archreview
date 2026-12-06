import subprocess,json
from pathlib import Path
java='D:/anaconda/envs/re2nfa-java/Library/bin/java.exe'
source=Path(__file__).resolve().parents[1]/'submitted-project/src/Catalog.java'
def run(arg):return subprocess.run([java,'-Dfile.encoding=UTF-8',str(source),str(arg)],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=20)
for n in (0,1,100):
 result=run(n);assert result.returncode==0;assert result.stdout==''.join('item-'+str(i)+'\n' for i in range(n))
assert run('bad').returncode==2
counts=[]
for n in (64,128,256):
 # Independent operation model, not a runtime profiler.
 prefix=0;copied=0
 for _ in range(n):prefix+=8;copied+=prefix
 counts.append({'n':n,'modeled_copied_characters':copied})
print(json.dumps({'functional_regression':'passed','cost_model':'equal-length 8 character records; static model, not measured allocations','counts':counts},indent=2))
