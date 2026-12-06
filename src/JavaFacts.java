import javax.tools.*;
import com.sun.source.tree.*;
import com.sun.source.util.*;
import java.util.*;
public class JavaFacts {
 public static void main(String[] args)throws Exception{
  System.setOut(new java.io.PrintStream(System.out,true,java.nio.charset.StandardCharsets.UTF_8));
  var compiler=ToolProvider.getSystemJavaCompiler();
  try(var fm=compiler.getStandardFileManager(null,null,java.nio.charset.StandardCharsets.UTF_8)){
   var task=(JavacTask)compiler.getTask(null,fm,null,List.of("-proc:none"),null,fm.getJavaFileObjects(args));
   var trees=Trees.instance(task);
   for(var unit:task.parse())new TreeScanner<Void,Integer>(){
    String method="";
    void emit(Tree t,int depth){long pos=trees.getSourcePositions().getStartPosition(unit,t);if(pos<0)return;long endPos=trees.getSourcePositions().getEndPosition(unit,t);long start=unit.getLineMap().getLineNumber(pos);long end=endPos>=0?unit.getLineMap().getLineNumber(endPos):start;String value=t.toString().replace("\t"," ").replace("\n"," ").replace("\r"," ");System.out.println(unit.getSourceFile().toUri()+"\t"+start+"\t"+end+"\t"+method+"\t"+depth+"\t"+t.getKind()+"\t"+value);}
    public Void visitMethod(MethodTree t,Integer d){String old=method;method=t.getName().toString();emit(t,d);super.visitMethod(t,d);method=old;return null;}
    public Void visitForLoop(ForLoopTree t,Integer d){emit(t,d);return super.visitForLoop(t,d+1);}
    public Void visitEnhancedForLoop(EnhancedForLoopTree t,Integer d){emit(t,d);return super.visitEnhancedForLoop(t,d+1);}
    public Void visitWhileLoop(WhileLoopTree t,Integer d){emit(t,d);return super.visitWhileLoop(t,d+1);}
    public Void visitDoWhileLoop(DoWhileLoopTree t,Integer d){emit(t,d);return super.visitDoWhileLoop(t,d+1);}
    public Void visitMethodInvocation(MethodInvocationTree t,Integer d){emit(t,d);return super.visitMethodInvocation(t,d);}
    public Void visitBinary(BinaryTree t,Integer d){emit(t,d);return super.visitBinary(t,d);}
    public Void visitCompoundAssignment(CompoundAssignmentTree t,Integer d){emit(t,d);return super.visitCompoundAssignment(t,d);}
    public Void visitVariable(VariableTree t,Integer d){emit(t,d);return super.visitVariable(t,d);}
    public Void visitAssignment(AssignmentTree t,Integer d){emit(t,d);return super.visitAssignment(t,d);}
    public Void visitNewClass(NewClassTree t,Integer d){emit(t,d);return super.visitNewClass(t,d);}
   }.scan(unit,0);
  }
 }
}