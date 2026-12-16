package org.aegis.preview;
final class Tracker {
 static final String[] domains="clarity.ms hotjar.com hotjar.io mouseflow.com fullstory.com doubleclick.net google-analytics.com adsrvr.org adroll.com criteo.net quantserve.com smartlook.com scorecardresearch.com".split(" ");
 static boolean block(String source,String target){
   if(source.isEmpty()) return false;
   String a="."+source.replaceFirst("[.]$",""), b="."+target.replaceFirst("[.]$","");
   for(String d:domains) if(b.endsWith("."+d)&&!a.endsWith("."+d))return true;
   return false;
 }
}
