// Copyright © 2026 Randall Coulter — GPL-3.0
package org.aegis.preview;
import java.io.*;
import java.net.URI;
import java.nio.*;
import java.nio.charset.*;
import java.security.*;
import java.util.*;
import javax.crypto.*;
import javax.crypto.spec.*;

final class PasswordData {
 static final SecureRandom random=new SecureRandom();
 static byte[] bytes(int n){byte[] b=new byte[n];random.nextBytes(b);return b;}
 static byte[] derive(char[] pass,byte[] salt)throws Exception{
   PBEKeySpec spec=new PBEKeySpec(pass,salt,600000,256);
   try{return SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256").generateSecret(spec).getEncoded();}
   finally{Arrays.fill(pass,'\0');spec.clearPassword();}
 }
 static byte[] seal(byte[] key,byte[] salt,byte[] data)throws Exception{
   byte[] nonce=bytes(12);
   Cipher c=Cipher.getInstance("AES/GCM/NoPadding");
   c.init(Cipher.ENCRYPT_MODE,new SecretKeySpec(key,"AES"),new GCMParameterSpec(128,nonce));
   return ByteBuffer.allocate(44+data.length).put(salt).put(nonce).put(c.doFinal(data)).array();
 }
 static byte[] open(byte[] key,byte[] raw)throws Exception{
   Cipher c=Cipher.getInstance("AES/GCM/NoPadding");
   c.init(Cipher.DECRYPT_MODE,new SecretKeySpec(key,"AES"),new GCMParameterSpec(128,raw,16,12));
   return c.doFinal(raw,28,raw.length-28);
 }
 static String site(String url){
   try{
     URI u=new URI(url);
     String host=u.getHost();
     if(!"https".equalsIgnoreCase(u.getScheme())||u.getRawUserInfo()!=null||host==null||u.getPort()>65535)return "";
     return "https://"+host.toLowerCase(Locale.ROOT)+(u.getPort()<0||u.getPort()==443?"":":"+u.getPort());
   }catch(Exception e){return "";}
 }
 static final class Batch{
   int skipped;
   List<String[]> added=new ArrayList<>();
 }
 static Batch read(InputStream input,Set<String> seen)throws Exception{
   ByteArrayOutputStream raw=new ByteArrayOutputStream();
   byte[] buffer=new byte[8192];int n;
   while((n=input.read(buffer))!=-1){
     if(n+raw.size()>8000000)throw new IOException();
     raw.write(buffer,0,n);
   }
   String csv=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw.toByteArray())).toString();
   Batch batch=new Batch();
   ArrayList<String> fields=new ArrayList<>();
   StringBuilder field=new StringBuilder();
   int size=0,s=-1,u=-1,p=-1;
   boolean quoted=false,closed=false;
   for(int i=csv.startsWith("\ufeff")?1:0;i<=csv.length();i++){
     char ch=i==csv.length()?'\n':csv.charAt(i);
     if(quoted){
       if(ch!='"')field.append(ch);
       else if(i+1<csv.length()&&csv.charAt(i+1)=='"'){field.append('"');i++;}
       else{quoted=false;closed=true;}
       continue;
     }
     if(ch==','||ch=='\r'||ch=='\n'){
       if(fields.size()>256)throw new IOException();
       fields.add(field.toString());field.setLength(0);closed=false;
       if(ch==',')continue;
       if(fields.size()==1&&fields.get(0).isEmpty()){fields.clear();continue;}
       if(size==0){
         size=fields.size();
         for(int j=0;j<size;j++)fields.set(j,fields.get(j).trim().toLowerCase(Locale.ROOT));
         s=fields.indexOf("url");u=fields.indexOf("username");p=fields.indexOf("password");
         if(s<0||u<0||p<0)throw new IOException();
       }else if(fields.size()!=size)batch.skipped++;
       else{
         String host=site(fields.get(s)),user=fields.get(u),pass=fields.get(p);
         if(host.isEmpty()||user.trim().isEmpty()||user.indexOf('\n')>=0||user.indexOf('\r')>=0||user.indexOf(0)>=0||pass.isEmpty()||!seen.add(host+"\n"+user))batch.skipped++;
         else batch.added.add(new String[]{host,user,pass});
       }
       fields.clear();
     }else if(closed)throw new IOException();
     else if(ch=='"'&&field.length()==0)quoted=true;
     else field.append(ch);
   }
   if(quoted||size==0)throw new IOException();
   return batch;
 }
}
