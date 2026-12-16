package org.aegis.preview;
import org.json.JSONObject;
import javax.imageio.ImageIO;
import com.google.zxing.*;
import com.google.zxing.common.HybridBinarizer;
import com.google.zxing.qrcode.QRCodeReader;
public class LocalInterop {
 public static void main(String[] args)throws Exception{
   java.awt.image.BufferedImage img=ImageIO.read(new java.io.File(args[0]));
   int w=img.getWidth(),h=img.getHeight();
   RGBLuminanceSource y=new RGBLuminanceSource(w,h,img.getRGB(0,0,w,h,null,0,w));
   String code=new QRCodeReader().decode(new BinaryBitmap(new HybridBinarizer(y))).getText();
   Local parsed=Local.from(code);
   Local peer=new Local("127.0.0.1",parsed.key);
   JSONObject data=new JSONObject().put("link:https://mobile.example","Mobile").put("zoom","100");
   JSONObject r=peer.exchange(data,null,null);
   if(!r.getString("zoom").equals("120")||!r.has("link:https://desktop.example")||!r.has("newtab"))throw new Exception("Bad merge");
   JSONObject next=new JSONObject(r.toString());
   next.remove("link:https://desktop.example");next.remove("newtab");
   next.put("images","false");next.put("link:https://mobile.example","Renamed");
   JSONObject edited=peer.exchange(next,r,null);
   if(!edited.has("newtab")||edited.has("link:https://desktop.example"))throw new Exception("Bad edit");
   System.out.println("QR decoded and Java paired. Two-way merge and deletion passed.");
 }
}
