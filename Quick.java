package org.aegis.preview;
import java.util.*;
final class Quick {
 static List<Shelf.Entry> list(Map<String,?> data){
   List<Shelf.Entry> rows=new ArrayList<>();
   for(Shelf.Entry e:new Shelf(data).entries)
     if(data.get("quick:"+e.url) instanceof Long)rows.add(e);
   rows.sort((x,y)->Long.compare((Long)data.get("quick:"+y.url),(Long)data.get("quick:"+x.url)));
   return rows;
 }
}
