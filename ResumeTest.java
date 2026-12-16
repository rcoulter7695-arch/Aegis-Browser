class ResumeTest {
 static String recoverable(String url){
   if(url==null || url.length()>8192)return null;
   try{
     java.net.URI parsed=new java.net.URI(url);
     if("https".equalsIgnoreCase(parsed.getScheme()) && parsed.getHost()!=null && parsed.getRawUserInfo()==null)return url;
   }catch(java.net.URISyntaxException ignored){}
   return null;
 }

public static void main(String[] args){
 String url="https://www.youtube.com/watch?v=abc#test";
 assert url.equals(recoverable(url));
 for(String bad:new String[]{null,"javascript:alert(1)","http://example.com","https://usr:password@example.com","file:///tmp","https://","https://example.com/"+"a".repeat(8192)})assert recoverable(bad)==null;
 System.out.println("Recovery tests passed");
}}