import java.util.*;
public class Catalog {
 public static String render(List<String> names) {
  StringBuilder text=new StringBuilder();
  for(String name:names) text.append(name).append("\n");
  return text.toString();
 }
 public static void main(String[] args) {
  if(args.length!=1){System.err.println("需要条目数量");System.exit(2);}
  try {int n=Integer.parseInt(args[0]);if(n<0||n>20000)throw new IllegalArgumentException();
   var names=new ArrayList<String>();for(int i=0;i<n;i++)names.add("item-"+i);
   System.out.print(render(names));
  } catch(IllegalArgumentException e){System.err.println("条目数量必须为0到20000的整数");System.exit(2);}
 }
}