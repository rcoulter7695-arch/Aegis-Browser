package org.aegis.preview;
import java.util.*;
class ShelfTest{
 public static void main(String[] args){
   Map<String,Object> values=new HashMap<>();
   assert new Shelf(values).counts.size()==4;
   values.put("link:https://example.org/page","Old favorite");
   values.put("link:https://docs.example/","A tutorial");
   values.put("link:https://other.test/","Zebra");
   values.put("place:https://docs.example/","Imported");
   values.put("place:https://other.test/","Missing");
   values.put("folder:Work",true);
   Shelf s=new Shelf(values);
   assert s.counts.get("Mobile bookmarks")==2;
   assert s.counts.get("Work")==0;
   assert s.counts.get("Imported")==1;
   assert s.filter(null,"TUTORIAL",0).size()==1;
   assert s.filter(null,"EXAMPLE",0).size()==2;
   assert s.filter("Imported","old",0).isEmpty();
   assert s.filter(null,"",1).get(0).name.equals("Zebra");
   assert s.filter(null,"",2).get(0).url.equals("https://docs.example/");
   values.put("place:https://example.org/page","Work");
   assert new Shelf(values).counts.get("Work")==1;
   values.remove("link:https://example.org/page");
   assert new Shelf(values).counts.get("Work")==0;
   System.out.println("Folder defaults, counts, legacy entries, search, sort, reassignment and removal passed.");
 }
}
