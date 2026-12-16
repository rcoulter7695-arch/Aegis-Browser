// Copyright © 2026 Randall Coulter — GPL-3.0
package org.aegis.preview;
import java.util.*;

final class Shelf {
 static final String MOBILE="Mobile bookmarks", BAR="Bookmarks bar", OTHER="Other bookmarks", READ="Reading list", IMPORTED="Imported";
 static final List<String> DEFAULTS=Arrays.asList(MOBILE,BAR,OTHER,READ);
 static final class Entry {
   final String url,name,folder;
   Entry(String u,String n,String f){url=u;name=n;folder=f;}
 }
 final LinkedHashMap<String,Integer> counts=new LinkedHashMap<>();
 final List<Entry> entries=new ArrayList<>();
 Shelf(Map<String,?> data){
   for(String f:DEFAULTS)counts.put(f,0);
   TreeSet<String> custom=new TreeSet<>(String.CASE_INSENSITIVE_ORDER);
   for(String k:data.keySet())if(k.startsWith("folder:"))custom.add(k.substring(7));
   for(String k:data.keySet())if(k.startsWith("place:")&&IMPORTED.equals(data.get(k)))custom.add(IMPORTED);
   for(String f:custom)counts.put(f,0);
   for(Map.Entry<String,?> pair:data.entrySet()){
     if(!pair.getKey().startsWith("link:"))continue;
     String url=pair.getKey().substring(5);
     Object saved=data.get("place:"+url);
     String f=counts.containsKey(saved)?(String)saved:MOBILE;
     counts.put(f,counts.get(f)+1);
     entries.add(new Entry(url,(String)pair.getValue(),f));
   }
 }
 List<Entry> filter(String folder,String query,int order){
   List<Entry> out=new ArrayList<>();
   String q=query.trim().toLowerCase(Locale.ROOT);
   for(Entry e:entries)if((folder==null||folder.equals(e.folder)) &&
        (e.name+" "+e.url).toLowerCase(Locale.ROOT).contains(q))out.add(e);
   Comparator<Entry> cmp=Comparator.comparing(e->e.name,String.CASE_INSENSITIVE_ORDER);
   if(order==1)cmp=cmp.reversed();
   if(order==2)cmp=Comparator.comparing(e->e.url,String.CASE_INSENSITIVE_ORDER);
   out.sort(cmp);
   return out;
 }
}
