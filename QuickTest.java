package org.aegis.preview;
import java.util.*;
class QuickTest{
 public static void main(String[] args){
  Map<String,Object> m=new HashMap<>();
  for(int i=0;i<30;i++){
   String url="https://example.org/"+i;
   m.put("link:"+url,"Example "+i);m.put("quick:"+url,(long)i);
  }
  assert Quick.list(m).get(0).name.equals("Example 29");
  m.remove("quick:https://example.org/29");
  assert new Shelf(m).entries.size()==30;
  m.remove("link:https://example.org/28");
  assert Quick.list(m).size()==28;
  System.out.println("Quick access passed");
 }
}
