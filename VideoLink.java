// Copyright © 2026 Randall Coulter — GPL-3.0
package org.aegis.preview;
import java.net.URI;
import java.util.Locale;
final class VideoLink {
 static String clean(String value){
   if(value==null)return null;
   try{
     URI uri=new URI(value.trim());
     if(!"https".equalsIgnoreCase(uri.getScheme())||uri.getHost()==null||uri.getRawUserInfo()!=null||(uri.getPort()!=-1&&uri.getPort()!=443))return null;
     String host=uri.getHost().toLowerCase(Locale.ROOT),path=uri.getPath().replaceFirst("/+$",""),id="";
     if(host.equals("youtu.be")&&path.length()>1)id=path.substring(1);
     else if(host.matches("((www|music|m)[.])?youtube[.]com|(www[.])?youtube-nocookie[.]com")){
       if(path.equals("/watch")&&uri.getQuery()!=null){
         for(String field:uri.getQuery().split("&"))if(field.startsWith("v=")){id=field.substring(2);break;}
       }else if(path.matches("/(shorts|embed|live)/[A-Za-z0-9_-]{11}"))id=path.substring(path.lastIndexOf('/')+1);
     }
     return id.matches("[A-Za-z0-9_-]{11}")?"https://www.youtube.com/watch?v="+id:null;
   }catch(Exception invalid){return null;}
 }
}
