package org.aegis.preview;
import org.json.JSONObject;
public class Interop {
 public static void main(String[] args)throws Exception{
   Vault v=new Vault(args[0],"sample","unique example passphrase");
   JSONObject local=new JSONObject().put("link:https://mobile.example","Mobile").put("zoom","100");
   JSONObject r=v.exchange(local,null,null);
   if(!r.getString("zoom").equals("120")||!r.has("newtab")||!r.has("link:https://desktop.example"))throw new Exception("Bad merge");
   JSONObject next=new JSONObject(r.toString());
   next.remove("link:https://desktop.example");next.remove("newtab");
   next.put("images","false");next.put("link:https://mobile.example","Renamed");
   v.exchange(next,r,null);
   System.out.println("Java read, merge and write passed");
 }
}
