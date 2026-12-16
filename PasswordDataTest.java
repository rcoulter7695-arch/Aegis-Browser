package org.aegis.preview;
import java.io.*;
import java.util.*;
public class PasswordDataTest{
 public static void main(String[] a)throws Exception{
   byte[] salt=PasswordData.bytes(16),key=PasswordData.derive("test passphrase here".toCharArray(),salt);
   byte[] raw=PasswordData.seal(key,salt,new byte[]{1,2});
   assert Arrays.equals(PasswordData.open(key,raw),new byte[]{1,2});
   raw[30]^=1;
   try{PasswordData.open(key,raw);throw new AssertionError();}catch(javax.crypto.AEADBadTagException expected){}
   String csv="\ufeffname,url,username,password,note\r\nx,https://Example.org/login,alice,\"a,b\"\"c\",\"multi\nline\"\r\nx,https://example.org/,alice,new,\nx,http://example.org/,bob,p,\n";
   PasswordData.Batch b=PasswordData.read(new ByteArrayInputStream(csv.getBytes("UTF-8")),new HashSet<>());
   assert b.added.size()==1&&b.skipped==2&&b.added.get(0)[2].equals("a,b\"c");
   assert PasswordData.site("https://user@example.org").isEmpty();
   System.out.println("Java crypto and import tests passed");
 }
}
