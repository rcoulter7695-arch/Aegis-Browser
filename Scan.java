// Copyright © 2026 Randall Coulter — GPL-3.0
package org.aegis.preview;
import android.app.Activity;
import android.os.*;
import android.content.*;
import android.view.*;
import android.widget.*;
import android.hardware.Camera;
import com.google.zxing.*;
import com.google.zxing.common.HybridBinarizer;
import com.google.zxing.qrcode.QRCodeReader;
public class Scan extends Activity implements SurfaceHolder.Callback,Camera.PreviewCallback {
 Camera camera;
 SurfaceHolder preview;
 boolean busy;
 boolean active;
 public void onCreate(Bundle state){
   super.onCreate(state);
   getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
   LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);
   TextView title=new TextView(this);title.setText("Scan the Aevora code on your desktop");title.setTextSize(18);title.setPadding(30,36,30,24);root.addView(title);
   SurfaceView surface=new SurfaceView(this);preview=surface.getHolder();preview.addCallback(this);
   root.addView(surface,new LinearLayout.LayoutParams(-1,0,1));
   Button cancel=new Button(this);cancel.setText("Cancel");cancel.setOnClickListener(v->finish());root.addView(cancel);
   setContentView(root);
   if(checkSelfPermission(android.Manifest.permission.CAMERA)!=0)requestPermissions(new String[]{android.Manifest.permission.CAMERA},1);
 }
 public void onRequestPermissionsResult(int r,String[] p,int[] grants){
   if(grants.length==0||grants[0]!=0){finish();return;}
   start();
 }
 public void surfaceCreated(SurfaceHolder holder){start();}
 public void surfaceChanged(SurfaceHolder holder,int format,int w,int h){}
 public void surfaceDestroyed(SurfaceHolder holder){stop();}
 protected void onResume(){super.onResume();active=true;start();}
 protected void onPause(){active=false;stop();super.onPause();}
 void stop(){if(camera!=null){camera.setPreviewCallback(null);camera.release();camera=null;}}
 void start(){
   if(!active||camera!=null||!preview.getSurface().isValid()||checkSelfPermission(android.Manifest.permission.CAMERA)!=0)return;
   try{
     camera=Camera.open();
     Camera.Parameters params=camera.getParameters();
     if(params.getSupportedFocusModes().contains("continuous-picture"))params.setFocusMode("continuous-picture");
     camera.setParameters(params);
     camera.setDisplayOrientation(90);camera.setPreviewDisplay(preview);
     camera.startPreview();camera.setPreviewCallback(this);
   }catch(Exception ex){stop();Toast.makeText(this,"Camera unavailable. Paste the code instead.",1).show();finish();}
 }
 public void onPreviewFrame(byte[] data,Camera sender){
   if(busy||sender!=camera||data==null)return;
   Camera.Size size=sender.getParameters().getPreviewSize();
   int w=size.width,h=size.height;
   byte[] frame=java.util.Arrays.copyOf(data,w*h);
   busy=true;
   new Thread(()->{
     String found=null;
     try{
       PlanarYUVLuminanceSource y=new PlanarYUVLuminanceSource(frame,w,h,0,0,w,h,false);
       String text=new QRCodeReader().decode(new BinaryBitmap(new HybridBinarizer(y))).getText();
       Local.raw(text);found=text;
     }catch(Exception ignored){}
     final String code=found;
     runOnUiThread(()->{
       busy=false;
       if(active&&code!=null&&sender==camera){
         stop();setResult(RESULT_OK,new Intent().putExtra("pair",code));finish();
       }
     });
   }).start();
 }
}
