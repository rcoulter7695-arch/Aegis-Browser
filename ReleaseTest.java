package org.aegis.preview;
import java.nio.file.*;
class ReleaseTest {
 public static void main(String[] args)throws Exception{
  String key=Files.readString(Paths.get("desktop/channel.txt")).trim().split(" ")[1];
  byte[] data=Files.readAllBytes(Paths.get("aegis.feed"));
  if(!Release.verify(data,key,26)[2].equals("1.0.0"))throw new AssertionError();
  try{Release.verify(data,key,28);throw new AssertionError();}catch(SecurityException ok){}
  try{Release.verify(Files.readAllBytes(Paths.get("expired")),key,26);throw new AssertionError();}catch(SecurityException ok){}
  data[data.length-4]^=1;
  try{Release.verify(data,key,26);throw new AssertionError();}catch(SecurityException ok){}
  System.out.println("Android verifier on JVM passed valid, rollback, expiry and tampering tests");
 }
}
