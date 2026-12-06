"""Independent synthetic regression fixture, not a restored user sample."""
from pathlib import Path
import zipfile

def package():
 root=Path(__file__).resolve().parents[1]/'data'/'test-fixtures';root.mkdir(parents=True,exist_ok=True)
 path=root/'synthetic-java.zip'
 files={
 'src/campus/ActivityService.java':"""class ActivityService {
 private final Store store;
 ActivityService(Store store){this.store=store;}
 int total(){int total=0;
 for (int id : store.activities())
   total += store.count(id);
 return total; }
 }""",
 'src/campus/Store.java':"""import java.util.*;
 class Store {
 record Registration(int activityId){}
 private final Map<Integer,Registration> registrations=new HashMap<>();
 public synchronized int count(int activity) {
 return (int) registrations.values().stream().filter(r -> r.activityId() == activity).count();
 }
 public List<Integer> activities(){return List.of(1,2);}
 public boolean cancel(int id){return registrations.remove(id)!=null;}
 }""",
 'src/campus/App.java':"""class App {
 private final Store store=new Store();
 void handle(String path,int id){
 if(path.equals("/cancel")){boolean removed=store.cancel(id);}
 }
 }""",
 'API.md':'POST /cancel?id=1 | 仅本人或管理员可以取消记录。'}
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
  for name,text in files.items():z.writestr(name,text)
 return path
