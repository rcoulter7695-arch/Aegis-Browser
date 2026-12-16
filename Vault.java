// Copyright © 2026 Randall Coulter — GPL-3.0
package org.aegis.preview;
import java.util.*;
import java.io.*;
import java.net.URL;
import javax.net.ssl.HttpsURLConnection;
import javax.crypto.*;
import javax.crypto.spec.*;
import java.security.SecureRandom;
import java.nio.charset.StandardCharsets;
import org.json.JSONObject;

public class Vault {
 final String server,user,auth;
 final byte[] key;
 static class Failure extends Exception { Failure(String message){super(message);} }
 static byte[] utf(String s){return s.getBytes(StandardCharsets.UTF_8);}
 static byte[] derive(byte[] master,String purpose)throws Exception{
   Mac mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec(master,"HmacSHA256"));return mac.doFinal(utf(purpose));
 }
 Vault(String ip,byte[] raw){server=ip;key=raw;auth="";user="Local group";}
 public Vault(String server,String username,String pass)throws Exception {
   this.server=server;user=username.trim().toLowerCase(Locale.ROOT);
   if(!server.matches("https://[a-z0-9.-]+(:[0-9]{1,5})?"))throw new Failure("Enter the HTTPS server without a path");
   if(!user.matches("[a-z0-9_.-]{3,48}"))throw new Failure("Use 3–48 letters, digits, dots, underscores or hyphens");
   if(pass.codePointCount(0,pass.length())<14||pass.codePointCount(0,pass.length())>256)throw new Failure("Use 14–256 characters");
   PBEKeySpec spec=new PBEKeySpec(pass.toCharArray(),utf("Aegis1|"+server+"|"+user),600000,256);
   byte[] master=SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256").generateSecret(spec).getEncoded();
   spec.clearPassword();
   key=derive(master,"vault");
   StringBuilder a=new StringBuilder();
   for(byte b:derive(master,"auth"))a.append(String.format(Locale.ROOT,"%02x",b&255));
   auth=a.toString();Arrays.fill(master,(byte)0);
 }
 String encrypt(JSONObject obj)throws Exception{
   Cipher c=Cipher.getInstance("AES/GCM/NoPadding");
   byte[] nonce=new byte[12];new SecureRandom().nextBytes(nonce);
   c.init(Cipher.ENCRYPT_MODE,new SecretKeySpec(key,"AES"),new GCMParameterSpec(128,nonce));
   byte[] body=c.doFinal(utf(obj.toString()));
   byte[] data=Arrays.copyOf(nonce,12+body.length);System.arraycopy(body,0,data,12,body.length);
   return Base64.getEncoder().encodeToString(data);
 }
 JSONObject decrypt(String blob)throws Exception{
   byte[] data=Base64.getDecoder().decode(blob);
   Cipher c=Cipher.getInstance("AES/GCM/NoPadding");
   c.init(Cipher.DECRYPT_MODE,new SecretKeySpec(key,"AES"),new GCMParameterSpec(128,Arrays.copyOf(data,12)));
   return new JSONObject(new String(c.doFinal(data,12,data.length-12),StandardCharsets.UTF_8));
 }
 JSONObject post(String op,JSONObject payload)throws Exception{
   byte[] body=utf(payload.put("op",op).put("user",user).put("auth",auth).toString());
   if(body.length>4000000)throw new Failure("Sync vault too large");
   HttpsURLConnection c=(HttpsURLConnection)new URL(server+"/v1/sync").openConnection();
   try{
     c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(15000);c.setReadTimeout(15000);
     c.setRequestMethod("POST");c.setRequestProperty("Content-Type","application/json");c.setDoOutput(true);
     c.setFixedLengthStreamingMode(body.length);
     try(OutputStream out=c.getOutputStream()){out.write(body);}
     int status=c.getResponseCode();
     if(status==409 && op.equals("write"))return null;
     if(status==409)throw new Failure("Username already taken");
     if(status==403)throw new Failure("Check invitation code");
     if(status==401)throw new Failure("Check server, username and passphrase");
     if(status!=200 && status!=201)throw new Failure("Server returned HTTP "+status);
     try(InputStream in=c.getInputStream()){
       ByteArrayOutputStream bytes=new ByteArrayOutputStream();
       byte[] buffer=new byte[8192];int n;
       while((n=in.read(buffer))!=-1){if(bytes.size()+n>4000000)throw new IOException();bytes.write(buffer,0,n);}
       return new JSONObject(bytes.toString("UTF-8"));
     }
   }finally{c.disconnect();}
 }
 static JSONObject combine(JSONObject local,JSONObject base,JSONObject remote)throws Exception{
   JSONObject merged=new JSONObject(remote.toString());
   Set<String> keys=new HashSet<>();
   for(JSONObject obj:new JSONObject[]{local,base})if(obj!=null){
     Iterator<String> it=obj.keys();while(it.hasNext())keys.add(it.next());
   }
   for(String k:keys){
     if(k.equals("newtab"))continue;
     if(base==null?remote.has(k):Objects.equals(base.opt(k),local.opt(k)))continue;
     if(local.has(k))merged.put(k,local.getString(k));else merged.remove(k);
   }
   return merged;
 }
 JSONObject exchange(JSONObject local,JSONObject base,String invite)throws Exception{
   if(invite!=null){
     post("create",new JSONObject().put("invite",invite).put("blob",encrypt(local)));return local;
   }
   for(int attempt=0;attempt<3;attempt++){
     JSONObject response=post("read",new JSONObject());
     JSONObject remote=decrypt(response.getString("blob"));
     JSONObject merged=combine(local,base,remote);
     if(remote.toString().equals(merged.toString()))return merged;
     if(post("write",new JSONObject().put("rev",response.getLong("rev")).put("blob",encrypt(merged)))!=null)return merged;
   }
   throw new Failure("Concurrent updates. Retry sync.");
 }
}
