// Copyright © 2026 Randall Coulter — GPL-3.0
package org.aegis.preview;
import org.json.JSONObject;
import java.io.*;
import java.net.*;
import java.util.*;
import java.security.*;
import javax.crypto.*;
import javax.crypto.spec.SecretKeySpec;
public final class Local extends Vault {
 static byte[] raw(String code)throws Failure{
   if(!code.matches("AEGIS1:[0-9.]{7,15}:[a-f0-9]{64}"))throw new Failure("Invalid Aevora code");
   String[] fields=code.split(":");
   String[] octets=fields[1].split("[.]",-1);
   if(octets.length!=4)throw new Failure("Invalid address");
   for(String o:octets)if(!o.matches("0|[1-9][0-9]{0,2}")||Integer.parseInt(o)>255)throw new Failure("Invalid address");
   int a=Integer.parseInt(octets[0]),b=Integer.parseInt(octets[1]);
   if(!(a==10||(a==192&&b==168)||(a==172&&b>=16&&b<=31)))throw new Failure("Use a home network address");
   byte[] data=new byte[32];for(int i=0;i<32;i++)data[i]=(byte)Integer.parseInt(fields[2].substring(i*2,i*2+2),16);
   return data;
 }
 static Local from(String code)throws Exception{
   byte[] secret=raw(code);return new Local(code.split(":")[1],secret);
 }
 Local(String ip,byte[] secret){super(ip,secret);}
 Vault direction(String name,byte[] nonce,byte[] peer)throws Exception{
   Mac m=Mac.getInstance("HmacSHA256");m.init(new SecretKeySpec(key,"HmacSHA256"));
   m.update(utf("Aegis/1/"+name));m.update(nonce);return new Vault(server,m.doFinal(peer));
 }
 JSONObject exchange(JSONObject local,JSONObject base,String ignored)throws Exception{
   try(Socket socket=new Socket(Proxy.NO_PROXY)){
     socket.connect(new InetSocketAddress(InetAddress.getByName(server),46318),7500);
     socket.setSoTimeout(9000);
     DataInputStream in=new DataInputStream(socket.getInputStream());
     DataOutputStream out=new DataOutputStream(socket.getOutputStream());
     byte[] nonce=new byte[32],peer=new byte[32];in.readFully(nonce);
     new SecureRandom().nextBytes(peer);out.write(peer);
     if(base!=null){base=new JSONObject(base.toString());base.remove("newtab");}
     JSONObject msg=new JSONObject().put("local",local).put("base",base==null?JSONObject.NULL:base);
     byte[] request=utf(direction("request",nonce,peer).encrypt(msg));
     if(request.length>8000000)throw new Failure("Collection too large");
     out.writeInt(request.length);out.write(request);out.flush();
     int n=in.readInt();if(n<36||n>8000000)throw new IOException();
     byte[] response=new byte[n];in.readFully(response);
     return direction("response",nonce,peer).decrypt(new String(response,"US-ASCII"));
   }
 }
}
